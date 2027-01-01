<script lang="ts">
	import { useTranslation } from '$lib/i18n/useTranslation';
	import {
		Ticket as TicketIcon,
		Calendar,
		Clock,
		MapPin,
		DollarSign,
		Hash,
		NotebookPen,
		ChevronDown,
		ChevronUp,
		Trash2,
		CircleCheck,
		AlertTriangle,
		Crop,
		ImagePlus,
		X,
		Info
	} from 'lucide-svelte';
	import { THEATER_ROWS } from '$lib/constants';
	import SetlistSelector from '$lib/components/SetlistSelector.svelte';
	import TwoShotSection from './TwoShotSection.svelte';
	import { preventNonNumericInput, enforceMin } from '$lib/utils/input';
	import { calculateDayFromDate, calculateGateOpenTime } from '$lib/utils/ticketUtils';
	import { getDraftMissingFields, type DraftTicket } from '$lib/utils/ticketImage';

	interface Props {
		draft: DraftTicket;
		index: number;
		expanded: boolean;
		includePhotos: boolean;
		hasSourceImage: boolean;
		disabled?: boolean;
		onToggleExpand: () => void;
		onRemove: () => void;
		onRecropFromOriginal: () => void;
		onReplacePhoto: () => void;
		onDeletePhoto: () => void;
		onTwoShotClick: () => void;
		onEditTwoShot: () => void;
		onDeleteTwoShot: () => void;
		onTwoShotDrop: (file: File) => void;
	}

	let {
		draft = $bindable(),
		index,
		expanded,
		includePhotos,
		hasSourceImage,
		disabled = false,
		onToggleExpand,
		onRemove,
		onRecropFromOriginal,
		onReplacePhoto,
		onDeletePhoto,
		onTwoShotClick,
		onEditTwoShot,
		onDeleteTwoShot,
		onTwoShotDrop
	}: Props = $props();

	const { t } = useTranslation();

	const ROW_OPTIONS = THEATER_ROWS;

	let missingFields = $derived(getDraftMissingFields(draft));
	let isValid = $derived(missingFields.length === 0);

	// Auto-sync day & gate_open when date or time changes
	$effect(() => {
		if (draft.formData.event.date) {
			const newDay = calculateDayFromDate(draft.formData.event.date);
			if (newDay && newDay !== draft.formData.event.day) {
				draft.formData.event.day = newDay;
			}
		}
	});

	$effect(() => {
		if (draft.formData.event.time) {
			const newGateOpen = calculateGateOpenTime(draft.formData.event.time);
			if (newGateOpen && newGateOpen !== draft.formData.event.gate_open) {
				draft.formData.event.gate_open = newGateOpen;
			}
		}
	});

	let seatLabel = $derived(
		draft.formData.seat.section && draft.formData.seat.number
			? `${draft.formData.seat.section}-${draft.formData.seat.number}`
			: draft.formData.seat.section || draft.formData.seat.number || '-'
	);

	let formattedPrice = $derived(
		draft.formData.price > 0 ? `Rp ${Number(draft.formData.price).toLocaleString('id-ID')}` : '-'
	);
</script>

<div
	class="rounded-2xl border transition-all bg-white/90 dark:bg-zinc-800/90 backdrop-blur-xl shadow-sm overflow-hidden
	{isValid
		? 'border-black/5 dark:border-white/10'
		: 'border-amber-300 dark:border-amber-700/80 ring-1 ring-amber-200/70 dark:ring-amber-900/40'}"
>
	<!-- Compact Summary Header -->
	<div class="p-3 sm:p-4 flex items-center gap-3 sm:gap-4">
		<!-- Thumbnail / Index -->
		<button
			type="button"
			onclick={onToggleExpand}
			class="relative shrink-0 w-12 h-14 sm:w-14 sm:h-16 rounded-xl overflow-hidden border border-black/5 dark:border-white/10 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md flex items-center justify-center cursor-pointer group"
			aria-label={t('upload.multi.toggleEdit')}
		>
			{#if includePhotos && draft.image}
				<img
					src={draft.image}
					alt={`Ticket #${index + 1}`}
					class="w-full h-full object-cover group-hover:scale-105 transition-transform"
				/>
			{:else}
				<TicketIcon class="w-5 h-5 text-gray-400 dark:text-zinc-500" />
			{/if}
			<span
				class="absolute top-0.5 left-0.5 px-1.5 py-0.5 rounded-md bg-black/70 text-white text-[10px] font-black leading-none"
			>
				#{index + 1}
			</span>
		</button>

		<!-- Ticket Summary Details -->
		<button type="button" onclick={onToggleExpand} class="flex-1 min-w-0 text-left cursor-pointer">
			<div class="flex flex-wrap items-center gap-2 mb-1">
				<h3
					class="text-sm sm:text-base font-bold truncate {draft.formData.event.title
						? 'text-gray-900 dark:text-white'
						: 'text-amber-600 dark:text-amber-400 italic'}"
				>
					{draft.formData.event.title || t('upload.multi.missingTitle')}
				</h3>

				{#if isValid}
					<span
						class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-800/60"
					>
						<CircleCheck class="w-3 h-3" />
						{t('upload.multi.statusReady')}
					</span>
				{:else}
					<span
						class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-400 border border-amber-200 dark:border-amber-800/60"
					>
						<AlertTriangle class="w-3 h-3" />
						{t('upload.multi.statusNeedsReview')} ({missingFields.length})
					</span>
				{/if}

				{#if includePhotos && draft.cropFailed && !draft.image}
					<span
						class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-semibold bg-sky-50 dark:bg-sky-950/40 text-sky-700 dark:text-sky-400 border border-sky-200 dark:border-sky-800/60"
					>
						<Crop class="w-3 h-3" />
						{t('upload.multi.noPhotoCrop')}
					</span>
				{/if}
			</div>

			<div
				class="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-gray-500 dark:text-gray-400 font-medium"
			>
				<span class="inline-flex items-center gap-1">
					<Calendar class="w-3.5 h-3.5 text-gray-400" />
					{draft.formData.event.date || '-'}
				</span>
				<span class="inline-flex items-center gap-1">
					<Clock class="w-3.5 h-3.5 text-gray-400" />
					{draft.formData.event.time || '-'}
				</span>
				<span class="inline-flex items-center gap-1 font-bold text-gray-700 dark:text-gray-200">
					<MapPin class="w-3.5 h-3.5 text-red-500" />
					{seatLabel}
				</span>
				<span class="inline-flex items-center gap-1">
					<Hash class="w-3.5 h-3.5 text-gray-400" />
					{draft.formData.ticket_id || '-'}
				</span>
				<span class="hidden sm:inline-flex items-center gap-1">
					{formattedPrice}
				</span>
			</div>

			{#if !isValid && !expanded}
				<p class="text-[11px] text-amber-600 dark:text-amber-400 mt-1 truncate">
					{t('upload.multi.missingFieldsLabel')}:
					{missingFields.map((key) => t(key)).join(', ')}
				</p>
			{/if}
		</button>

		<!-- Right Action Buttons -->
		<div class="flex items-center gap-1 sm:gap-2 shrink-0">
			<button
				type="button"
				onclick={onToggleExpand}
				{disabled}
				class="p-2 rounded-xl text-gray-500 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white hover:bg-gray-100 dark:hover:bg-zinc-700 transition-colors cursor-pointer disabled:opacity-50"
				aria-label={expanded ? t('upload.multi.collapse') : t('upload.multi.expand')}
				title={expanded ? t('upload.multi.collapse') : t('upload.multi.expand')}
			>
				{#if expanded}
					<ChevronUp class="w-5 h-5" />
				{:else}
					<ChevronDown class="w-5 h-5" />
				{/if}
			</button>

			<button
				type="button"
				onclick={onRemove}
				{disabled}
				class="p-2 rounded-xl text-gray-400 hover:text-red-600 dark:hover:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors cursor-pointer disabled:opacity-50"
				aria-label={t('upload.multi.removeTicket')}
				title={t('upload.multi.removeTicket')}
			>
				<Trash2 class="w-4 h-4 sm:w-5 sm:h-5" />
			</button>
		</div>
	</div>

	<!-- Expanded Editor Panel -->
	{#if expanded}
		<div class="px-4 pb-5 pt-3 border-t border-gray-100 dark:border-zinc-700 space-y-6">
			<!-- Photo Controls -->
			{#if includePhotos}
				<div
					class="p-3 sm:p-4 rounded-2xl ios-liquid-glass border border-gray-200/80 dark:border-zinc-700/80 flex flex-col sm:flex-row items-start sm:items-center gap-4"
				>
					<div
						class="w-24 h-28 shrink-0 rounded-xl overflow-hidden border border-black/5 dark:border-white/10 bg-white dark:bg-zinc-800 flex items-center justify-center"
					>
						{#if draft.image}
							<img
								src={draft.image}
								alt={`Ticket #${index + 1}`}
								class="w-full h-full object-contain p-1"
							/>
						{:else}
							<div class="text-center p-2 text-gray-400 dark:text-zinc-500">
								<Crop class="w-6 h-6 mx-auto mb-1" />
								<span class="text-[10px] font-semibold block leading-tight">
									{t('upload.multi.noPhoto')}
								</span>
							</div>
						{/if}
					</div>

					<div class="flex-1 min-w-0 space-y-2">
						{#if draft.cropFailed && !draft.image}
							<div
								class="flex items-start gap-2 text-xs text-sky-700 dark:text-sky-300 bg-sky-50 dark:bg-sky-950/30 border border-sky-200/70 dark:border-sky-800/50 rounded-xl p-2.5"
							>
								<Info class="w-4 h-4 shrink-0 mt-0.5" />
								<span>{t('upload.multi.cropFallbackNote')}</span>
							</div>
						{:else}
							<p class="text-xs font-medium text-gray-500 dark:text-gray-400">
								{t('upload.multi.photoHint')}
							</p>
						{/if}

						<div class="flex flex-wrap items-center gap-2">
							{#if hasSourceImage}
								<button
									type="button"
									onclick={onRecropFromOriginal}
									{disabled}
									class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-white dark:bg-zinc-800 text-gray-700 dark:text-gray-200 border border-black/5 dark:border-white/10 hover:border-red-400 hover:text-red-600 dark:hover:text-red-400 transition-colors cursor-pointer disabled:opacity-50"
								>
									<Crop class="w-3.5 h-3.5" />
									{t('upload.multi.cropFromOriginal')}
								</button>
							{/if}

							<button
								type="button"
								onclick={onReplacePhoto}
								{disabled}
								class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-white dark:bg-zinc-800 text-gray-700 dark:text-gray-200 border border-black/5 dark:border-white/10 hover:border-gray-400 transition-colors cursor-pointer disabled:opacity-50"
							>
								<ImagePlus class="w-3.5 h-3.5" />
								{draft.image ? t('forms.changePhoto') : t('forms.uploadPhoto')}
							</button>

							{#if draft.image}
								<button
									type="button"
									onclick={onDeletePhoto}
									{disabled}
									class="inline-flex items-center gap-1 px-3 py-1.5 rounded-xl text-xs font-bold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30 transition-colors cursor-pointer disabled:opacity-50"
								>
									<X class="w-3.5 h-3.5" />
									{t('upload.multi.removePhoto')}
								</button>
							{/if}
						</div>
					</div>
				</div>
			{/if}

			<!-- Event Details -->
			<div class="space-y-4">
				<div>
					<label
						class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
						for={`event-title-${draft.uid}`}>{t('forms.showTitle')}</label
					>
					<SetlistSelector
						id={`event-title-${draft.uid}`}
						bind:value={draft.formData.event.title}
						placeholder={t('forms.showTitlePlaceholder')}
					/>
				</div>

				<div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
					<div>
						<label
							class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
							for={`event-date-${draft.uid}`}>{t('forms.date')}</label
						>
						<div class="relative">
							<div class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
								<Calendar class="w-4 h-4" />
							</div>
							<input
								id={`event-date-${draft.uid}`}
								type="date"
								bind:value={draft.formData.event.date}
								class="w-full pl-9 pr-3 py-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-sm font-medium text-gray-900 dark:text-gray-100"
							/>
						</div>
					</div>
					<div>
						<label
							class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
							for={`event-time-${draft.uid}`}>{t('forms.showTime')}</label
						>
						<div class="relative">
							<div class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
								<Clock class="w-4 h-4" />
							</div>
							<input
								id={`event-time-${draft.uid}`}
								type="time"
								bind:value={draft.formData.event.time}
								class="w-full pl-9 pr-3 py-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-sm font-medium text-gray-900 dark:text-gray-100"
							/>
						</div>
					</div>
				</div>
			</div>

			<!-- Seat & Payment -->
			<div
				class="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2 border-t border-gray-100 dark:border-zinc-700"
			>
				<div>
					<label
						class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
						for={`seat-section-${draft.uid}`}>{t('forms.row')}</label
					>
					<div class="relative">
						<select
							id={`seat-section-${draft.uid}`}
							bind:value={draft.formData.seat.section}
							class="w-full p-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-center font-black text-base text-gray-900 dark:text-gray-100 appearance-none cursor-pointer"
						>
							<option value="" disabled>-</option>
							{#each ROW_OPTIONS as r}
								<option value={r}>{r}</option>
							{/each}
						</select>
						<ChevronDown
							class="absolute right-2 top-1/2 -translate-y-1/2 w-3 h-3 text-gray-300 pointer-events-none"
						/>
					</div>
				</div>

				<div>
					<label
						class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
						for={`seat-number-${draft.uid}`}>{t('forms.seatNumber')}</label
					>
					<input
						id={`seat-number-${draft.uid}`}
						type="number"
						min="1"
						bind:value={draft.formData.seat.number}
						onkeydown={preventNonNumericInput}
						oninput={() => (draft.formData.seat.number = enforceMin(draft.formData.seat.number, 1))}
						class="w-full p-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-center font-black text-base text-gray-900 dark:text-gray-100 placeholder-gray-300 dark:placeholder-gray-600"
						placeholder="1"
					/>
				</div>

				<div>
					<label
						class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
						for={`ticket-price-${draft.uid}`}>{t('forms.price')}</label
					>
					<div class="relative">
						<div class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
							<DollarSign class="w-4 h-4" />
						</div>
						<input
							id={`ticket-price-${draft.uid}`}
							type="number"
							min="0"
							bind:value={draft.formData.price}
							onkeydown={preventNonNumericInput}
							oninput={() => (draft.formData.price = enforceMin(draft.formData.price, 0))}
							class="w-full pl-8 pr-2.5 py-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-sm font-medium text-gray-900 dark:text-gray-100"
							placeholder="200000"
						/>
					</div>
				</div>

				<div>
					<label
						class="block text-xs font-bold text-gray-500 dark:text-gray-400 mb-1.5 ml-1"
						for={`ticket-id-${draft.uid}`}>{t('forms.ticketId')}</label
					>
					<div class="relative">
						<div class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400">
							<Hash class="w-4 h-4" />
						</div>
						<input
							id={`ticket-id-${draft.uid}`}
							type="text"
							bind:value={draft.formData.ticket_id}
							class="w-full pl-8 pr-2.5 py-2.5 bg-white/70 dark:bg-zinc-900/70 backdrop-blur-md border border-black/5 dark:border-white/10 rounded-xl focus:ring-red-500 outline-none text-sm font-medium text-gray-900 dark:text-gray-100"
							placeholder="T123456"
						/>
					</div>
				</div>
			</div>

			<!-- Optional 2-Shot -->
			<TwoShotSection
				bind:showTwoShot={draft.showTwoShot}
				twoShotImage={draft.twoShotImage}
				bind:memberName={draft.formData.two_shot.member_name}
				bind:twoShotType={draft.formData.two_shot.type}
				bind:twoShotPrice={draft.formData.two_shot.price}
				onphotoClick={onTwoShotClick}
				onEdit={onEditTwoShot}
				onDelete={onDeleteTwoShot}
				ondrop={onTwoShotDrop}
			/>

			<!-- Notes -->
			<div class="space-y-2 pt-2 border-t border-gray-100 dark:border-zinc-700">
				<label
					for={`ticket-notes-${draft.uid}`}
					class="text-xs font-black text-gray-400 dark:text-gray-500 uppercase tracking-widest flex items-center gap-2 cursor-pointer"
				>
					<NotebookPen class="w-4 h-4" />
					{t('forms.experienceLog')}
					<span class="text-[10px] text-gray-400/70 font-medium normal-case tracking-normal"
						>({t('forms.optional')})</span
					>
				</label>
				<textarea
					id={`ticket-notes-${draft.uid}`}
					bind:value={draft.formData.notes}
					class="w-full p-3 bg-yellow-50/50 dark:bg-zinc-800/50 border border-yellow-200 dark:border-zinc-700 rounded-xl focus:ring-2 focus:ring-yellow-400 dark:focus:ring-zinc-600 outline-none text-sm text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-600 min-h-[84px]"
					placeholder={t('forms.notesPlaceholder')}
				></textarea>
			</div>
		</div>
	{/if}
</div>
