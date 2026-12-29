<script lang="ts">
	import { Calendar, ListMusic, Eye } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import type { PublicProfileStyle } from '$lib/types';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		showCounts?: Record<string, number>;
		style?: PublicProfileStyle;
	}

	let { showCounts, style = 'default' }: Props = $props();

	const { t } = useTranslation();
	let isDiary = $derived(style === 'diary');

	let topSetlists = $derived(
		Object.entries(showCounts || {})
			.sort((a, b) => b[1] - a[1])
			.slice(0, 5)
			.map(([title, count]) => ({ title, count }))
	);

	function rankStyle(index: number): string {
		if (isDiary) {
			if (index === 0)
				return 'bg-[var(--diary-amber-soft)] text-[var(--diary-amber)] border border-[var(--diary-amber)]/40';
			if (index === 1)
				return 'bg-[var(--diary-paper-soft)] text-[var(--diary-ink-secondary)] border border-[var(--diary-border-strong)]';
			if (index === 2)
				return 'bg-[var(--diary-accent-soft)] text-[var(--diary-accent)] border border-[var(--diary-accent)]/35';
			return 'bg-[var(--diary-sage-soft)] text-[var(--diary-sage)] border border-[var(--diary-sage)]/35';
		}
		if (index === 0)
			return 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900/30 dark:text-yellow-500';
		if (index === 1) return 'bg-gray-200 text-gray-600 dark:bg-zinc-800 dark:text-gray-400';
		if (index === 2)
			return 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-500';
		return 'bg-red-50 text-red-500 dark:bg-red-900/20';
	}
</script>

<div
	class={isDiary
		? 'diary-paper-card p-5 sm:p-6 pt-6 flex flex-col h-full'
		: 'bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 flex flex-col h-full shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15'}
>
	{#if isDiary}
		<DiaryFastener variant="clip" tone="bronze" class="-top-3 right-6 -rotate-6" />
	{/if}

	<h3
		class="text-[10px] sm:text-xs uppercase mb-5 flex items-center gap-2 {isDiary
			? 'diary-section-eyebrow font-bold'
			: 'font-black tracking-[0.2em] text-gray-400'}"
	>
		<ListMusic class="w-4 h-4 {isDiary ? 'text-[var(--diary-sage)]' : 'text-red-500'}" />
		{t('profile.publicActivity.topSetlists')}
	</h3>

	<div class="flex-1 overflow-y-auto pr-1 custom-scrollbar">
		{#if topSetlists && topSetlists.length > 0}
			<div
				class={isDiary ? 'divide-y divide-dashed divide-[var(--diary-border-strong)]' : 'space-y-3'}
			>
				{#each topSetlists as setlist, index}
					<div
						class="flex items-center gap-3 {isDiary
							? 'py-3 px-1.5 first:pt-1'
							: 'p-2.5 rounded-2xl bg-red-50/40 dark:bg-red-950/10 border border-red-100/50 dark:border-red-900/20'}"
					>
						<div
							class="flex-shrink-0 flex items-center justify-center w-7 h-7 rounded-full font-black text-xs {rankStyle(
								index
							)}"
						>
							{index + 1}
						</div>

						<div class="flex-1 min-w-0">
							<p
								class="text-sm break-words leading-tight {isDiary
									? 'diary-serif font-bold text-[var(--diary-ink)]'
									: 'font-bold text-gray-900 dark:text-gray-100'}"
							>
								{setlist.title}
							</p>
							<div
								class="flex items-center gap-1.5 text-xs font-medium mt-0.5 {isDiary
									? 'text-[var(--diary-ink-muted)]'
									: 'text-gray-400'}"
							>
								<Eye class="w-3 h-3" />
								{t('profile.publicActivity.watchedTimes', { count: setlist.count })}
							</div>
						</div>
					</div>
				{/each}
			</div>
		{:else}
			<div
				class="h-full flex flex-col items-center justify-center text-center py-8 {isDiary
					? 'text-[var(--diary-ink-muted)]'
					: 'text-gray-400'}"
			>
				<div
					class="w-14 h-14 rounded-2xl mb-3 flex items-center justify-center {isDiary
						? 'bg-[var(--diary-sage-soft)] border border-dashed border-[var(--diary-sage)]/30'
						: 'bg-red-50 dark:bg-red-900/20'}"
				>
					<Calendar
						class="w-7 h-7 opacity-40 {isDiary ? 'text-[var(--diary-sage)]' : 'text-red-500'}"
					/>
				</div>
				<p class="text-xs font-bold uppercase tracking-wide opacity-60">
					{t('profile.recentActivity.noActivity')}
				</p>
			</div>
		{/if}
	</div>
</div>

<style>
	.custom-scrollbar::-webkit-scrollbar {
		width: 4px;
	}
	.custom-scrollbar::-webkit-scrollbar-track {
		background: transparent;
	}
	.custom-scrollbar::-webkit-scrollbar-thumb {
		background: rgba(156, 163, 175, 0.2);
		border-radius: 4px;
	}
	.custom-scrollbar::-webkit-scrollbar-thumb:hover {
		background: rgba(156, 163, 175, 0.4);
	}
</style>
