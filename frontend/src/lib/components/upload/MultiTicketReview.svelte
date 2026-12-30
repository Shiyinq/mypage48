<script lang="ts">
	import { useTranslation } from '$lib/i18n/useTranslation';
	import {
		Layers,
		CircleCheck,
		AlertTriangle,
		Eye,
		Plus,
		LoaderCircle,
		X,
		Image as ImageIcon,
		ScanLine,
		Info
	} from 'lucide-svelte';
	import MultiTicketItem from './MultiTicketItem.svelte';
	import { isDraftTicketValid, type DraftTicket } from '$lib/utils/ticketImage';

	const MAX_TICKETS = 100;

	interface Props {
		drafts: DraftTicket[];
		sourceImage: string | null;
		truncated?: boolean;
		totalDetected?: number;
		maxTickets?: number;
		includePhotos: boolean;
		isSubmitting?: boolean;
		saveProgressText?: string;
		expandedIds: Set<string>;
		onToggleExpand: (uid: string) => void;
		onRemoveDraft: (uid: string) => void;
		onAddManualDraft: () => void;
		onRecropFromOriginal: (uid: string) => void;
		onReplacePhoto: (uid: string) => void;
		onDeletePhoto: (uid: string) => void;
		onTwoShotClick: (uid: string) => void;
		onEditTwoShot: (uid: string) => void;
		onDeleteTwoShot: (uid: string) => void;
		onTwoShotDrop: (uid: string, file: File) => void;
		onRescan: () => void;
		onCancel: () => void;
		onSubmitAll: () => void;
	}

	let {
		drafts = $bindable(),
		sourceImage,
		truncated = false,
		totalDetected = 0,
		maxTickets = MAX_TICKETS,
		includePhotos = $bindable(true),
		isSubmitting = false,
		saveProgressText = '',
		expandedIds,
		onToggleExpand,
		onRemoveDraft,
		onAddManualDraft,
		onRecropFromOriginal,
		onReplacePhoto,
		onDeletePhoto,
		onTwoShotClick,
		onEditTwoShot,
		onDeleteTwoShot,
		onTwoShotDrop,
		onRescan,
		onCancel,
		onSubmitAll
	}: Props = $props();

	const { t } = useTranslation();

	let filter = $state<'all' | 'needs_review' | 'ready'>('all');
	let showOriginalPhoto = $state(false);

	let readyCount = $derived(drafts.filter((d) => isDraftTicketValid(d)).length);
	let needsReviewCount = $derived(drafts.length - readyCount);
	let cropFailedCount = $derived(drafts.filter((d) => d.cropFailed && !d.image).length);
	let allValid = $derived(drafts.length > 0 && needsReviewCount === 0);

	let filteredIndices = $derived.by(() => {
		const result: number[] = [];
		for (let i = 0; i < drafts.length; i++) {
			const valid = isDraftTicketValid(drafts[i]);
			if (
				filter === 'all' ||
				(filter === 'ready' && valid) ||
				(filter === 'needs_review' && !valid)
			) {
				result.push(i);
			}
		}
		return result;
	});
</script>

<div class="max-w-5xl mx-auto pt-4 sm:pt-6 px-4 pb-56 md:pb-32">
	<!-- Top Page Header -->
	<div class="mb-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3.5">
		<div class="flex items-start gap-3 min-w-0">
			<div
				class="p-2.5 rounded-xl bg-red-100 dark:bg-red-900/20 text-red-600 dark:text-red-400 shrink-0 mt-0.5"
			>
				<Layers class="w-5 h-5" />
			</div>
			<div class="min-w-0 flex-1">
				<div class="flex items-center gap-2 flex-wrap">
					<h2
						class="text-lg sm:text-xl font-black text-slate-900 dark:text-white uppercase tracking-tight leading-tight"
					>
						{t('upload.multi.title')}
					</h2>
					<span
						class="px-2.5 py-0.5 rounded-full text-[11px] font-extrabold bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 whitespace-nowrap"
					>
						{t('upload.multi.detectedCount', { count: drafts.length })}
					</span>
				</div>
				<p class="text-xs text-slate-500 dark:text-slate-400 font-medium mt-1 leading-snug">
					{t('upload.multi.subtitle')}
				</p>
			</div>
		</div>

		<div class="grid grid-cols-2 sm:flex sm:items-center gap-2 w-full sm:w-auto shrink-0">
			<button
				type="button"
				onclick={onRescan}
				disabled={isSubmitting}
				class="inline-flex items-center justify-center gap-1.5 text-xs sm:text-sm font-bold text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-950/30 hover:bg-red-100 dark:hover:bg-red-900/40 px-3 sm:px-4 py-2 rounded-full border border-red-200 dark:border-red-900/40 cursor-pointer transition-colors disabled:opacity-50 whitespace-nowrap"
			>
				<ScanLine class="w-4 h-4 shrink-0" />
				{t('upload.multi.scanAnother')}
			</button>

			<button
				type="button"
				onclick={onCancel}
				disabled={isSubmitting}
				class="inline-flex items-center justify-center text-xs sm:text-sm font-bold text-gray-500 dark:text-gray-400 hover:text-red-600 bg-white dark:bg-zinc-800 px-3 sm:px-4 py-2 rounded-full shadow-sm border border-gray-200 dark:border-zinc-700 cursor-pointer whitespace-nowrap disabled:opacity-50"
			>
				{t('forms.cancel')}
			</button>
		</div>
	</div>

	<!-- Truncation Warning (>100 tickets) -->
	{#if truncated}
		<div
			class="mb-4 p-3.5 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/60 flex items-start gap-3 text-xs sm:text-sm text-amber-800 dark:text-amber-300"
		>
			<AlertTriangle class="w-5 h-5 shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
			<p class="font-medium">
				{t('upload.multi.truncatedWarning', { total: totalDetected, max: maxTickets })}
			</p>
		</div>
	{/if}

	<!-- Crop Fallback Info Banner -->
	{#if includePhotos && cropFailedCount > 0}
		<div
			class="mb-4 p-3.5 rounded-2xl bg-sky-50 dark:bg-sky-950/30 border border-sky-200 dark:border-sky-800/60 flex items-start gap-3 text-xs sm:text-sm text-sky-800 dark:text-sky-300"
		>
			<Info class="w-5 h-5 shrink-0 mt-0.5 text-sky-600 dark:text-sky-400" />
			<p class="font-medium">
				{t('upload.multi.cropPartialBanner', { count: cropFailedCount })}
			</p>
		</div>
	{/if}

	<!-- Controls Toolbar -->
	<div
		class="mb-5 p-3 sm:p-4 rounded-2xl bg-white/85 dark:bg-zinc-800/85 backdrop-blur-xl border border-gray-200 dark:border-zinc-700 shadow-sm flex flex-col lg:flex-row lg:items-center justify-between gap-3"
	>
		<!-- Filter Pills -->
		<div class="flex flex-wrap items-center gap-2">
			<button
				type="button"
				onclick={() => (filter = 'all')}
				class="px-3 py-1.5 rounded-full text-xs font-bold transition-colors cursor-pointer {filter ===
				'all'
					? 'bg-slate-900 dark:bg-white text-white dark:text-slate-900'
					: 'bg-gray-100 dark:bg-zinc-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-zinc-600'}"
			>
				{t('upload.multi.filterAll')} ({drafts.length})
			</button>

			<button
				type="button"
				onclick={() => (filter = 'needs_review')}
				class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold transition-colors cursor-pointer {filter ===
				'needs_review'
					? 'bg-amber-500 text-white'
					: 'bg-amber-50 dark:bg-amber-950/40 text-amber-700 dark:text-amber-400 hover:bg-amber-100 dark:hover:bg-amber-900/50'}"
			>
				<AlertTriangle class="w-3.5 h-3.5" />
				{t('upload.multi.filterNeedsReview')} ({needsReviewCount})
			</button>

			<button
				type="button"
				onclick={() => (filter = 'ready')}
				class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-bold transition-colors cursor-pointer {filter ===
				'ready'
					? 'bg-emerald-600 text-white'
					: 'bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-400 hover:bg-emerald-100 dark:hover:bg-emerald-900/50'}"
			>
				<CircleCheck class="w-3.5 h-3.5" />
				{t('upload.multi.filterReady')} ({readyCount})
			</button>
		</div>

		<!-- Photo Toggle & Utility Actions -->
		<div
			class="flex flex-col sm:flex-row sm:flex-wrap sm:items-center gap-2.5 sm:gap-3 pt-2.5 lg:pt-0 border-t lg:border-t-0 border-gray-100 dark:border-zinc-700/80"
		>
			<label class="inline-flex items-center gap-2 cursor-pointer select-none">
				<input
					type="checkbox"
					bind:checked={includePhotos}
					disabled={isSubmitting}
					class="w-4 h-4 rounded accent-red-600 cursor-pointer"
				/>
				<span class="text-xs font-bold text-gray-700 dark:text-gray-200 flex items-center gap-1">
					<ImageIcon class="w-3.5 h-3.5 text-gray-400" />
					{t('upload.multi.includeCroppedPhotos')}
				</span>
			</label>

			<div class="flex items-center gap-2">
				{#if sourceImage}
					<button
						type="button"
						onclick={() => (showOriginalPhoto = true)}
						class="flex-1 sm:flex-initial inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-gray-100 dark:bg-zinc-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-zinc-600 transition-colors cursor-pointer"
					>
						<Eye class="w-3.5 h-3.5" />
						{t('upload.multi.viewOriginalPhoto')}
					</button>
				{/if}

				<button
					type="button"
					onclick={onAddManualDraft}
					disabled={isSubmitting || drafts.length >= maxTickets}
					class="flex-1 sm:flex-initial inline-flex items-center justify-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-red-50 dark:bg-red-950/30 text-red-600 dark:text-red-400 border border-red-200 dark:border-red-900/40 hover:bg-red-100 dark:hover:bg-red-900/40 transition-colors cursor-pointer disabled:opacity-50"
				>
					<Plus class="w-3.5 h-3.5" />
					{t('upload.multi.addTicket')}
				</button>
			</div>
		</div>
	</div>

	<!-- Ticket List -->
	{#if filteredIndices.length === 0}
		<div
			class="p-10 rounded-3xl bg-white/80 dark:bg-zinc-800/80 border border-gray-200 dark:border-zinc-700 text-center space-y-3"
		>
			<p class="text-sm font-bold text-gray-600 dark:text-gray-300">
				{drafts.length === 0 ? t('upload.multi.emptyList') : t('upload.multi.emptyFilter')}
			</p>
			{#if drafts.length > 0}
				<button
					type="button"
					onclick={() => (filter = 'all')}
					class="px-4 py-2 rounded-full text-xs font-bold bg-gray-100 dark:bg-zinc-700 text-gray-700 dark:text-gray-200 hover:bg-gray-200 dark:hover:bg-zinc-600 cursor-pointer"
				>
					{t('upload.multi.showAll')}
				</button>
			{/if}
		</div>
	{:else}
		<div class="space-y-3">
			{#each filteredIndices as idx (drafts[idx].uid)}
				<MultiTicketItem
					bind:draft={drafts[idx]}
					index={idx}
					expanded={expandedIds.has(drafts[idx].uid)}
					{includePhotos}
					hasSourceImage={!!sourceImage}
					disabled={isSubmitting}
					onToggleExpand={() => onToggleExpand(drafts[idx].uid)}
					onRemove={() => onRemoveDraft(drafts[idx].uid)}
					onRecropFromOriginal={() => onRecropFromOriginal(drafts[idx].uid)}
					onReplacePhoto={() => onReplacePhoto(drafts[idx].uid)}
					onDeletePhoto={() => onDeletePhoto(drafts[idx].uid)}
					onTwoShotClick={() => onTwoShotClick(drafts[idx].uid)}
					onEditTwoShot={() => onEditTwoShot(drafts[idx].uid)}
					onDeleteTwoShot={() => onDeleteTwoShot(drafts[idx].uid)}
					onTwoShotDrop={(file) => onTwoShotDrop(drafts[idx].uid, file)}
				/>
			{/each}
		</div>
	{/if}
</div>

<!-- Sticky Bottom Action Bar (offset above MobileNav on <md screens) -->
<div
	class="fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 rounded-2xl md:left-0 md:right-0 md:bottom-0 md:rounded-none z-40 ios-liquid-glass-mobile-md md:bg-white/95 md:dark:bg-zinc-900/95 md:backdrop-blur-xl md:border-t md:border-gray-200 md:dark:border-zinc-800 px-4 py-2.5 sm:py-3 md:shadow-[0_-6px_24px_rgba(0,0,0,0.08)] md:dark:shadow-2xl"
>
	<div
		class="max-w-5xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 sm:gap-3"
	>
		<div
			class="text-xs sm:text-sm font-semibold text-gray-600 dark:text-gray-300 text-center sm:text-left"
		>
			{#if isSubmitting && saveProgressText}
				<span class="inline-flex items-center gap-2 text-red-600 dark:text-red-400 font-bold">
					<LoaderCircle class="w-4 h-4 animate-spin" />
					{saveProgressText}
				</span>
			{:else if needsReviewCount > 0}
				<button
					type="button"
					onclick={() => (filter = 'needs_review')}
					class="inline-flex items-center gap-1.5 text-amber-600 dark:text-amber-400 hover:underline font-bold cursor-pointer"
				>
					<AlertTriangle class="w-4 h-4" />
					{t('upload.multi.fixBeforeSave', { count: needsReviewCount })}
				</button>
			{:else if drafts.length > 0}
				<span
					class="inline-flex items-center gap-1.5 text-emerald-600 dark:text-emerald-400 font-bold"
				>
					<CircleCheck class="w-4 h-4" />
					{t('upload.multi.allReadyToSave', { count: drafts.length })}
				</span>
			{/if}
		</div>

		<button
			type="button"
			onclick={onSubmitAll}
			disabled={isSubmitting || !allValid}
			class="w-full sm:w-auto idol-gradient text-white px-6 sm:px-8 py-3 rounded-2xl font-bold text-sm sm:text-base shadow-lg shadow-red-200 dark:shadow-none hover:shadow-xl hover:scale-[1.01] transition-all flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed cursor-pointer disabled:shadow-none disabled:transform-none"
		>
			{#if isSubmitting}
				<LoaderCircle class="w-5 h-5 animate-spin" />
			{:else}
				<CircleCheck class="w-5 h-5" />
			{/if}
			{t('upload.multi.saveAllTickets', { count: drafts.length })}
		</button>
	</div>
</div>

<!-- Original Photo Modal -->
{#if showOriginalPhoto && sourceImage}
	<div
		class="fixed inset-0 z-[100] flex flex-col items-center justify-center p-4 gap-4"
		role="presentation"
	>
		<button
			type="button"
			class="absolute inset-0 w-full h-full bg-black/80 backdrop-blur-md border-none cursor-default"
			onclick={() => (showOriginalPhoto = false)}
			aria-label={t('common.close')}
		></button>

		<div
			class="relative bg-white dark:bg-zinc-900 rounded-3xl max-w-4xl w-full max-h-[85vh] overflow-hidden shadow-2xl border border-gray-200 dark:border-zinc-800 p-4 flex flex-col gap-3"
			onclick={(e) => e.stopPropagation()}
			role="presentation"
		>
			<div class="flex items-center justify-between">
				<h3 class="text-sm sm:text-base font-black text-gray-800 dark:text-white">
					{t('upload.multi.originalPhotoTitle')}
				</h3>
				<button
					type="button"
					onclick={() => (showOriginalPhoto = false)}
					class="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-zinc-800 text-gray-500 dark:text-gray-300 cursor-pointer"
					aria-label={t('common.close')}
				>
					<X class="w-5 h-5" />
				</button>
			</div>
			<div
				class="flex-1 overflow-auto flex items-center justify-center bg-zinc-950 rounded-2xl p-2"
			>
				<img
					src={sourceImage}
					alt={t('upload.multi.originalPhotoTitle')}
					class="max-w-full max-h-[72vh] object-contain rounded-xl"
				/>
			</div>
		</div>
	</div>
{/if}
