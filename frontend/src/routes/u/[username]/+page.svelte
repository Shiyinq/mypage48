<script lang="ts">
	import type { PageData } from './$types';
	import { browser } from '$app/environment';
	import { invalidateAll } from '$app/navigation';
	import { flushSync, onDestroy, onMount } from 'svelte';
	import { SEO, SplashScreen } from '$lib/components';
	import { Ticket, Lock, Settings, ArrowLeft, BookOpen } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { spring } from 'svelte/motion';
	import AppBackground from '$lib/components/common/AppBackground.svelte';
	import '$lib/styles/wrapped-diary.css';
	import '$lib/styles/wrapped-magazine.css';
	import '$lib/styles/wrapped-receipt.css';
	import '$lib/styles/wrapped-idol.css';
	import { startCircularViewTransition } from '$lib/utils/view-transition';

	import { client } from '$lib/apis/client';
	import { userProfile, showToast, theme } from '$lib/stores';
	import { logger } from '$lib/utils/logger';
	import {
		validateImageFile,
		validateBase64Image,
		getValidationErrorI18nKey
	} from '$lib/utils/fileValidation';
	import { getErrorMessage } from '$lib/utils/api';
	import type { PublicProfileData, PublicProfileStyle } from '$lib/types';
	import ValidationAlertModal from '$lib/components/ValidationAlertModal.svelte';
	import PublicProfileHeader from '$lib/components/public-profile/PublicProfileHeader.svelte';
	import PublicProfileStats from '$lib/components/public-profile/PublicProfileStats.svelte';
	import PublicProfileTopTwoShot from '$lib/components/public-profile/PublicProfileTopTwoShot.svelte';
	import PublicProfileTopSetlists from '$lib/components/public-profile/PublicProfileTopSetlists.svelte';
	import PublicProfileTopMembersMet from '$lib/components/public-profile/PublicProfileTopMembersMet.svelte';
	import PublicProfileWrappedInsights from '$lib/components/public-profile/PublicProfileWrappedInsights.svelte';
	import PublicProfileSeatMap from '$lib/components/public-profile/PublicProfileSeatMap.svelte';
	import PublicProfileDownloadButton from '$lib/components/public-profile/PublicProfileDownloadButton.svelte';
	import PublicProfileStyleSwitcher from '$lib/components/public-profile/PublicProfileStyleSwitcher.svelte';
	import ImageCropperModal from '$lib/components/common/ImageCropperModal.svelte';
	import { HeatmapCalendar } from '$lib/components/dashboard';

	interface Props {
		data: PageData;
	}

	let { data }: Props = $props();

	const { t } = useTranslation();

	let clientProfile = $state<PublicProfileData | null>(null);
	let hasCheckedAuth = $state(false);
	let notFound = $state(false);
	let styleOverride = $state<PublicProfileStyle | null>(null);
	let isSavingStyle = $state(false);

	let profile = $derived(clientProfile ?? data.profile);
	let activeStyle = $derived<PublicProfileStyle>(
		styleOverride ?? profile?.publicStyle ?? 'default'
	);
	let isDiary = $derived(activeStyle === 'diary');
	let isMagazine = $derived(activeStyle === 'magazine');
	let isReceipt = $derived(activeStyle === 'receipt');
	let isIdol = $derived(activeStyle === 'idol');
	let isPaperTheme = $derived(activeStyle !== 'default');
	let isLoadingAuth = $derived(data.needsClientAuth && !profile && !hasCheckedAuth && !notFound);
	let isCurrentUser = $derived(
		!!(
			profile &&
			userProfile.data &&
			userProfile.data.username.toLowerCase() === profile.username.toLowerCase()
		)
	);

	$effect(() => {
		// Reset client override when navigating between profiles
		void data.username;
		clientProfile = null;
		hasCheckedAuth = false;
		notFound = false;
		styleOverride = null;
	});

	// Default paper-based themes (Diary, Magazine, Receipt) to Light mode even if the
	// user's app theme is Dark, while still respecting any manual switch back to Dark.
	let wasPaperTheme = false;

	$effect(() => {
		if (!browser) return;
		if (isPaperTheme && !wasPaperTheme) {
			wasPaperTheme = true;
			if (document.documentElement.classList.contains('dark')) {
				theme.setTemporary('light', true);
			}
		} else if (!isPaperTheme && wasPaperTheme) {
			wasPaperTheme = false;
			theme.clearTemporary(true);
		}
	});

	onDestroy(() => {
		theme.clearTemporary(false);
	});

	async function handleStyleChange(nextStyle: PublicProfileStyle) {
		if (!isCurrentUser || nextStyle === activeStyle || isSavingStyle) return;
		const previousStyle = activeStyle;
		const nextIsPaper = nextStyle !== 'default';

		// Update wasPaperTheme before flushSync so the reactive $effect does not
		// trigger a second nested startViewTransition that aborts this one.
		wasPaperTheme = nextIsPaper;

		startCircularViewTransition(() => {
			if (nextIsPaper) {
				if (document.documentElement.classList.contains('dark')) {
					theme.setTemporary('light', false);
				}
			} else {
				theme.clearTemporary(false);
			}

			flushSync(() => {
				styleOverride = nextStyle;
			});
		});

		if (isCurrentUser && profile) {
			isSavingStyle = true;
			try {
				await userProfile.updateProfile({ publicStyle: nextStyle });
				profile.publicStyle = nextStyle;
				showToast(t('wrapped.style.saved'), 'success');
			} catch (error) {
				const prevIsPaper = previousStyle !== 'default';
				wasPaperTheme = prevIsPaper;
				startCircularViewTransition(() => {
					if (prevIsPaper) {
						if (document.documentElement.classList.contains('dark')) {
							theme.setTemporary('light', false);
						}
					} else {
						theme.clearTemporary(false);
					}
					flushSync(() => {
						styleOverride = previousStyle;
					});
				});
				logger.error('Failed to save public profile style', error, {
					context: 'PublicProfilePage'
				});
				showToast(t('wrapped.style.saveError'), 'error');
			} finally {
				isSavingStyle = false;
			}
		}
	}

	onMount(async () => {
		if (data.needsClientAuth && !data.profile) {
			try {
				const res = await client<PublicProfileData>(`/u/${encodeURIComponent(data.username)}`);
				clientProfile = res;
				notFound = false;
			} catch {
				notFound = true;
			} finally {
				hasCheckedAuth = true;
			}
		}
	});

	let fileInput: HTMLInputElement | undefined = $state();

	// Preview modal state
	let showPreviewModal = $state(false);
	let previewImage: string | null = $state(null);

	// Validation alert modal state
	let showValidationAlert = $state(false);
	let validationAlertMessage = $state('');

	async function handleFileSelect(event: Event) {
		const target = event.target as HTMLInputElement;
		const file = target.files?.[0];
		if (!file) return;

		// Validate file before processing
		const validation = validateImageFile(file);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			if (fileInput) fileInput.value = '';
			return;
		}

		try {
			// Read file as base64 using Promise
			const base64 = await new Promise<string>((resolve, reject) => {
				const reader = new FileReader();
				reader.onload = () => resolve(reader.result as string);
				reader.onerror = () => reject(new Error('Failed to read file'));
				reader.readAsDataURL(file);
			});

			// Show preview modal
			previewImage = base64;
			showPreviewModal = true;
		} catch (error) {
			logger.error('Failed to read file', error, { context: 'PublicProfilePage' });
			validationAlertMessage = t('publicProfile.uploadError');
			showValidationAlert = true;
		} finally {
			// Reset input so the same file can be selected again
			if (fileInput) fileInput.value = '';
		}
	}

	function closePreviewModal() {
		showPreviewModal = false;
		previewImage = null;
	}

	async function confirmUpload(croppedBase64: string) {
		if (!croppedBase64) return;

		// Validate base64 image (type and size)
		const validation = validateBase64Image(croppedBase64);
		if (!validation.valid) {
			validationAlertMessage = t(getValidationErrorI18nKey(validation.error));
			showValidationAlert = true;
			return;
		}

		// Close modal immediately so user sees the loading state on the avatar
		closePreviewModal();

		try {
			// Update avatar using the store (handles upload and profile update)
			await userProfile.updateAvatar(croppedBase64);

			// Refresh page data to show new avatar
			await invalidateAll();

			showToast(t('settings.publicProfile.uploadSuccess'), 'success');
		} catch (error: unknown) {
			logger.error('Failed to upload profile picture', error, { context: 'PublicProfilePage' });
			const errorMessage = getErrorMessage(error);
			showToast(errorMessage || t('settings.publicProfile.uploadError'), 'error');
		}
	}

	// Prepare data for Seat Map
	let rowStats = $state({ counts: {}, maxCount: 0, uniqueVisited: 0 });
	let seatStats = $state({});

	$effect(() => {
		if (profile?.wrapped) {
			const counts = profile.wrapped.rowCounts || {};
			const maxCount = Math.max(...Object.values(counts).map(Number), 0);
			const uniqueVisited = Object.keys(counts).length;

			rowStats = {
				counts,
				maxCount,
				uniqueVisited
			};
			seatStats = profile.wrapped.seatCounts || {};
		}
	});

	let mouse = $state(spring({ x: 0, y: 0 }, { stiffness: 0.1, damping: 0.25 }));
	let scrollY = $state(0);

	// 1:1 Public profile screenshot container ref
	let captureRef: HTMLDivElement | undefined = $state();
</script>

<SEO
	title={profile ? `${profile.name} (@${profile.username})` : 'Public Profile'}
	description={profile
		? `Check out ${profile.name}'s JKT48 theater journey!`
		: 'JKT48 theater journey on MyPage48'}
/>

<svelte:window bind:scrollY />

<div
	bind:this={captureRef}
	data-wrapped-style={activeStyle}
	class="min-h-screen relative overflow-hidden {isDiary
		? 'z-[1] wrapped-diary selection:bg-[#bc3a32]/20'
		: isMagazine
			? 'z-[1] wrapped-magazine selection:bg-[#d91b24]/20'
			: isReceipt
				? 'z-[1] wrapped-receipt selection:bg-[#c91d24]/20'
				: isIdol
					? 'z-[1] wrapped-idol selection:bg-[#d41c38]/20'
					: 'bg-gradient-to-b from-pink-50/50 via-white to-white dark:from-zinc-950 dark:via-zinc-950 dark:to-zinc-900 selection:bg-red-500/20'}"
>
	{#if !isPaperTheme}
		<AppBackground hideDecorationsOnMobile={true} interactive={true} bind:mouse bind:scrollY />
	{/if}

	{#if isLoadingAuth}
		<div class="relative z-10">
			<SplashScreen />
		</div>
	{:else}
		<div
			data-screenshot-content="true"
			class="relative max-w-6xl mx-auto p-4 md:p-8 pb-24 z-10 animate-fade-in {isReceipt
				? 'space-y-9'
				: 'space-y-8'}"
		>
			{#if notFound || !profile}
				<div
					class="min-h-[70vh] flex flex-col items-center justify-center text-center max-w-md mx-auto"
				>
					<div
						class="w-16 h-16 rounded-3xl bg-white/90 dark:bg-zinc-900/90 border border-gray-200 dark:border-zinc-800 shadow-lg flex items-center justify-center mb-5"
					>
						<Lock class="w-7 h-7 text-red-500" />
					</div>
					<h1 class="text-2xl font-black text-gray-900 dark:text-white mb-2">
						{t('wrapped.notFoundTitle')}
					</h1>
					<p class="text-sm text-gray-500 dark:text-zinc-400 mb-6 leading-relaxed">
						{t('wrapped.notFoundDesc')}
					</p>
					<a
						href="/"
						class="inline-flex items-center gap-2 px-5 py-2.5 rounded-full idol-gradient text-sm font-bold text-white shadow-lg shadow-red-500/25 hover:brightness-110 transition-all"
					>
						<ArrowLeft class="w-4 h-4" />
						{t('wrapped.backHome')}
					</a>
				</div>
			{:else}
				<!-- Hidden File Input -->
				<input
					type="file"
					accept="image/*"
					class="hidden"
					data-screenshot-ignore="true"
					bind:this={fileInput}
					onchange={handleFileSelect}
				/>

				<!-- Private Preview Notice (Owner Only) -->
				{#if profile.isOwner && profile.isPublic === false}
					<div
						data-screenshot-ignore="true"
						class="p-4 rounded-2xl bg-amber-50/90 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/40 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
					>
						<div class="flex items-start gap-3">
							<Lock class="w-4 h-4 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5" />
							<div>
								<p class="text-xs font-bold text-amber-900 dark:text-amber-200">
									{t('wrapped.privatePreviewTitle')}
								</p>
								<p class="text-xs text-amber-700 dark:text-amber-300/80 mt-0.5">
									{t('wrapped.privatePreviewDesc')}
								</p>
							</div>
						</div>
						<a
							href="/settings"
							class="inline-flex items-center justify-center gap-1.5 px-3.5 py-2 rounded-xl bg-amber-500 hover:bg-amber-600 text-xs font-bold text-white transition-colors whitespace-nowrap shadow-sm"
						>
							<Settings class="w-3.5 h-3.5" />
							{t('wrapped.openSettings')}
						</a>
					</div>
				{/if}

				<!-- Header Section -->
				<PublicProfileHeader
					{profile}
					style={activeStyle}
					{isCurrentUser}
					isUploading={userProfile.isUpdatingAvatar}
					ontriggerUpload={() => fileInput?.click()}
				/>

				<!-- Consolidated Wrapped Stats Section -->
				{#if profile.wrapped}
					<!-- Summary, Top 2-Shot, Top Show FIRST -->
					<div
						class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 items-stretch {isReceipt
							? 'gap-9 lg:gap-6'
							: 'gap-5 lg:gap-6'}"
					>
						<PublicProfileStats
							stats={profile.wrapped}
							year={profile.publicYear}
							style={activeStyle}
						/>
						<PublicProfileTopTwoShot
							topTwoShots={profile.wrapped.topTwoShots}
							style={activeStyle}
						/>
						<div class="md:col-span-2 lg:col-span-1">
							<PublicProfileTopSetlists
								showCounts={profile.wrapped.showCounts}
								style={activeStyle}
							/>
						</div>
					</div>

					<!-- Wrapped Insights: Oshi Spotlight & Top Members Met in Theater -->
					<div class="animate-on-scroll">
						<PublicProfileTopMembersMet wrapped={profile.wrapped} style={activeStyle} />
					</div>

					<!-- Wrapped Insights: Theater Rhythm, First/Last Show & 2-Shot Breakdown -->
					<div class="animate-on-scroll">
						<PublicProfileWrappedInsights wrapped={profile.wrapped} style={activeStyle} />
					</div>

					<!-- Theater Seat Map -->
					<div class="animate-on-scroll">
						<PublicProfileSeatMap {rowStats} {seatStats} style={activeStyle} />
					</div>

					<!-- Heatmap -->
					{#if profile.wrapped.heatmapData && Object.keys(profile.wrapped.heatmapData).length > 0}
						{@const heatmapYears = Array.from(
							new Set(
								Object.keys(profile.wrapped.heatmapData).map((d) => parseInt(d.substring(0, 4)))
							)
						).sort((a, b) => b - a)}
						<div class="animate-on-scroll flex flex-col gap-6">
							{#each heatmapYears.length > 0 ? heatmapYears : [new Date().getFullYear()] as year}
								<HeatmapCalendar
									{year}
									data={profile.wrapped.heatmapData}
									isLoading={false}
									variant="public"
									publicStyle={activeStyle}
								/>
							{/each}
						</div>
					{/if}
				{/if}

				<!-- Footer / Watermark -->
				<div
					data-screenshot-footer="true"
					class="text-center mt-16 pb-8 {isPaperTheme
						? 'opacity-90 hover:opacity-100'
						: 'opacity-60 hover:opacity-100'} transition-opacity"
				>
					{#if isDiary}
						<a
							href="/"
							class="inline-flex flex-col items-center gap-2 group cursor-pointer px-5 py-3 rounded-xl border border-dashed border-[var(--diary-border-strong)] bg-[var(--diary-paper)]/70"
						>
							<div
								class="w-9 h-9 rounded-lg bg-[var(--diary-accent-soft)] border border-[var(--diary-accent)]/30 flex items-center justify-center text-[var(--diary-accent)] group-hover:scale-110 transition-transform duration-300"
							>
								<BookOpen class="w-4 h-4" />
							</div>
							<div class="flex flex-col">
								<span
									class="diary-handwriting text-base font-bold text-[var(--diary-ink-muted)] leading-none whitespace-nowrap"
								>
									{t('wrapped.style.footerRecordedIn')}
								</span>
								<span class="diary-serif text-lg font-bold tracking-tight text-[var(--diary-ink)]">
									MyPage<span class="text-[var(--diary-accent)]">48</span>
								</span>
							</div>
						</a>
					{:else if isMagazine}
						<a
							href="/"
							class="inline-flex flex-col items-center gap-1.5 group cursor-pointer px-8 py-4 border-y-2 border-[var(--mag-rule)]"
						>
							<span
								class="text-[10px] font-bold uppercase tracking-[0.28em] text-[var(--mag-ink-muted)] whitespace-nowrap"
							>
								PUBLISHED BY • PRINT EDITION
							</span>
							<span
								class="mag-display text-2xl font-extrabold tracking-tight text-[var(--mag-ink)]"
							>
								MyPage<span class="text-[var(--mag-accent)]">48</span>
							</span>
						</a>
					{:else if isReceipt}
						<a
							href="/"
							class="rcpt-slip inline-flex flex-col items-center gap-2.5 group cursor-pointer px-7 py-5"
						>
							<span
								class="text-[10px] font-bold uppercase tracking-[0.2em] text-[var(--rcpt-ink-muted)] whitespace-nowrap"
							>
								*** THANK YOU FOR VISITING ***
							</span>
							<!-- Decorative Thermal Barcode -->
							<svg
								aria-hidden="true"
								width="180"
								height="34"
								viewBox="0 0 180 34"
								class="text-[var(--rcpt-ink)]"
							>
								<g fill="currentColor">
									<rect x="4" y="0" width="2" height="34" />
									<rect x="8" y="0" width="1" height="34" />
									<rect x="12" y="0" width="3" height="34" />
									<rect x="18" y="0" width="1.5" height="34" />
									<rect x="22" y="0" width="2" height="34" />
									<rect x="27" y="0" width="4" height="34" />
									<rect x="33" y="0" width="1" height="34" />
									<rect x="37" y="0" width="2.5" height="34" />
									<rect x="42" y="0" width="1" height="34" />
									<rect x="46" y="0" width="3" height="34" />
									<rect x="52" y="0" width="1.5" height="34" />
									<rect x="56" y="0" width="2" height="34" />
									<rect x="61" y="0" width="1" height="34" />
									<rect x="65" y="0" width="4" height="34" />
									<rect x="72" y="0" width="2" height="34" />
									<rect x="77" y="0" width="1" height="34" />
									<rect x="81" y="0" width="3" height="34" />
									<rect x="87" y="0" width="1.5" height="34" />
									<rect x="91" y="0" width="2.5" height="34" />
									<rect x="96" y="0" width="1" height="34" />
									<rect x="100" y="0" width="3.5" height="34" />
									<rect x="106" y="0" width="1.5" height="34" />
									<rect x="110" y="0" width="2" height="34" />
									<rect x="115" y="0" width="1" height="34" />
									<rect x="119" y="0" width="4" height="34" />
									<rect x="126" y="0" width="1.5" height="34" />
									<rect x="130" y="0" width="2.5" height="34" />
									<rect x="135" y="0" width="1" height="34" />
									<rect x="139" y="0" width="3" height="34" />
									<rect x="145" y="0" width="2" height="34" />
									<rect x="150" y="0" width="1" height="34" />
									<rect x="154" y="0" width="3" height="34" />
									<rect x="160" y="0" width="1.5" height="34" />
									<rect x="165" y="0" width="2.5" height="34" />
									<rect x="171" y="0" width="1" height="34" />
									<rect x="174" y="0" width="2" height="34" />
								</g>
							</svg>
							<span class="text-xs font-extrabold tracking-[0.18em] text-[var(--rcpt-ink)]">
								MYPAGE<span class="text-[var(--rcpt-accent)]">48</span
								>-{profile.username.toUpperCase()}-{profile.publicYear || 'ALL'}
							</span>
						</a>
					{:else if isIdol}
						<a
							href="/"
							class="idol-card overflow-hidden inline-flex flex-col items-center group cursor-pointer"
						>
							<div aria-hidden="true" class="idol-tartan-strip"></div>
							<div class="px-7 py-3.5 flex flex-col items-center gap-1">
								<span class="idol-jp-sub whitespace-nowrap">✦ 劇場メモリー • FAN ARCHIVE ✦</span>
								<span
									class="idol-display text-xl font-extrabold tracking-tight text-[var(--idol-ink)]"
								>
									MyPage<span class="text-[var(--idol-accent)]">48</span>
								</span>
							</div>
						</a>
					{:else}
						<a href="/" class="inline-flex flex-col items-center gap-2 group cursor-pointer">
							<div
								class="w-10 h-10 rounded-xl idol-gradient flex items-center justify-center text-white shadow-lg group-hover:scale-110 transition-transform duration-300"
							>
								<Ticket class="w-5 h-5" />
							</div>
							<div class="flex flex-col">
								<span
									class="text-xs font-bold uppercase tracking-wider text-gray-400 whitespace-nowrap"
								>
									Generated by
								</span>
								<span class="text-lg font-black tracking-tight text-gray-900 dark:text-white">
									MyPage<span class="text-red-500">48</span>
								</span>
							</div>
						</a>
					{/if}
				</div>
			{/if}
		</div>
	{/if}
</div>

<!-- Bottom-Right Floating Dock: Theme Switcher above Download Image Button (Owner Only) -->
{#if profile && isCurrentUser && !notFound && !isLoadingAuth}
	<div
		data-screenshot-ignore="true"
		class="fixed z-[40] bottom-24 md:bottom-6 right-0 flex flex-col items-end gap-2 pointer-events-none"
	>
		<PublicProfileStyleSwitcher
			{activeStyle}
			isSaving={isSavingStyle}
			onchange={handleStyleChange}
		/>

		<PublicProfileDownloadButton
			standalone={false}
			targetEl={captureRef}
			username={profile.username}
			publicYear={profile.publicYear}
			wrappedStyle={activeStyle}
		/>
	</div>
{/if}

<!-- Profile Picture Preview Modal -->
{#if showPreviewModal && previewImage}
	<ImageCropperModal imageUrl={previewImage} onClose={closePreviewModal} onSave={confirmUpload} />
{/if}

<!-- Validation Alert Modal -->
<ValidationAlertModal
	show={showValidationAlert}
	title={t('validation.alert.title')}
	message={validationAlertMessage}
	onClose={() => (showValidationAlert = false)}
/>
