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
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');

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
		if (isMagazine) {
			if (index === 0) return 'mag-badge-accent';
			return 'mag-badge-solid';
		}
		if (isIdol) {
			if (index === 0) return 'idol-crest-badge';
			return 'bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]';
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
		: isMagazine
			? 'mag-card p-5 sm:p-6 flex flex-col h-full'
			: isReceipt
				? 'rcpt-slip p-5 sm:p-6 flex flex-col h-full'
				: isIdol
					? 'idol-card p-6 flex flex-col h-full'
					: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 flex flex-col h-full transition-all duration-300 hover:shadow-red-500/15'}
>
	{#if isDiary}
		<DiaryFastener variant="clip" tone="bronze" class="-top-3 right-6 -rotate-6" />
	{/if}

	<h3
		class="mb-5 flex items-center gap-2 {isDiary
			? 'text-[10px] sm:text-xs uppercase diary-section-eyebrow font-bold'
			: isMagazine
				? 'mag-section-header justify-between'
				: isReceipt
					? 'rcpt-section-title justify-between'
					: isIdol
						? 'idol-section-header justify-between text-[10px] sm:text-xs font-extrabold uppercase tracking-[0.18em] text-[var(--idol-ink)]'
						: 'font-black text-[10px] sm:text-xs uppercase tracking-[0.2em] text-gray-400'}"
	>
		{#if isMagazine}
			<span class="flex items-center gap-2">
				<span class="mag-issue-index">03</span>
				{t('profile.publicActivity.topSetlists')}
			</span>
			<ListMusic class="w-3.5 h-3.5 text-[var(--mag-accent)]" />
		{:else if isReceipt}
			<span>{t('profile.publicActivity.topSetlists')}</span>
			<span class="text-[9px] text-[var(--rcpt-ink-muted)]">#03</span>
		{:else if isIdol}
			<span class="flex items-center gap-2">
				<ListMusic class="w-3.5 h-3.5 text-[var(--idol-accent)]" />
				{t('profile.publicActivity.topSetlists')}
			</span>
			<span class="idol-jp-sub">✦ セットリスト</span>
		{:else}
			{#if isDiary}
				<ListMusic class="w-4 h-4 text-[var(--diary-sage)]" />
			{:else}
				<span
					class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
					><ListMusic class="w-4 h-4 text-white" /></span
				>
			{/if}
			{t('profile.publicActivity.topSetlists')}
		{/if}
	</h3>

	<div class="flex-1 overflow-y-auto pr-1 custom-scrollbar">
		{#if topSetlists && topSetlists.length > 0}
			<div
				class={isDiary
					? 'divide-y divide-dashed divide-[var(--diary-border-strong)]'
					: isMagazine
						? 'divide-y divide-[var(--mag-rule-soft)]'
						: isReceipt
							? 'divide-y divide-dashed divide-[var(--rcpt-border)]'
							: 'space-y-3'}
			>
				{#each topSetlists as setlist, index}
					{#if isReceipt}
						<div class="flex items-baseline gap-2 py-2.5 first:pt-0.5 text-xs">
							<span class="text-[10px] font-bold text-[var(--rcpt-ink-muted)] w-5 flex-shrink-0">
								0{index + 1}
							</span>
							<span class="font-bold text-[var(--rcpt-ink)] break-words flex-1 leading-snug">
								{setlist.title}
							</span>
							<span
								class="font-extrabold flex-shrink-0 tabular-nums {index === 0
									? 'text-[var(--rcpt-accent)]'
									: 'text-[var(--rcpt-ink)]'}"
							>
								x{setlist.count}
							</span>
						</div>
					{:else}
						<div
							class="flex items-center gap-3 {isDiary
								? 'py-3 px-1.5 first:pt-1'
								: isMagazine
									? 'py-3 first:pt-0.5'
									: isIdol
										? 'idol-tile p-2.5'
										: 'p-2.5 rounded-2xl bg-red-50/40 dark:bg-red-950/10 border border-red-100/50 dark:border-red-900/20'}"
						>
							<div
								class="flex-shrink-0 flex items-center justify-center w-7 h-7 font-black text-xs {isMagazine
									? 'rounded-[2px] text-[10px]'
									: 'rounded-full'} {rankStyle(index)}"
							>
								{isMagazine ? `0${index + 1}` : index + 1}
							</div>

							<div class="flex-1 min-w-0">
								<p
									class="text-sm break-words leading-tight {isDiary
										? 'diary-serif font-bold text-[var(--diary-ink)]'
										: isMagazine
											? 'mag-editorial-serif font-bold text-[var(--mag-ink)]'
											: isIdol
												? 'idol-serif font-bold text-[var(--idol-ink)]'
												: 'font-bold text-gray-900 dark:text-gray-100'}"
								>
									{setlist.title}
								</p>
								<div
									class="flex items-center gap-1.5 text-xs font-medium mt-0.5 {isDiary
										? 'text-[var(--diary-ink-muted)]'
										: isMagazine
											? 'text-[11px] uppercase tracking-wider text-[var(--mag-ink-muted)]'
											: isIdol
												? 'text-[var(--idol-ink-muted)]'
												: 'text-gray-400'}"
								>
									<Eye class="w-3 h-3" />
									{t('profile.publicActivity.watchedTimes', { count: setlist.count })}
								</div>
							</div>
						</div>
					{/if}
				{/each}
			</div>
		{:else}
			<div
				class="h-full flex flex-col items-center justify-center text-center py-8 {isDiary
					? 'text-[var(--diary-ink-muted)]'
					: isMagazine
						? 'text-[var(--mag-ink-muted)]'
						: isReceipt
							? 'text-[var(--rcpt-ink-muted)]'
							: 'text-gray-400'}"
			>
				<div
					class="w-14 h-14 rounded-2xl mb-3 flex items-center justify-center {isDiary
						? 'bg-[var(--diary-sage-soft)] border border-dashed border-[var(--diary-sage)]/30'
						: isMagazine
							? 'rounded-[2px] bg-[var(--mag-surface-alt)] border border-[var(--mag-rule-soft)]'
							: isReceipt
								? 'rounded-[2px] bg-[var(--rcpt-paper-alt)] border border-dashed border-[var(--rcpt-border-strong)]'
								: 'bg-red-50 dark:bg-red-900/20'}"
				>
					<Calendar
						class="w-7 h-7 opacity-40 {isDiary
							? 'text-[var(--diary-sage)]'
							: isMagazine
								? 'text-[var(--mag-accent)]'
								: isReceipt
									? 'text-[var(--rcpt-ink)]'
									: 'text-red-500'}"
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
