<script lang="ts">
	import { Ticket, Camera, Armchair, TrendingUp, ListMusic } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import type { PublicProfileStyle, WrappedStats } from '$lib/types';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		stats: WrappedStats;
		year?: number | null;
		style?: PublicProfileStyle;
	}

	let { stats, year = null, style = 'default' }: Props = $props();

	const { t } = useTranslation();
	let isDiary = $derived(style === 'diary');
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');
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
		<DiaryFastener variant="clip" tone="brass" class="-top-3 right-6 rotate-6" />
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
				<span class="mag-issue-index">01</span>
				{#if year}
					{t('profile.publicActivity.yearSummary', { year })}
				{:else}
					{t('profile.publicActivity.summary')}
				{/if}
			</span>
			<TrendingUp class="w-3.5 h-3.5 text-[var(--mag-accent)]" />
		{:else if isReceipt}
			<span>
				{#if year}
					{t('profile.publicActivity.yearSummary', { year })}
				{:else}
					{t('profile.publicActivity.summary')}
				{/if}
			</span>
			<span class="text-[9px] text-[var(--rcpt-ink-muted)]">#01</span>
		{:else if isIdol}
			<span class="flex items-center gap-2">
				<TrendingUp class="w-3.5 h-3.5 text-[var(--idol-accent)]" />
				{#if year}
					{t('profile.publicActivity.yearSummary', { year })}
				{:else}
					{t('profile.publicActivity.summary')}
				{/if}
			</span>
			<span class="idol-jp-sub">✦ サマリー</span>
		{:else}
			{#if isDiary}
				<TrendingUp class="w-4 h-4 text-[var(--diary-accent)]" />
			{:else}
				<span
					class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
					><TrendingUp class="w-4 h-4 text-white" /></span
				>
			{/if}
			{#if year}
				{t('profile.publicActivity.yearSummary', { year })}
			{:else}
				{t('profile.publicActivity.summary')}
			{/if}
		{/if}
	</h3>

	{#if isReceipt}
		<!-- Receipt Line-Item Tallies -->
		<div class="flex-1 flex flex-col justify-between gap-3">
			<div class="space-y-3.5 text-xs">
				<div class="flex items-baseline">
					<span class="uppercase font-bold text-[var(--rcpt-ink-secondary)] whitespace-nowrap">
						{t('profile.stats.totalShows')}
					</span>
					<span class="rcpt-leader"></span>
					<span class="text-xl font-extrabold text-[var(--rcpt-accent)] tabular-nums">
						{stats.totalShows}
					</span>
				</div>

				<div class="flex items-baseline">
					<span class="uppercase font-bold text-[var(--rcpt-ink-secondary)] whitespace-nowrap">
						{t('dashboard.theater.topRow')}
					</span>
					<span class="rcpt-leader"></span>
					<span class="text-lg font-extrabold text-[var(--rcpt-ink)] tabular-nums">
						{stats.topRow || '-'}{#if stats.topRowCount}<span
								class="text-[11px] font-bold text-[var(--rcpt-ink-muted)] ml-1"
								>({stats.topRowCount}x)</span
							>{/if}
					</span>
				</div>

				<div class="flex items-baseline">
					<span class="uppercase font-bold text-[var(--rcpt-ink-secondary)] whitespace-nowrap">
						{t('dashboard.twoShot.twoShotTitle')}
					</span>
					<span class="rcpt-leader"></span>
					<span class="text-xl font-extrabold text-[var(--rcpt-ink)] tabular-nums">
						{stats.totalTwoShots}
					</span>
				</div>

				<div class="pt-3 rcpt-rule">
					<div
						class="text-[10px] font-bold uppercase tracking-wider text-[var(--rcpt-ink-muted)] mb-1"
					>
						{t('dashboard.theater.topShow')}
					</div>
					<div class="flex items-baseline justify-between gap-2">
						<span
							class="text-xs font-extrabold text-[var(--rcpt-ink)] leading-snug"
							title={stats.topShow || undefined}
						>
							{stats.topShow || '-'}
						</span>
						{#if stats.topShowCount}
							<span
								class="text-[11px] font-extrabold text-[var(--rcpt-accent)] whitespace-nowrap flex-shrink-0"
							>
								x{stats.topShowCount}
							</span>
						{/if}
					</div>
				</div>
			</div>

			<div
				class="pt-3 rcpt-rule flex items-center justify-between text-[10px] font-bold uppercase tracking-widest text-[var(--rcpt-ink-muted)]"
			>
				<span>STATUS</span>
				<span class="text-[var(--rcpt-ink)]">VERIFIED</span>
			</div>
		</div>
	{:else}
		<div class="flex-1 flex flex-col gap-3">
			<!-- Total Shows -->
			<div
				class="flex items-center gap-3 p-3 {isDiary
					? 'diary-note-inset'
					: isMagazine
						? 'mag-cell'
						: isIdol
							? 'idol-tile'
							: 'rounded-2xl bg-red-50/60 dark:bg-red-950/20 border border-red-100/60 dark:border-red-900/20'}"
			>
				<div
					class="w-10 h-10 flex items-center justify-center flex-shrink-0 {isDiary
						? 'rounded-lg bg-[var(--diary-accent-soft)] text-[var(--diary-accent)] border border-[var(--diary-accent)]/25'
						: isMagazine
							? 'rounded-[2px] bg-[var(--mag-accent)] text-white'
							: isIdol
								? 'rounded-xl idol-crest-badge'
								: 'rounded-xl bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)] text-white'}"
				>
					<Ticket class="w-5 h-5" />
				</div>
				<div class="min-w-0 flex-1">
					<div
						class="text-2xl sm:text-3xl leading-none {isDiary
							? 'diary-serif font-bold text-[var(--diary-accent)] tabular-nums'
							: isMagazine
								? 'mag-display font-extrabold text-[var(--mag-ink)] tabular-nums'
								: isIdol
									? 'idol-display font-bold text-[var(--idol-accent)] tabular-nums'
									: 'font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-br from-red-600 to-red-400'}"
					>
						{stats.totalShows}
					</div>
					<div
						class="text-[9px] sm:text-[10px] font-bold uppercase tracking-widest mt-1 {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isIdol
									? 'text-[var(--idol-ink-muted)]'
									: 'text-gray-400'}"
					>
						{t('profile.stats.totalShows')}
					</div>
				</div>
			</div>

			<!-- Top Row -->
			<div
				class="flex items-center gap-3 p-3 {isDiary
					? 'diary-note-inset'
					: isMagazine
						? 'mag-cell'
						: isIdol
							? 'idol-tile'
							: 'rounded-2xl bg-purple-50/60 dark:bg-purple-950/20 border border-purple-100/60 dark:border-purple-900/20'}"
			>
				<div
					class="w-10 h-10 flex items-center justify-center flex-shrink-0 {isDiary
						? 'rounded-lg bg-[var(--diary-plum-soft)] text-[var(--diary-plum)] border border-[var(--diary-plum)]/25'
						: isMagazine
							? 'rounded-[2px] bg-[var(--mag-ink)] text-[var(--mag-surface)]'
							: isIdol
								? 'rounded-xl bg-[var(--idol-navy-soft)] text-[var(--idol-navy)] border border-[var(--idol-navy)]/25'
								: 'rounded-xl bg-gradient-to-br from-purple-400 to-purple-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(168,85,247,0.45)] text-white'}"
				>
					<Armchair class="w-5 h-5" />
				</div>
				<div class="min-w-0 flex-1">
					<div class="flex items-baseline gap-1.5">
						<div
							class="text-2xl sm:text-3xl leading-none {isDiary
								? 'diary-serif font-bold text-[var(--diary-plum)]'
								: isMagazine
									? 'mag-display font-extrabold text-[var(--mag-ink)]'
									: isIdol
										? 'idol-display font-bold text-[var(--idol-navy)]'
										: 'font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-br from-purple-600 to-purple-400'}"
						>
							{stats.topRow || '-'}
						</div>
						{#if stats.topRowCount}
							<span
								class="text-[9px] font-bold px-1.5 py-0.5 {isDiary
									? 'rounded-md bg-[var(--diary-plum-soft)] text-[var(--diary-plum)] border border-dashed border-[var(--diary-plum)]/40'
									: isMagazine
										? 'rounded-[2px] bg-[var(--mag-accent-soft)] text-[var(--mag-accent)] border border-[var(--mag-accent)]/30'
										: isIdol
											? 'rounded-full bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]'
											: 'text-purple-500 bg-purple-100 dark:bg-purple-900/30 rounded-full border border-purple-200 dark:border-purple-800/50'}"
							>
								{stats.topRowCount}x
							</span>
						{/if}
					</div>
					<div
						class="text-[9px] sm:text-[10px] font-bold uppercase tracking-widest mt-1 {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isIdol
									? 'text-[var(--idol-ink-muted)]'
									: 'text-gray-400'}"
					>
						{t('dashboard.theater.topRow')}
					</div>
				</div>
			</div>

			<!-- 2-Shot Total -->
			<div
				class="flex items-center gap-3 p-3 {isDiary
					? 'diary-note-inset'
					: isMagazine
						? 'mag-cell'
						: isIdol
							? 'idol-tile'
							: 'rounded-2xl bg-pink-50/60 dark:bg-pink-950/20 border border-pink-100/60 dark:border-pink-900/20'}"
			>
				<div
					class="w-10 h-10 flex items-center justify-center flex-shrink-0 {isDiary
						? 'rounded-lg bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] border border-[var(--diary-rose)]/25'
						: isMagazine
							? 'rounded-[2px] bg-[var(--mag-surface)] text-[var(--mag-accent)] border border-[var(--mag-rule)]'
							: isIdol
								? 'rounded-xl bg-[var(--idol-accent-soft)] text-[var(--idol-accent)] border border-[var(--idol-gold-border)]'
								: 'rounded-xl bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] text-white'}"
				>
					<Camera class="w-5 h-5" />
				</div>
				<div class="min-w-0 flex-1">
					<div
						class="text-2xl sm:text-3xl leading-none {isDiary
							? 'diary-serif font-bold text-[var(--diary-rose)] tabular-nums'
							: isMagazine
								? 'mag-display font-extrabold text-[var(--mag-accent)] tabular-nums'
								: isIdol
									? 'idol-display font-bold text-[var(--idol-accent)] tabular-nums'
									: 'font-black tracking-tighter text-transparent bg-clip-text bg-gradient-to-br from-pink-600 to-pink-400'}"
					>
						{stats.totalTwoShots}
					</div>
					<div
						class="text-[9px] sm:text-[10px] font-bold uppercase tracking-widest mt-1 {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isIdol
									? 'text-[var(--idol-ink-muted)]'
									: 'text-gray-400'}"
					>
						{t('dashboard.twoShot.twoShotTitle')}
					</div>
				</div>
			</div>

			<!-- Top Setlist -->
			<div
				class="flex items-center gap-3 p-3 {isDiary
					? 'diary-note-inset'
					: isMagazine
						? 'mag-cell'
						: isIdol
							? 'idol-tile'
							: 'rounded-2xl bg-amber-50/60 dark:bg-amber-950/20 border border-amber-100/60 dark:border-amber-900/20'}"
			>
				<div
					class="w-10 h-10 flex items-center justify-center flex-shrink-0 {isDiary
						? 'rounded-lg bg-[var(--diary-amber-soft)] text-[var(--diary-amber)] border border-[var(--diary-amber)]/25'
						: isMagazine
							? 'rounded-[2px] bg-[var(--mag-surface)] text-[var(--mag-ink)] border border-[var(--mag-rule)]'
							: isIdol
								? 'rounded-xl bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]'
								: 'rounded-xl bg-gradient-to-br from-amber-400 to-amber-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(245,158,11,0.45)] text-white'}"
				>
					<ListMusic class="w-5 h-5" />
				</div>
				<div class="min-w-0 flex-1">
					<div class="flex items-baseline gap-1.5">
						<div
							class="text-sm sm:text-base leading-tight {isDiary
								? 'diary-serif font-bold text-[var(--diary-amber)]'
								: isMagazine
									? 'mag-editorial-serif font-bold text-[var(--mag-ink)]'
									: isIdol
										? 'idol-serif font-bold text-[var(--idol-ink)]'
										: 'font-black tracking-tight text-transparent bg-clip-text bg-gradient-to-br from-amber-700 to-amber-500'}"
							title={stats.topShow || undefined}
						>
							{stats.topShow || '-'}
						</div>
						{#if stats.topShowCount}
							<span
								class="flex-shrink-0 text-[9px] font-bold px-1.5 py-0.5 {isDiary
									? 'rounded-md bg-[var(--diary-amber-soft)] text-[var(--diary-amber)] border border-dashed border-[var(--diary-amber)]/40'
									: isMagazine
										? 'rounded-[2px] bg-[var(--mag-ink)] text-[var(--mag-surface)]'
										: isIdol
											? 'rounded-full bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]'
											: 'text-amber-600 dark:text-amber-500 bg-amber-100 dark:bg-amber-900/30 rounded-full border border-amber-200 dark:border-amber-800/50'}"
							>
								{stats.topShowCount}x
							</span>
						{/if}
					</div>
					<div
						class="text-[9px] sm:text-[10px] font-bold uppercase tracking-widest mt-1 {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isIdol
									? 'text-[var(--idol-ink-muted)]'
									: 'text-gray-400'}"
					>
						{t('dashboard.theater.topShow')}
					</div>
				</div>
			</div>
		</div>
	{/if}
</div>
