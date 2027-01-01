<script lang="ts">
	import { Crown, Flag, Flame, Heart, Sprout, Star, Users } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getTeamColors } from '$lib/constants/teamColors';
	import { JKT48_TEAM_ICON } from '$lib/constants/jkt48Icon';
	import type { PublicProfileStyle, WrappedStats } from '$lib/types';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		wrapped: WrappedStats;
		style?: PublicProfileStyle;
	}

	let { wrapped, style = 'default' }: Props = $props();

	const { t } = useTranslation();
	const TOTAL_TEAM_TYPES = 5;

	let isDiary = $derived(style === 'diary');
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');

	let topTeam = $derived(wrapped.topTeams?.[0] ?? null);
	let otherTopTeams = $derived(wrapped.topTeams?.slice(1, 5) ?? []);

	function getTeamDisplayName(team: string): string {
		const key = team.toUpperCase();
		if (key === 'LOVE') return t('wrapped.topTeams.names.love');
		if (key === 'DREAM') return t('wrapped.topTeams.names.dream');
		if (key === 'PASSION') return t('wrapped.topTeams.names.passion');
		if (key === 'TRAINEE') return t('wrapped.topTeams.names.trainee');
		if (key === 'JKT48') return t('wrapped.topTeams.names.jkt48');
		return team;
	}

	function getTeamSubtitle(team: string): string {
		const key = team.toUpperCase();
		if (key === 'LOVE' || key === 'DREAM' || key === 'PASSION') {
			return t('wrapped.topTeams.subtitles.team');
		}
		if (key === 'TRAINEE') return t('wrapped.topTeams.subtitles.trainee');
		return t('wrapped.topTeams.subtitles.regular');
	}

	function rankBadgeStyle(rankIndex: number): string {
		if (isDiary) {
			if (rankIndex === 0)
				return 'bg-[var(--diary-amber-soft)] text-[var(--diary-amber)] border border-[var(--diary-amber)]/40';
			if (rankIndex === 1)
				return 'bg-[var(--diary-paper-soft)] text-[var(--diary-ink-secondary)] border border-[var(--diary-border-strong)]';
			if (rankIndex === 2)
				return 'bg-[var(--diary-accent-soft)] text-[var(--diary-accent)] border border-[var(--diary-accent)]/35';
			return 'bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] border border-[var(--diary-rose)]/35';
		}
		if (isMagazine) {
			return rankIndex === 0 ? 'mag-badge-accent' : 'mag-badge-solid';
		}
		if (isReceipt) {
			return 'bg-[var(--rcpt-paper)] text-[var(--rcpt-ink)] border border-[var(--rcpt-border-strong)]';
		}
		if (isIdol) {
			return rankIndex === 0
				? 'idol-crest-badge'
				: 'bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]';
		}
		if (rankIndex === 0)
			return 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900/30 dark:text-yellow-500';
		if (rankIndex === 1) return 'bg-gray-200 text-gray-600 dark:bg-zinc-800 dark:text-gray-400';
		if (rankIndex === 2)
			return 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-500';
		return 'bg-red-50 text-red-500 dark:bg-red-900/20 dark:text-red-400';
	}
</script>

{#snippet teamEmblemIcon(team: string, sizeClass: string)}
	{@const key = team.toUpperCase()}
	{#if key === 'LOVE'}
		<Heart class="{sizeClass} fill-current" />
	{:else if key === 'DREAM'}
		<Star class="{sizeClass} fill-current" />
	{:else if key === 'PASSION'}
		<Flame class="{sizeClass} fill-current" />
	{:else if key === 'TRAINEE'}
		<Sprout class={sizeClass} />
	{:else}
		<img src={JKT48_TEAM_ICON} alt="JKT48" class="w-full h-full object-cover" />
	{/if}
{/snippet}

<div
	class={isDiary
		? 'diary-paper-card p-5 sm:p-6 pt-6'
		: isMagazine
			? 'mag-card p-5 sm:p-6'
			: isReceipt
				? 'rcpt-slip p-5 sm:p-6'
				: isIdol
					? 'idol-card p-6'
					: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 transition-all duration-300 hover:shadow-red-500/15'}
>
	{#if isDiary}
		<DiaryFastener variant="pin" tone="rose" class="-top-2.5 left-1/2 -translate-x-1/2" />
	{/if}

	<div
		class="flex flex-wrap items-center justify-between gap-2.5 mb-4 sm:mb-5 {isMagazine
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
				<span class="mag-issue-index">05</span>
			{:else if !isReceipt}
				{#if isDiary}
					<Flag class="w-4 h-4 text-[var(--diary-accent)]" />
				{:else if isIdol}
					<Flag class="w-4 h-4 text-[var(--idol-accent)]" />
				{:else}
					<span
						class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
						><Flag class="w-4 h-4 text-white" /></span
					>
				{/if}
			{/if}
			{t('wrapped.topTeams.eyebrow')}
			{#if isIdol}
				<span class="idol-jp-sub hidden sm:inline">✦ 出演チーム</span>
			{/if}
		</h3>

		{#if wrapped.topTeams && wrapped.topTeams.length > 0}
			<span
				class="inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1 text-[11px] sm:text-xs font-bold whitespace-nowrap flex-shrink-0 {isDiary
					? 'rounded-lg bg-[var(--diary-rose-soft)] border border-dashed border-[var(--diary-rose)]/45 text-[var(--diary-rose)]'
					: isMagazine
						? 'mag-badge-solid text-[10px] uppercase tracking-wider'
						: isReceipt
							? 'rounded-[2px] border border-dashed border-[var(--rcpt-border-strong)] text-[var(--rcpt-ink)] text-[10px]'
							: isIdol
								? 'rounded-full bg-[var(--idol-accent-soft)] border border-[var(--idol-gold-border)] text-[var(--idol-accent)]'
								: 'rounded-full bg-pink-50 dark:bg-pink-950/30 border border-pink-200/70 dark:border-pink-900/40 text-pink-600 dark:text-pink-400'}"
			>
				<Users class="w-3.5 h-3.5 flex-shrink-0" />
				{wrapped.topTeams.length} / {TOTAL_TEAM_TYPES}
				{t('wrapped.topTeams.teamsUnit')}
			</span>
		{/if}
	</div>

	{#if topTeam}
		{@const topColors = getTeamColors(topTeam.team)}
		<div class="grid grid-cols-1 lg:grid-cols-12 gap-3.5 sm:gap-5 items-stretch">
			<!-- #1 Team Spotlight -->
			<div
				class="lg:col-span-5 flex flex-row sm:flex-col items-center sm:text-center sm:justify-center gap-4 sm:gap-0 {isDiary
					? 'diary-note-inset p-4 sm:p-6 relative'
					: isMagazine
						? 'mag-cell p-4 sm:p-6 relative border-t-2 border-t-[var(--mag-accent)]'
						: isReceipt
							? 'rcpt-box p-4 sm:p-6 relative'
							: isIdol
								? 'idol-tile p-4 sm:p-6 relative border-[var(--idol-gold-border)]'
								: 'rounded-2xl p-4 sm:p-6 bg-gradient-to-br from-red-50 via-pink-50/70 to-white dark:from-red-950/30 dark:via-pink-950/15 dark:to-zinc-900 border border-red-100 dark:border-red-900/30'}"
			>
				<div class="relative sm:mb-4 flex-shrink-0">
					{#if isDiary}
						<div class="diary-polaroid p-1.5 pb-4 sm:p-2 sm:pb-5 -rotate-2 hover:rotate-0 relative">
							<DiaryFastener
								variant="clip"
								tone="brass"
								size="sm"
								class="-top-3 right-2 rotate-6"
							/>
							<div
								class="w-20 h-20 sm:w-28 sm:h-28 rounded-[2px] overflow-hidden flex items-center justify-center border border-[var(--diary-border)]"
								style="background-color: {topColors.badgeBg}18; color: {topColors.badgeText};"
							>
								{@render teamEmblemIcon(topTeam.team, 'w-10 h-10 sm:w-12 sm:h-12')}
							</div>
							<div
								class="absolute -bottom-2 left-1/2 -translate-x-1/2 px-2 sm:px-2.5 py-0.5 rounded-md bg-amber-300 text-amber-950 font-black text-[10px] sm:text-xs shadow-sm border border-amber-500/40 flex items-center gap-0.5 sm:gap-1 whitespace-nowrap"
							>
								<Crown class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0" />
								#1
							</div>
						</div>
					{:else if isMagazine}
						<div class="mag-photo-frame relative">
							<div
								class="w-20 h-24 sm:w-28 sm:h-32 overflow-hidden flex items-center justify-center"
								style="background-color: {topColors.badgeBg}18; color: {topColors.badgeText};"
							>
								{@render teamEmblemIcon(topTeam.team, 'w-10 h-10 sm:w-12 sm:h-12')}
							</div>
							<div
								class="absolute -top-2 -left-2 mag-badge-accent px-2 py-0.5 font-extrabold text-[10px] tracking-widest whitespace-nowrap"
							>
								#01
							</div>
						</div>
					{:else if isReceipt}
						<div
							class="p-1.5 border border-dashed border-[var(--rcpt-border-strong)] bg-[var(--rcpt-paper)] relative"
						>
							<div
								class="w-20 h-20 sm:w-24 sm:h-24 overflow-hidden flex items-center justify-center"
								style="background-color: {topColors.badgeBg}18; color: {topColors.badgeText};"
							>
								{@render teamEmblemIcon(topTeam.team, 'w-9 h-9 sm:w-11 sm:h-11')}
							</div>
							<div
								class="absolute -top-2 -left-2 px-1.5 py-0.5 bg-[var(--rcpt-accent)] text-white font-extrabold text-[10px] whitespace-nowrap"
							>
								#01
							</div>
						</div>
					{:else if isIdol}
						<div class="idol-photocard p-1.5 pb-4 sm:p-2 sm:pb-5 relative">
							<div
								class="w-20 h-20 sm:w-28 sm:h-28 rounded-[3px] overflow-hidden flex items-center justify-center"
								style="background-color: {topColors.badgeBg}18; color: {topColors.badgeText};"
							>
								{@render teamEmblemIcon(topTeam.team, 'w-10 h-10 sm:w-12 sm:h-12')}
							</div>
							<div
								class="absolute -bottom-2.5 left-1/2 -translate-x-1/2 idol-crest-badge px-2.5 py-0.5 rounded-full font-black text-[10px] sm:text-xs flex items-center gap-0.5 sm:gap-1 whitespace-nowrap"
							>
								<Crown class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0 text-amber-200" />
								#1
							</div>
						</div>
					{:else}
						<div
							class="w-20 h-20 sm:w-28 sm:h-28 rounded-full p-1 shadow-lg sm:shadow-xl"
							style="background: linear-gradient(135deg, {topColors.ring}, {topColors.glow}99);"
						>
							<div
								class="w-full h-full rounded-full overflow-hidden flex items-center justify-center border-2 border-white dark:border-zinc-900 bg-white dark:bg-zinc-900"
								style="color: {topColors.badgeText};"
							>
								<div
									class="w-full h-full rounded-full overflow-hidden flex items-center justify-center"
									style="background-color: {topColors.badgeBg}18;"
								>
									{@render teamEmblemIcon(topTeam.team, 'w-9 h-9 sm:w-12 sm:h-12')}
								</div>
							</div>
						</div>
						<div
							class="absolute -bottom-1.5 sm:-bottom-2 left-1/2 -translate-x-1/2 px-2 sm:px-2.5 py-0.5 rounded-full bg-yellow-400 text-zinc-950 font-black text-[10px] sm:text-xs shadow-md flex items-center gap-0.5 sm:gap-1 whitespace-nowrap"
						>
							<Crown class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0" />
							#1
						</div>
					{/if}
				</div>

				<div class="min-w-0 flex-1 sm:flex-initial">
					<h4
						class="text-base sm:text-xl leading-tight sm:mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'mag-display text-lg sm:text-2xl font-bold text-[var(--mag-ink)]'
								: isReceipt
									? 'font-extrabold uppercase text-sm sm:text-base text-[var(--rcpt-ink)]'
									: isIdol
										? 'idol-display text-lg sm:text-xl font-bold text-[var(--idol-ink)]'
										: 'font-black text-gray-900 dark:text-white'}"
					>
						{getTeamDisplayName(topTeam.team)}
					</h4>

					<div class="flex flex-wrap items-center sm:justify-center gap-1.5 sm:gap-2 mt-1">
						<span
							class="inline-flex items-center gap-1.5 text-[11px] sm:text-xs font-bold {isDiary
								? 'text-[var(--diary-ink-muted)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)] uppercase tracking-wider text-[10px]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)] text-[10px]'
										: isIdol
											? 'text-[var(--idol-ink-muted)]'
											: 'text-gray-500 dark:text-zinc-400'}"
						>
							<span
								class="w-2 h-2 rounded-full flex-shrink-0"
								style="background-color: {topColors.badgeDot};"
							></span>
							{getTeamSubtitle(topTeam.team)}
						</span>
					</div>

					<div
						class="mt-1.5 sm:mt-2.5 {isDiary
							? 'diary-handwriting text-2xl sm:text-3xl font-bold text-[var(--diary-accent)] leading-none'
							: isMagazine
								? 'mag-display text-2xl sm:text-3xl font-extrabold text-[var(--mag-accent)] leading-none'
								: isReceipt
									? 'text-lg sm:text-xl font-extrabold text-[var(--rcpt-accent)] leading-none'
									: isIdol
										? 'idol-display text-2xl sm:text-3xl font-extrabold text-[var(--idol-accent)] leading-none'
										: 'text-xl sm:text-2xl font-black tracking-tight idol-text-gradient'}"
					>
						{t('wrapped.topTeams.watchedCount', { count: topTeam.count })}
					</div>
					<p
						class="text-[11px] sm:text-xs font-semibold mt-0.5 sm:mt-1 {isDiary
							? 'text-[var(--diary-ink-secondary)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)] uppercase tracking-wider text-[10px]'
								: isReceipt
									? 'text-[var(--rcpt-ink-muted)] text-[10px]'
									: isIdol
										? 'text-[var(--idol-ink-secondary)]'
										: 'text-gray-500 dark:text-zinc-400'}"
					>
						{t('wrapped.topTeams.ofShows', { pct: Math.round(topTeam.percentageOfShows) })}
					</p>
				</div>
			</div>

			<!-- #2 - #5: Compact single-row list on mobile, 2x2 card grid on sm+ -->
			<div class="lg:col-span-7 flex flex-col">
				{#if otherTopTeams.length > 0}
					<div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 sm:gap-3.5 h-full">
						{#each otherTopTeams as teamStat, idx}
							{@const colors = getTeamColors(teamStat.team)}
							<div
								class="relative p-2.5 sm:p-4 flex flex-row sm:flex-col items-center sm:items-stretch sm:justify-between gap-3 transition-all duration-200 {isDiary
									? 'diary-note-inset'
									: isMagazine
										? 'mag-cell'
										: isReceipt
											? 'rcpt-box'
											: isIdol
												? 'idol-tile'
												: 'rounded-2xl bg-red-50/40 dark:bg-red-950/10 border border-red-100/70 dark:border-red-900/20 hover:bg-red-50/70 dark:hover:bg-red-950/20'}"
							>
								<!-- Desktop Top Row: Rank Badge + Team Color Indicator -->
								<div class="hidden sm:flex items-center justify-between gap-2">
									<span
										class="inline-flex items-center justify-center px-2.5 py-0.5 font-black text-xs {isMagazine ||
										isReceipt
											? 'rounded-[2px] text-[10px]'
											: 'rounded-full'} {rankBadgeStyle(idx + 1)}"
									>
										{isMagazine || isReceipt ? `#0${idx + 2}` : `#${idx + 2}`}
									</span>
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-bold uppercase tracking-wider whitespace-nowrap {isMagazine ||
										isReceipt
											? 'rounded-[2px]'
											: 'rounded-full'}"
										style="background-color: {colors.badgeBg}16; color: {colors.badgeText}; border: 1px solid {colors.badgeBorder}35;"
									>
										<span
											class="w-1.5 h-1.5 rounded-full flex-shrink-0"
											style="background-color: {colors.badgeDot};"
										></span>
										{teamStat.team}
									</span>
								</div>

								<!-- Mobile Rank Circle -->
								<div
									class="sm:hidden w-7 h-7 flex items-center justify-center font-black text-xs flex-shrink-0 {isMagazine ||
									isReceipt
										? 'rounded-[2px] text-[10px]'
										: 'rounded-full'} {rankBadgeStyle(idx + 1)}"
								>
									{idx + 2}
								</div>

								<!-- Team Emblem + Name + Subtitle -->
								<div class="flex items-center gap-3 sm:gap-3.5 flex-1 min-w-0">
									{#if isDiary}
										<div
											class="p-0.5 pb-1.5 bg-[var(--diary-polaroid-bg)] border border-[var(--diary-polaroid-border)] rounded-[3px] shadow-sm flex-shrink-0 {idx %
												2 ===
											0
												? '-rotate-1'
												: 'rotate-1'}"
										>
											<div
												class="w-10 h-10 sm:w-12 sm:h-12 rounded-[2px] overflow-hidden flex items-center justify-center"
												style="background-color: {colors.badgeBg}18; color: {colors.badgeText};"
											>
												{@render teamEmblemIcon(teamStat.team, 'w-5 h-5 sm:w-6 sm:h-6')}
											</div>
										</div>
									{:else if isMagazine || isReceipt}
										<div
											class="w-10 h-10 sm:w-12 sm:h-12 overflow-hidden flex items-center justify-center flex-shrink-0 {isMagazine
												? 'border border-[var(--mag-rule-soft)]'
												: 'border border-[var(--rcpt-border-strong)]'}"
											style="background-color: {colors.badgeBg}18; color: {colors.badgeText};"
										>
											{@render teamEmblemIcon(teamStat.team, 'w-5 h-5 sm:w-6 sm:h-6')}
										</div>
									{:else if isIdol}
										<div class="idol-photocard p-0.5 flex-shrink-0">
											<div
												class="w-10 h-10 sm:w-12 sm:h-12 rounded-[3px] overflow-hidden flex items-center justify-center"
												style="background-color: {colors.badgeBg}18; color: {colors.badgeText};"
											>
												{@render teamEmblemIcon(teamStat.team, 'w-5 h-5 sm:w-6 sm:h-6')}
											</div>
										</div>
									{:else}
										<div
											class="w-10 h-10 sm:w-12 sm:h-12 rounded-full overflow-hidden flex items-center justify-center ring-2 ring-white dark:ring-zinc-800 shadow-sm flex-shrink-0"
											style="background-color: {colors.badgeBg}18; color: {colors.badgeText};"
										>
											{@render teamEmblemIcon(teamStat.team, 'w-5 h-5 sm:w-6 sm:h-6')}
										</div>
									{/if}

									<div class="min-w-0 flex-1">
										<p
											class="leading-tight truncate {isDiary
												? 'text-sm sm:text-base diary-serif font-bold text-[var(--diary-ink)]'
												: isMagazine
													? 'text-sm sm:text-base mag-editorial-serif font-bold text-[var(--mag-ink)]'
													: isReceipt
														? 'text-xs sm:text-sm font-extrabold text-[var(--rcpt-ink)]'
														: isIdol
															? 'text-sm sm:text-base idol-serif font-bold text-[var(--idol-ink)]'
															: 'text-sm sm:text-base font-bold sm:font-black text-gray-900 dark:text-white'}"
											title={getTeamDisplayName(teamStat.team)}
										>
											{getTeamDisplayName(teamStat.team)}
										</p>
										<p
											class="text-[11px] font-semibold sm:font-bold mt-0.5 {isDiary
												? 'text-[var(--diary-ink-muted)]'
												: isMagazine
													? 'text-[var(--mag-ink-muted)] uppercase text-[10px]'
													: isReceipt
														? 'text-[var(--rcpt-ink-muted)] text-[10px]'
														: isIdol
															? 'text-[var(--idol-ink-muted)]'
															: 'text-gray-400'}"
										>
											{getTeamSubtitle(teamStat.team)}
										</p>
									</div>
								</div>

								<!-- Mobile Right-Aligned Count -->
								<div class="sm:hidden text-right flex-shrink-0 pl-1">
									<div
										class="leading-none {isDiary
											? 'diary-handwriting text-lg font-bold text-[var(--diary-accent)]'
											: isMagazine
												? 'mag-display text-base font-extrabold text-[var(--mag-accent)]'
												: isReceipt
													? 'text-xs font-extrabold text-[var(--rcpt-accent)]'
													: isIdol
														? 'idol-display text-base font-extrabold text-[var(--idol-accent)]'
														: 'text-sm font-black idol-text-gradient'}"
									>
										{teamStat.count}x
									</div>
									<div
										class="text-[10px] font-semibold mt-0.5 {isDiary
											? 'text-[var(--diary-ink-muted)]'
											: isMagazine
												? 'text-[var(--mag-ink-muted)]'
												: isReceipt
													? 'text-[var(--rcpt-ink-muted)]'
													: isIdol
														? 'text-[var(--idol-ink-muted)]'
														: 'text-gray-400'}"
									>
										{Math.round(teamStat.percentageOfShows)}%
									</div>
								</div>

								<!-- Desktop Bottom Footer: Crisp Count & Show Share -->
								<div
									class="hidden sm:flex items-baseline justify-between pt-2.5 border-t {isDiary
										? 'border-dashed border-[var(--diary-border-strong)]'
										: isMagazine
											? 'border-[var(--mag-rule-soft)]'
											: isReceipt
												? 'border-dashed border-[var(--rcpt-border-strong)]'
												: isIdol
													? 'border-[var(--idol-gold-border)]'
													: 'border-red-100/70 dark:border-red-900/20'}"
								>
									<span
										class="leading-none {isDiary
											? 'diary-handwriting text-xl font-bold text-[var(--diary-accent)]'
											: isMagazine
												? 'mag-display text-lg font-extrabold text-[var(--mag-accent)]'
												: isReceipt
													? 'text-sm font-extrabold text-[var(--rcpt-accent)]'
													: isIdol
														? 'idol-display text-lg font-extrabold text-[var(--idol-accent)]'
														: 'text-lg font-black idol-text-gradient'}"
									>
										{t('wrapped.topTeams.watchedCount', { count: teamStat.count })}
									</span>
									<span
										class="text-[11px] font-bold {isDiary
											? 'text-[var(--diary-ink-muted)]'
											: isMagazine
												? 'text-[var(--mag-ink-muted)] text-[10px]'
												: isReceipt
													? 'text-[var(--rcpt-ink-muted)] text-[10px]'
													: isIdol
														? 'text-[var(--idol-ink-muted)]'
														: 'text-gray-400'}"
									>
										{t('wrapped.topTeams.ofShowsShort', {
											pct: Math.round(teamStat.percentageOfShows)
										})}
									</span>
								</div>
							</div>
						{/each}
					</div>
				{:else}
					<div
						class="h-full flex items-center justify-center p-6 text-center text-xs {isDiary
							? 'diary-note-inset text-[var(--diary-ink-secondary)]'
							: isMagazine
								? 'mag-cell text-[var(--mag-ink-secondary)]'
								: isReceipt
									? 'rcpt-box text-[var(--rcpt-ink-secondary)]'
									: isIdol
										? 'idol-tile text-[var(--idol-ink-secondary)]'
										: 'rounded-2xl bg-white/60 dark:bg-white/5 border border-white/60 dark:border-white/10 text-gray-500 dark:text-zinc-400'}"
					>
						{t('wrapped.topTeams.singleTeamNote')}
					</div>
				{/if}
			</div>
		</div>
		{#if wrapped.matchedTeamShowsCount > 0}
			<p
				class="mt-3.5 text-[11px] font-medium text-center sm:text-right {isDiary
					? 'diary-serif italic text-[var(--diary-ink-muted)]'
					: isMagazine
						? 'text-[var(--mag-ink-muted)] uppercase tracking-wider text-[10px]'
						: isReceipt
							? 'text-[var(--rcpt-ink-muted)] text-[10px]'
							: isIdol
								? 'idol-serif italic text-[var(--idol-ink-muted)]'
								: 'text-gray-400 dark:text-zinc-500'}"
			>
				{t('wrapped.topTeams.matchedBasis', {
					matched: wrapped.matchedTeamShowsCount,
					total: wrapped.totalShows
				})}
			</p>
		{/if}
	{:else}
		<div
			class="flex flex-col items-center justify-center text-center py-10 {isDiary
				? 'text-[var(--diary-ink-muted)]'
				: isMagazine
					? 'text-[var(--mag-ink-muted)]'
					: isReceipt
						? 'text-[var(--rcpt-ink-muted)]'
						: isIdol
							? 'text-[var(--idol-ink-muted)]'
							: 'text-gray-400'}"
		>
			<div
				class="w-14 h-14 rounded-2xl mb-3 flex items-center justify-center {isDiary
					? 'bg-[var(--diary-accent-soft)] border border-dashed border-[var(--diary-accent)]/30'
					: isMagazine
						? 'rounded-[2px] bg-[var(--mag-surface-alt)] border border-[var(--mag-rule-soft)]'
						: isReceipt
							? 'rounded-[2px] bg-[var(--rcpt-paper-alt)] border border-dashed border-[var(--rcpt-border-strong)]'
							: isIdol
								? 'bg-[var(--idol-accent-soft)] border border-[var(--idol-gold-border)]'
								: 'bg-red-50 dark:bg-red-900/20'}"
			>
				<Flag
					class="w-7 h-7 opacity-40 {isDiary
						? 'text-[var(--diary-accent)]'
						: isMagazine
							? 'text-[var(--mag-accent)]'
							: isReceipt
								? 'text-[var(--rcpt-ink)]'
								: isIdol
									? 'text-[var(--idol-accent)]'
									: 'text-red-500'}"
				/>
			</div>
			<p class="text-xs font-bold uppercase tracking-wide opacity-60">
				{wrapped.totalShows === 0
					? t('profile.recentActivity.noActivity')
					: t('wrapped.topTeams.noTeamData')}
			</p>
		</div>
	{/if}
</div>
