<script lang="ts">
	import { MapPin, StretchHorizontal, Grid3x3, Maximize } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import TheaterSeatMap from '$lib/components/TheaterSeatMap.svelte';
	import type { PublicProfileStyle } from '$lib/types';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		rowStats: { counts: Record<string, number>; maxCount: number; uniqueVisited: number };
		seatStats: Record<string, number>;
		isLoading?: boolean;
		style?: PublicProfileStyle;
	}

	let { rowStats, seatStats, isLoading = false, style = 'default' }: Props = $props();

	const { t } = useTranslation();
	let isDiary = $derived(style === 'diary');
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');
	let mapView: 'ROWS' | 'SEATS' = $state('SEATS');
	let isFullscreen = $state(false);
</script>

<div
	class={isDiary
		? 'diary-paper-card p-5 sm:p-6 pt-6 relative'
		: isMagazine
			? 'mag-card p-5 sm:p-6 relative'
			: isReceipt
				? 'rcpt-slip p-5 sm:p-6 relative'
				: isIdol
					? 'idol-card p-6 relative'
					: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 relative overflow-hidden transition-all duration-300 hover:shadow-red-500/15'}
>
	{#if isDiary}
		<DiaryFastener variant="pin" tone="sage" class="-top-2.5 left-1/2 -translate-x-1/2" />
	{/if}

	<div
		class="flex items-center justify-between mb-5 {isMagazine
			? 'border-b border-[var(--mag-rule)] pb-3'
			: isReceipt
				? 'border-b border-dashed border-[var(--rcpt-border-strong)] pb-3'
				: isIdol
					? 'idol-section-header'
					: ''}"
	>
		<h3
			class="text-[10px] sm:text-xs uppercase flex items-center gap-2 {isDiary
				? 'diary-section-eyebrow font-bold'
				: isMagazine
					? 'font-extrabold tracking-[0.22em] text-[var(--mag-ink)]'
					: isReceipt
						? 'font-extrabold tracking-[0.14em] text-[var(--rcpt-ink)]'
						: isIdol
							? 'font-extrabold tracking-[0.18em] text-[var(--idol-ink)]'
							: 'font-black tracking-[0.2em] text-gray-400'}"
		>
			{#if isMagazine}
				<span class="mag-issue-index">08</span>
			{:else if !isReceipt}
				{#if isDiary}
					<MapPin class="w-4 h-4 text-[var(--diary-accent)]" />
				{:else if isIdol}
					<MapPin class="w-4 h-4 text-[var(--idol-accent)]" />
				{:else}
					<span
						class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
						><MapPin class="w-4 h-4 text-white" /></span
					>
				{/if}
			{/if}
			{t('dashboard.seatMap.title')}
			{#if isIdol}
				<span class="idol-jp-sub hidden sm:inline">✦ 座席マップ</span>
			{/if}
		</h3>

		<div class="flex items-center">
			<div
				class="h-8 p-1 flex items-center gap-1 {isDiary
					? 'rounded-lg bg-[var(--diary-paper-soft)] border border-[var(--diary-border)]'
					: isMagazine
						? 'rounded-[2px] bg-[var(--mag-surface-alt)] border border-[var(--mag-rule-soft)]'
						: isReceipt
							? 'rounded-[2px] bg-[var(--rcpt-paper-alt)] border border-dashed border-[var(--rcpt-border-strong)]'
							: isIdol
								? 'rounded-lg bg-[var(--idol-surface-soft)] border border-[var(--idol-gold-border)]'
								: 'rounded-lg bg-gray-100 dark:bg-gray-800'}"
			>
				<button
					onclick={() => (mapView = 'ROWS')}
					class={`h-full aspect-square flex items-center justify-center transition-all cursor-pointer ${
						isMagazine || isReceipt ? 'rounded-[1px]' : 'rounded-md'
					} ${
						mapView === 'ROWS'
							? isDiary
								? 'bg-[var(--diary-paper)] text-[var(--diary-ink)] shadow-sm'
								: isMagazine
									? 'bg-[var(--mag-ink)] text-[var(--mag-surface)]'
									: isReceipt
										? 'bg-[var(--rcpt-ink)] text-[var(--rcpt-paper)]'
										: isIdol
											? 'bg-[var(--idol-accent)] text-white shadow-sm'
											: 'bg-white dark:bg-gray-700 text-gray-800 dark:text-gray-100 shadow-sm'
							: isDiary
								? 'text-[var(--diary-ink-muted)] hover:text-[var(--diary-ink)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)] hover:text-[var(--mag-ink)]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)] hover:text-[var(--rcpt-ink)]'
										: isIdol
											? 'text-[var(--idol-ink-muted)] hover:text-[var(--idol-ink)]'
											: 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
					}`}
				>
					<StretchHorizontal class="w-3.5 h-3.5" />
				</button>
				<button
					onclick={() => (mapView = 'SEATS')}
					class={`h-full aspect-square flex items-center justify-center transition-all cursor-pointer ${
						isMagazine || isReceipt ? 'rounded-[1px]' : 'rounded-md'
					} ${
						mapView === 'SEATS'
							? isDiary
								? 'bg-[var(--diary-paper)] text-[var(--diary-ink)] shadow-sm'
								: isMagazine
									? 'bg-[var(--mag-ink)] text-[var(--mag-surface)]'
									: isReceipt
										? 'bg-[var(--rcpt-ink)] text-[var(--rcpt-paper)]'
										: isIdol
											? 'bg-[var(--idol-accent)] text-white shadow-sm'
											: 'bg-white dark:bg-gray-700 text-gray-800 dark:text-gray-100 shadow-sm'
							: isDiary
								? 'text-[var(--diary-ink-muted)] hover:text-[var(--diary-ink)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)] hover:text-[var(--mag-ink)]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)] hover:text-[var(--rcpt-ink)]'
										: isIdol
											? 'text-[var(--idol-ink-muted)] hover:text-[var(--idol-ink)]'
											: 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
					}`}
				>
					<Grid3x3 class="w-3.5 h-3.5" />
				</button>
			</div>
			<button
				onclick={() => (isFullscreen = true)}
				class="sm:hidden h-8 w-8 p-1 rounded-lg flex items-center justify-center transition-all cursor-pointer shadow-sm ml-2 {isDiary
					? 'bg-[var(--diary-paper-soft)] border border-[var(--diary-border)] text-[var(--diary-ink-muted)] hover:text-[var(--diary-ink)]'
					: isMagazine
						? 'rounded-[2px] bg-[var(--mag-surface-alt)] border border-[var(--mag-rule-soft)] text-[var(--mag-ink-muted)]'
						: isReceipt
							? 'rounded-[2px] bg-[var(--rcpt-paper-alt)] border border-dashed border-[var(--rcpt-border-strong)] text-[var(--rcpt-ink-muted)]'
							: isIdol
								? 'bg-[var(--idol-surface-soft)] border border-[var(--idol-gold-border)] text-[var(--idol-ink-muted)] hover:text-[var(--idol-ink)]'
								: 'bg-gray-100 dark:bg-gray-800 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'}"
			>
				<Maximize class="w-3.5 h-3.5" />
			</button>
		</div>
	</div>

	<TheaterSeatMap
		embedded
		showHeader={false}
		{rowStats}
		{seatStats}
		{isLoading}
		bind:mapView
		bind:isFullscreen
	/>
</div>
