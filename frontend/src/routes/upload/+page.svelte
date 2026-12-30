<script lang="ts">
	import { ticketsStore, showToast, storageStore } from '$lib/stores';
	import { logger } from '$lib/utils/logger';
	import { resetDashboard } from '$lib/stores/dashboard.svelte';
	import { invalidateTheater, setlistsStore } from '$lib/stores/theater.svelte';
	import { invalidateMemories } from '$lib/stores/memories.svelte';
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { page } from '$app/stores';
	import { extractTicketData } from '$lib/apis/llm';
	import type { BatchImageUploadItem, ImageUploadResponse, Ticket } from '$lib/types';

	import { validateTicketPhotoFile, getValidationErrorI18nKey } from '$lib/utils/fileValidation';
	import ValidationAlertModal from '$lib/components/ValidationAlertModal.svelte';

	import { ScanLine, Keyboard } from 'lucide-svelte';
	import SEO from '$lib/components/SEO.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { PageHeader } from '$lib/components';
	import {
		UploadModeSelection,
		UploadAnalyzing,
		TicketImagePreview,
		MultiTicketReview
	} from '$lib/components/upload';
	import ImageCropperModal from '$lib/components/common/ImageCropperModal.svelte';
	import TicketForm from '$lib/components/upload/TicketForm.svelte';
	import { calculateDayFromDate, calculateGateOpenTime } from '$lib/utils/ticketUtils';
	import { cleanseMarkdown, cleanseStorageUrl } from '$lib/utils/markdown';
	import { getErrorMessage } from '$lib/utils/api';
	import type { TwoShotType } from '$lib/constants/twoShot';
	import {
		cropAllTicketsFromImage,
		createDraftFromAnalysis,
		createEmptyDraftTicket,
		isDraftTicketValid,
		matchSetlistTitle,
		normalizeTheaterRow,
		normalizeTime,
		optimizeScanImage,
		optimizeUploadPhoto,
		type DraftTicket
	} from '$lib/utils/ticketImage';

	const { t } = useTranslation();

	const PHOTO_BATCH_SIZE = 10;

	onMount(() => {
		// Prefetch setlist options to warm up cache for the selector modal
		setlistsStore.loadOptions().catch((e) => logger.error('Failed to prefetch options', e));
	});

	// App State
	let mode = $state<'SELECTION' | 'ANALYSING' | 'EDITING' | 'MULTI_EDITING'>('SELECTION');
	let image = $state<string | null>(null);
	let isSubmitting = $state(false);

	// Multi-ticket scan state
	let sourceScanImage = $state<string | null>(null);
	let multiDrafts = $state<DraftTicket[]>([]);
	let multiTruncated = $state(false);
	let multiTotalDetected = $state(0);
	let multiMaxTickets = $state(100);
	let includeCroppedPhotos = $state(true);
	let expandedDraftIds = $state<Set<string>>(new Set());
	let saveProgressText = $state('');
	let activeMultiUid = $state<string | null>(null);

	// 2-Shot (single mode)
	let showTwoShot = $state(false);
	let twoShotImage = $state<string | null>(null);

	// Validation alert modal state
	let showValidationAlert = $state(false);
	let validationAlertMessage = $state('');

	// Cropper state
	type CropTarget =
		| 'TICKET'
		| 'TWOSHOT'
		| 'MULTI_TICKET_RECROP'
		| 'MULTI_TICKET_PHOTO'
		| 'MULTI_TWOSHOT'
		| null;
	let cropTarget = $state<CropTarget>(null);
	let imageToCrop = $state<string | null>(null);

	// Temporary state matching Ticket structure but editable (single ticket mode)
	let formData = $state({
		event: {
			title: '',
			date: new Date().toISOString().split('T')[0],
			day: '',
			time: '',
			gate_open: '',
			venue: 'JKT48 Theater'
		},
		seat: {
			section: '',
			number: ''
		},
		ticket_id: '',
		price: 200000,
		currency: 'IDR',
		notes: '',
		rules: { refund_allowed: false, exchange_allowed: false },
		two_shot: {
			imageUrl: '',
			member_name: '',
			type: 'Roulette' as TwoShotType,
			price: 100000
		}
	});

	let fileInputRef: HTMLInputElement | undefined = $state();
	let twoShotInputRef: HTMLInputElement | undefined = $state();
	let multiPhotoInputRef: HTMLInputElement | undefined = $state();
	let multiTwoShotInputRef: HTMLInputElement | undefined = $state();

	// Navigation effects
	$effect(() => {
		const modeParam = $page.url.searchParams.get('mode');
		if (modeParam === 'manual' && mode !== 'EDITING' && mode !== 'MULTI_EDITING' && !isSubmitting) {
			handleManualEntry();
		} else if (modeParam === 'scan' && mode !== 'SELECTION') {
			mode = 'SELECTION';
		}
	});

	// Validation (single ticket mode)
	let isFormValid = $derived(
		!!(
			formData.event.title &&
			formData.event.date &&
			formData.event.time &&
			formData.seat.section &&
			formData.seat.number &&
			formData.price > 0 &&
			formData.ticket_id &&
			(!showTwoShot ||
				(showTwoShot &&
					formData.two_shot.member_name &&
					formData.two_shot.price !== null &&
					formData.two_shot.price >= 0))
		)
	);

	// Reactive Day Calculation (single ticket mode)
	$effect(() => {
		if (formData.event.date) {
			const newDay = calculateDayFromDate(formData.event.date);
			if (newDay && newDay !== formData.event.day) {
				formData.event.day = newDay;
			}
		}
	});

	// Reactive Gate Open Calculation (30 mins before Show Time)
	$effect(() => {
		if (formData.event.time) {
			const newGateOpen = calculateGateOpenTime(formData.event.time);
			if (newGateOpen && newGateOpen !== formData.event.gate_open) {
				formData.event.gate_open = newGateOpen;
			}
		}
	});

	const makeUid = () =>
		typeof crypto !== 'undefined' && 'randomUUID' in crypto
			? crypto.randomUUID()
			: `draft-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;

	const processFile = (file: File) => {
		// Allow up to 20 MB for ticket scanning / manual ticket photo upload
		const validation = validateTicketPhotoFile(file);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			return;
		}

		const reader = new FileReader();
		reader.onloadend = () => {
			imageToCrop = reader.result as string;
			cropTarget = 'TICKET';
		};
		reader.readAsDataURL(file);
	};

	const handleFileChange = (e: Event) => {
		const target = e.target as HTMLInputElement;
		const file = target.files?.[0];
		if (!file) return;

		processFile(file);
		target.value = ''; // Reset input
	};

	const handleFileDrop = (file: File) => {
		processFile(file);
	};

	const analyzeImage = async (rawBase64: string) => {
		mode = 'ANALYSING';
		try {
			// Optimize large smartphone photos while keeping 4K clarity for multi-ticket OCR
			const scanImage = await optimizeScanImage(rawBase64);
			sourceScanImage = scanImage;
			image = scanImage;

			const [response, options] = await Promise.all([
				extractTicketData(scanImage),
				setlistsStore.loadOptions()
			]);

			const currentSetlists = options ? options.map((s) => s.title) : [];
			const detectedTickets = response.tickets || [];

			// Case 0: No theater tickets detected in the image
			if (detectedTickets.length === 0) {
				showToast(t('upload.multi.noTicketsDetected'), 'info');
				mode = 'EDITING';
				return;
			}

			// Case 1: Single ticket detected -> preserve existing single-ticket editing UX
			if (detectedTickets.length === 1) {
				const result = detectedTickets[0];
				const detectedTitle = matchSetlistTitle(result.title, currentSetlists);
				const detectedRow = normalizeTheaterRow(result.section);
				const normalizedTime = normalizeTime(result.time);

				formData.ticket_id = result.ticket_id || '';
				formData.price = result.price && result.price > 0 ? result.price : 200000;
				formData.event.title = detectedTitle;
				formData.event.date =
					result.date && /^\d{4}-\d{2}-\d{2}$/.test(result.date)
						? result.date
						: formData.event.date;
				formData.event.day = result.day || calculateDayFromDate(formData.event.date);
				formData.event.time = normalizedTime;
				formData.event.gate_open =
					normalizeTime(result.gate_open ?? undefined) || calculateGateOpenTime(normalizedTime);
				formData.seat.section = detectedRow;
				formData.seat.number = result.number || '';

				mode = 'EDITING';
				return;
			}

			// Case 2: Multiple tickets detected (2..100) -> auto-crop safely and enter multi-review
			const croppedImages = await cropAllTicketsFromImage(
				scanImage,
				detectedTickets.map((ticket) => ticket.box_2d)
			);

			const drafts = detectedTickets.map((ticket, idx) =>
				createDraftFromAnalysis(ticket, currentSetlists, croppedImages[idx] ?? null, makeUid())
			);

			multiDrafts = drafts;
			multiTruncated = Boolean(response.truncated);
			multiTotalDetected = response.total_detected ?? drafts.length;
			multiMaxTickets = response.max_tickets ?? 100;
			includeCroppedPhotos = true;

			// Auto-expand incomplete tickets only for small batches so 30-100 tickets stay snappy
			const initialExpanded = new Set<string>();
			if (drafts.length <= 6) {
				for (const d of drafts) {
					if (!isDraftTicketValid(d)) {
						initialExpanded.add(d.uid);
					}
				}
			}
			expandedDraftIds = initialExpanded;

			showToast(t('upload.multi.detectedToast', { count: drafts.length }), 'success');
			mode = 'MULTI_EDITING';
		} catch (e) {
			logger.error('Image analysis failed', e, { context: 'UploadPage' });
			const errorMessage = getErrorMessage(e);
			showToast(errorMessage || t('forms.analysisFailed'), 'error');
			mode = 'EDITING';
		}
	};

	const handleTwoShotFileChange = (e: Event) => {
		const target = e.target as HTMLInputElement;
		const file = target.files?.[0];
		if (!file) return;

		processTwoShotFile(file);
		target.value = ''; // Reset input
	};

	const handleTwoShotDrop = (file: File) => {
		processTwoShotFile(file);
	};

	const processTwoShotFile = (file: File) => {
		const validation = validateTicketPhotoFile(file);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			return;
		}

		const reader = new FileReader();
		reader.onloadend = () => {
			imageToCrop = reader.result as string;
			cropTarget = 'TWOSHOT';
		};
		reader.readAsDataURL(file);
	};

	const handleMultiPhotoChange = (e: Event) => {
		const target = e.target as HTMLInputElement;
		const file = target.files?.[0];
		if (!file) return;

		const validation = validateTicketPhotoFile(file);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			target.value = '';
			return;
		}

		const reader = new FileReader();
		reader.onloadend = () => {
			imageToCrop = reader.result as string;
			cropTarget = 'MULTI_TICKET_PHOTO';
		};
		reader.readAsDataURL(file);
		target.value = '';
	};

	const processMultiTwoShotFile = (uid: string, file: File) => {
		const validation = validateTicketPhotoFile(file);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			return;
		}

		activeMultiUid = uid;
		const reader = new FileReader();
		reader.onloadend = () => {
			imageToCrop = reader.result as string;
			cropTarget = 'MULTI_TWOSHOT';
		};
		reader.readAsDataURL(file);
	};

	const handleMultiTwoShotChange = (e: Event) => {
		const target = e.target as HTMLInputElement;
		const file = target.files?.[0];
		if (!file || !activeMultiUid) return;

		processMultiTwoShotFile(activeMultiUid, file);
		target.value = '';
	};

	const handleCropSave = (croppedBase64: string) => {
		if (cropTarget === 'TICKET') {
			image = croppedBase64;
			cropTarget = null;
			imageToCrop = null;
			if (mode === 'SELECTION' || mode === 'MULTI_EDITING') {
				analyzeImage(croppedBase64);
			}
		} else if (cropTarget === 'TWOSHOT') {
			twoShotImage = croppedBase64;
			cropTarget = null;
			imageToCrop = null;
		} else if (
			(cropTarget === 'MULTI_TICKET_RECROP' || cropTarget === 'MULTI_TICKET_PHOTO') &&
			activeMultiUid
		) {
			const idx = multiDrafts.findIndex((d) => d.uid === activeMultiUid);
			if (idx !== -1) {
				multiDrafts[idx].image = croppedBase64;
				multiDrafts[idx].cropFailed = false;
			}
			cropTarget = null;
			imageToCrop = null;
			activeMultiUid = null;
		} else if (cropTarget === 'MULTI_TWOSHOT' && activeMultiUid) {
			const idx = multiDrafts.findIndex((d) => d.uid === activeMultiUid);
			if (idx !== -1) {
				multiDrafts[idx].twoShotImage = croppedBase64;
			}
			cropTarget = null;
			imageToCrop = null;
			activeMultiUid = null;
		}
	};

	const handleCropCancel = () => {
		cropTarget = null;
		imageToCrop = null;
		activeMultiUid = null;
	};

	const handleEditTicketImage = () => {
		if (image) {
			imageToCrop = image;
			cropTarget = 'TICKET';
		}
	};

	const handleEditTwoShotImage = () => {
		if (twoShotImage) {
			imageToCrop = twoShotImage;
			cropTarget = 'TWOSHOT';
		}
	};

	const onCancel = () => goto('/');

	const handleFormSubmit = async () => {
		if (!isFormValid) return;

		isSubmitting = true;
		try {
			let ticketImageUrl: string | undefined;
			let ticketBlurHash: string | undefined;
			let twoShotImageUrl: string | undefined;
			let twoShotBlurHash: string | undefined;

			if (image) {
				const preparedTicketImg = await optimizeUploadPhoto(image);
				const uploadResult = await storageStore.uploadImage(preparedTicketImg, 'ticket');
				ticketImageUrl = uploadResult.filename;
				ticketBlurHash = uploadResult.blurHash;
			}

			if (showTwoShot && twoShotImage) {
				const preparedTwoShotImg = await optimizeUploadPhoto(twoShotImage);
				const uploadResult = await storageStore.uploadImage(preparedTwoShotImg, 'twoshot');
				twoShotImageUrl = uploadResult.filename;
				twoShotBlurHash = uploadResult.blurHash;
			}

			const payload = {
				ticket_id: formData.ticket_id || `MANUAL-${Date.now()}`,
				event: formData.event,
				seat: { ...formData.seat, number: Number(formData.seat.number) },
				price: Number(formData.price),
				currency: 'IDR',
				rules: formData.rules,
				imageUrl: ticketImageUrl ? cleanseStorageUrl(ticketImageUrl) : null,
				blurHash: ticketImageUrl ? ticketBlurHash : null,
				notes: cleanseMarkdown(formData.notes),
				two_shot: showTwoShot
					? {
							imageUrl: twoShotImageUrl ? cleanseStorageUrl(twoShotImageUrl) : null,
							blurHash: twoShotImageUrl ? twoShotBlurHash : null,
							member_name: formData.two_shot.member_name,
							type: formData.two_shot.type,
							price: Number(formData.two_shot.price)
						}
					: undefined
			};

			await ticketsStore.create(payload as unknown as Partial<Ticket>);

			resetDashboard();
			invalidateTheater();
			invalidateMemories();

			showToast(t('upload.uploadSuccess'), 'success');
			goto('/');
		} catch (e) {
			logger.error('Ticket upload failed', e, { context: 'UploadPage' });
			const errorMessage = getErrorMessage(e);
			showToast(errorMessage || t('upload.uploadError'), 'error');
		} finally {
			isSubmitting = false;
		}
	};

	/**
	 * Upload a list of images in batches of 10 with resilient per-item fallback
	 * so one bad crop never blocks or loses detected ticket data.
	 */
	const uploadPhotoQueueResilient = async (
		queue: Array<{ key: string; image: string; category: 'ticket' | 'twoshot' }>
	): Promise<{ uploaded: Map<string, ImageUploadResponse>; failedCount: number }> => {
		const uploaded = new Map<string, ImageUploadResponse>();
		let failedCount = 0;

		for (let i = 0; i < queue.length; i += PHOTO_BATCH_SIZE) {
			const chunk = queue.slice(i, i + PHOTO_BATCH_SIZE);
			const doneSoFar = Math.min(i + chunk.length, queue.length);
			saveProgressText = t('upload.multi.uploadingPhotosProgress', {
				current: doneSoFar,
				total: queue.length
			});

			const preparedItems: Array<{ key: string; item: BatchImageUploadItem }> = [];
			for (const entry of chunk) {
				try {
					const optimized = await optimizeUploadPhoto(entry.image);
					preparedItems.push({
						key: entry.key,
						item: { image: optimized, category: entry.category }
					});
				} catch (err) {
					logger.error('Failed to optimize cropped image before upload', err, {
						context: 'UploadPage'
					});
					failedCount += 1;
				}
			}

			if (preparedItems.length === 0) continue;

			try {
				const res = await storageStore.uploadImagesBatch(preparedItems.map((p) => p.item));
				for (let j = 0; j < preparedItems.length; j++) {
					const result = res.results[j];
					if (result) {
						uploaded.set(preparedItems[j].key, result);
					} else {
						failedCount += 1;
					}
				}
			} catch (batchErr) {
				// Graceful fallback: upload items in this chunk individually so good crops succeed
				logger.warn('Batch photo upload failed, falling back to individual uploads', batchErr, {
					context: 'UploadPage'
				});
				const results = await Promise.allSettled(
					preparedItems.map((p) => storageStore.uploadImage(p.item.image, p.item.category))
				);
				for (let j = 0; j < results.length; j++) {
					const r = results[j];
					if (r.status === 'fulfilled') {
						uploaded.set(preparedItems[j].key, r.value);
					} else {
						failedCount += 1;
					}
				}
			}
		}

		return { uploaded, failedCount };
	};

	const handleMultiSubmitAll = async () => {
		if (multiDrafts.length === 0 || multiDrafts.some((d) => !isDraftTicketValid(d))) return;

		isSubmitting = true;
		saveProgressText = '';
		try {
			// Step 1: Collect all photos to upload (cropped tickets if enabled + any 2-shots)
			const photoQueue: Array<{ key: string; image: string; category: 'ticket' | 'twoshot' }> = [];

			for (const draft of multiDrafts) {
				if (includeCroppedPhotos && draft.image) {
					photoQueue.push({
						key: `ticket:${draft.uid}`,
						image: draft.image,
						category: 'ticket'
					});
				}
				if (draft.showTwoShot && draft.twoShotImage) {
					photoQueue.push({
						key: `twoshot:${draft.uid}`,
						image: draft.twoShotImage,
						category: 'twoshot'
					});
				}
			}

			let uploadedMap = new Map<string, ImageUploadResponse>();
			let skippedPhotos = 0;

			if (photoQueue.length > 0) {
				const uploadResult = await uploadPhotoQueueResilient(photoQueue);
				uploadedMap = uploadResult.uploaded;
				skippedPhotos = uploadResult.failedCount;
			}

			// Step 2: Build payloads and submit all tickets in a single batch call
			saveProgressText = t('upload.multi.savingTicketsProgress', { count: multiDrafts.length });

			const payloads = multiDrafts.map((draft) => {
				const uploadedTicket = uploadedMap.get(`ticket:${draft.uid}`);
				const uploadedTwoShot = uploadedMap.get(`twoshot:${draft.uid}`);

				return {
					ticket_id: draft.formData.ticket_id || `MANUAL-${Date.now()}`,
					event: draft.formData.event,
					seat: { ...draft.formData.seat, number: Number(draft.formData.seat.number) },
					price: Number(draft.formData.price),
					currency: 'IDR',
					rules: draft.formData.rules,
					imageUrl: uploadedTicket ? cleanseStorageUrl(uploadedTicket.filename) : null,
					blurHash: uploadedTicket ? uploadedTicket.blurHash : null,
					notes: cleanseMarkdown(draft.formData.notes),
					two_shot: draft.showTwoShot
						? {
								imageUrl: uploadedTwoShot ? cleanseStorageUrl(uploadedTwoShot.filename) : null,
								blurHash: uploadedTwoShot ? uploadedTwoShot.blurHash : null,
								member_name: draft.formData.two_shot.member_name,
								type: draft.formData.two_shot.type,
								price: Number(draft.formData.two_shot.price)
							}
						: undefined
				};
			});

			const batchRes = await ticketsStore.createBatch(payloads as unknown as Partial<Ticket>[]);

			resetDashboard();
			invalidateTheater();
			invalidateMemories();

			if (skippedPhotos > 0) {
				showToast(
					t('upload.multi.saveSuccessPartialPhotos', {
						count: batchRes.created_count,
						skipped: skippedPhotos
					}),
					'info'
				);
			} else {
				showToast(t('upload.multi.saveSuccess', { count: batchRes.created_count }), 'success');
			}

			goto('/');
		} catch (e) {
			logger.error('Batch ticket upload failed', e, { context: 'UploadPage' });
			const errorMessage = getErrorMessage(e);
			showToast(errorMessage || t('upload.uploadError'), 'error');
		} finally {
			isSubmitting = false;
			saveProgressText = '';
		}
	};

	const handleToggleExpandDraft = (uid: string) => {
		const next = new Set(expandedDraftIds);
		if (next.has(uid)) {
			next.delete(uid);
		} else {
			next.add(uid);
		}
		expandedDraftIds = next;
	};

	const handleRemoveDraft = (uid: string) => {
		multiDrafts = multiDrafts.filter((d) => d.uid !== uid);
		const next = new Set(expandedDraftIds);
		next.delete(uid);
		expandedDraftIds = next;
	};

	const handleAddManualDraft = () => {
		if (multiDrafts.length >= multiMaxTickets) return;
		const newDraft = createEmptyDraftTicket(makeUid());
		multiDrafts = [...multiDrafts, newDraft];
		const next = new Set(expandedDraftIds);
		next.add(newDraft.uid);
		expandedDraftIds = next;
	};

	const handleRecropDraftFromOriginal = (uid: string) => {
		if (!sourceScanImage) return;
		activeMultiUid = uid;
		imageToCrop = sourceScanImage;
		cropTarget = 'MULTI_TICKET_RECROP';
	};

	const handleReplaceDraftPhoto = (uid: string) => {
		activeMultiUid = uid;
		multiPhotoInputRef?.click();
	};

	const handleDeleteDraftPhoto = (uid: string) => {
		const idx = multiDrafts.findIndex((d) => d.uid === uid);
		if (idx !== -1) {
			multiDrafts[idx].image = null;
			multiDrafts[idx].cropFailed = false;
		}
	};

	const handleMultiTwoShotClick = (uid: string) => {
		activeMultiUid = uid;
		multiTwoShotInputRef?.click();
	};

	const handleEditMultiTwoShot = (uid: string) => {
		const draft = multiDrafts.find((d) => d.uid === uid);
		if (draft?.twoShotImage) {
			activeMultiUid = uid;
			imageToCrop = draft.twoShotImage;
			cropTarget = 'MULTI_TWOSHOT';
		}
	};

	const handleDeleteMultiTwoShot = (uid: string) => {
		const idx = multiDrafts.findIndex((d) => d.uid === uid);
		if (idx !== -1) {
			multiDrafts[idx].twoShotImage = null;
		}
	};

	const handleManualEntry = () => {
		mode = 'EDITING';
		image = null;
	};
</script>

<SEO title={t('upload.title')} path="/upload" description={t('seo.upload')} />

<!-- Page Header (Hidden visually but kept for MobileHeader store sync) -->
<div class="hidden max-w-5xl mx-auto pt-4 sm:pt-6 px-4 mb-0 sm:mb-4">
	<PageHeader
		title={t('upload.title')}
		subtitle={t('upload.subtitle')}
		icon={ScanLine}
		theme="red"
	/>
</div>

{#if mode === 'SELECTION'}
	<UploadModeSelection
		onScanClick={() => fileInputRef?.click()}
		onManualClick={handleManualEntry}
		{onCancel}
	/>
{/if}

{#if mode === 'ANALYSING'}
	<UploadAnalyzing />
{/if}

{#if mode === 'EDITING'}
	<div class="max-w-5xl mx-auto pt-4 sm:pt-6 px-4 pb-24">
		<div class="mb-6 flex items-center justify-between">
			<div class="flex items-center gap-3">
				<div class="p-2 rounded-xl bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400">
					<Keyboard class="w-5 h-5" />
				</div>
				<div>
					<h2 class="text-xl font-black text-slate-900 dark:text-white uppercase tracking-tight">
						{t('forms.newTicket')}
					</h2>
					<p class="text-xs text-slate-500 dark:text-slate-400 font-medium">
						{t('forms.addToCollection')}
					</p>
				</div>
			</div>
			<button
				onclick={onCancel}
				class="text-[10px] sm:text-sm font-bold text-gray-500 dark:text-gray-400 hover:text-red-600 bg-white dark:bg-zinc-800 px-3 sm:px-4 py-1.5 sm:py-2 rounded-full shadow-sm border border-gray-200 dark:border-zinc-700 cursor-pointer whitespace-nowrap"
			>
				{t('forms.cancel')}
			</button>
		</div>

		<div class="grid gap-8 lg:grid-cols-2">
			<!-- Image Preview -->
			<div class="flex flex-col gap-4">
				<TicketImagePreview
					{image}
					onChangePhoto={() => fileInputRef?.click()}
					onEdit={handleEditTicketImage}
					onDelete={() => {
						image = null;
					}}
					ondrop={handleFileDrop}
				/>
			</div>

			<!-- FORM -->
			<TicketForm
				bind:formData
				bind:isSubmitting
				{isFormValid}
				bind:showTwoShot
				bind:twoShotImage
				onsubmit={handleFormSubmit}
				onphotoClick={() => twoShotInputRef?.click()}
				onEditTwoShot={handleEditTwoShotImage}
				onDeleteTwoShot={() => {
					twoShotImage = null;
				}}
				ondrop={handleTwoShotDrop}
			/>
		</div>
	</div>
{/if}

{#if mode === 'MULTI_EDITING'}
	<MultiTicketReview
		bind:drafts={multiDrafts}
		sourceImage={sourceScanImage}
		truncated={multiTruncated}
		totalDetected={multiTotalDetected}
		maxTickets={multiMaxTickets}
		bind:includePhotos={includeCroppedPhotos}
		{isSubmitting}
		{saveProgressText}
		expandedIds={expandedDraftIds}
		onToggleExpand={handleToggleExpandDraft}
		onRemoveDraft={handleRemoveDraft}
		onAddManualDraft={handleAddManualDraft}
		onRecropFromOriginal={handleRecropDraftFromOriginal}
		onReplacePhoto={handleReplaceDraftPhoto}
		onDeletePhoto={handleDeleteDraftPhoto}
		onTwoShotClick={handleMultiTwoShotClick}
		onEditTwoShot={handleEditMultiTwoShot}
		onDeleteTwoShot={handleDeleteMultiTwoShot}
		onTwoShotDrop={processMultiTwoShotFile}
		onRescan={() => fileInputRef?.click()}
		{onCancel}
		onSubmitAll={handleMultiSubmitAll}
	/>
{/if}

<input
	type="file"
	bind:this={fileInputRef}
	class="hidden"
	accept="image/jpeg,image/png,image/webp"
	onchange={handleFileChange}
/>
<input
	type="file"
	accept="image/jpeg,image/png,image/webp"
	class="hidden"
	id="two-shot-photo"
	bind:this={twoShotInputRef}
	onchange={handleTwoShotFileChange}
/>
<input
	type="file"
	accept="image/jpeg,image/png,image/webp"
	class="hidden"
	bind:this={multiPhotoInputRef}
	onchange={handleMultiPhotoChange}
/>
<input
	type="file"
	accept="image/jpeg,image/png,image/webp"
	class="hidden"
	bind:this={multiTwoShotInputRef}
	onchange={handleMultiTwoShotChange}
/>

{#if cropTarget && imageToCrop}
	<ImageCropperModal imageUrl={imageToCrop} onClose={handleCropCancel} onSave={handleCropSave} />
{/if}

<!-- Validation Alert Modal -->
<ValidationAlertModal
	show={showValidationAlert}
	title={t('validation.alert.title')}
	message={validationAlertMessage}
	onClose={() => (showValidationAlert = false)}
/>
