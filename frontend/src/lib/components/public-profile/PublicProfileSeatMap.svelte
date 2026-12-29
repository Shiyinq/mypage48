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
	let mapView: 'ROWS' | 'SEATS' = $state('SEATS');
	let isFullscreen = $state(false);
</script>

<div
	class={isDiary
		? 'diary-paper-card p-5 sm:p-6 pt-6 relative'
		: 'bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 relative overflow-hidden shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15'}
>
	{#if isDiary}
		<DiaryFastener variant="pin" tone="sage" class="-top-2.5 left-1/2 -translate-x-1/2" />
	{/if}

	<div class="flex items-center justify-between mb-5">
		<h3
			class="text-[10px] sm:text-xs uppercase flex items-center gap-2 {isDiary
				? 'diary-section-eyebrow font-bold'
				: 'font-black tracking-[0.2em] text-gray-400'}"
		>
			<MapPin class="w-4 h-4 {isDiary ? 'text-[var(--diary-accent)]' : 'text-red-500'}" />
			{t('dashboard.seatMap.title')}
		</h3>

		<div class="flex items-center">
			<div
				class="h-8 p-1 rounded-lg flex items-center gap-1 {isDiary
					? 'bg-[var(--diary-paper-soft)] border border-[var(--diary-border)]'
					: 'bg-gray-100 dark:bg-gray-800'}"
			>
				<button
					onclick={() => (mapView = 'ROWS')}
					class={`h-full aspect-square flex items-center justify-center rounded-md transition-all cursor-pointer ${
						mapView === 'ROWS'
							? isDiary
								? 'bg-[var(--diary-paper)] text-[var(--diary-ink)] shadow-sm'
								: 'bg-white dark:bg-gray-700 text-gray-800 dark:text-gray-100 shadow-sm'
							: isDiary
								? 'text-[var(--diary-ink-muted)] hover:text-[var(--diary-ink)]'
								: 'text-gray-400 hover:text-gray-600 dark:hover:text-gray-300'
					}`}
				>
					<StretchHorizontal class="w-3.5 h-3.5" />
				</button>
				<button
					onclick={() => (mapView = 'SEATS')}
					class={`h-full aspect-square flex items-center justify-center rounded-md transition-all cursor-pointer ${
						mapView === 'SEATS'
							? isDiary
								? 'bg-[var(--diary-paper)] text-[var(--diary-ink)] shadow-sm'
								: 'bg-white dark:bg-gray-700 text-gray-800 dark:text-gray-100 shadow-sm'
							: isDiary
								? 'text-[var(--diary-ink-muted)] hover:text-[var(--diary-ink)]'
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
