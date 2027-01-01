<script lang="ts">
	import { Flame, Calendar, Clock, Armchair, Camera, Trophy } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import type { PublicProfileStyle, WrappedStats } from '$lib/types';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		wrapped: WrappedStats;
		style?: PublicProfileStyle;
	}

	let { wrapped, style = 'default' }: Props = $props();

	const { t } = useTranslation();
	let isDiary = $derived(style === 'diary');
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');

	let monthShortNames = $derived([
		t('wrapped.months.jan'),
		t('wrapped.months.feb'),
		t('wrapped.months.mar'),
		t('wrapped.months.apr'),
		t('wrapped.months.may'),
		t('wrapped.months.jun'),
		t('wrapped.months.jul'),
		t('wrapped.months.aug'),
		t('wrapped.months.sep'),
		t('wrapped.months.oct'),
		t('wrapped.months.nov'),
		t('wrapped.months.dec')
	]);

	let monthFullNames = $derived([
		t('wrapped.monthsFull.jan'),
		t('wrapped.monthsFull.feb'),
		t('wrapped.monthsFull.mar'),
		t('wrapped.monthsFull.apr'),
		t('wrapped.monthsFull.may'),
		t('wrapped.monthsFull.jun'),
		t('wrapped.monthsFull.jul'),
		t('wrapped.monthsFull.aug'),
		t('wrapped.monthsFull.sep'),
		t('wrapped.monthsFull.oct'),
		t('wrapped.monthsFull.nov'),
		t('wrapped.monthsFull.dec')
	]);

	let maxMonthCount = $derived(Math.max(...(wrapped.monthlyCounts ?? [1]), 1));

	function getDayLabel(day: string | undefined | null): string {
		if (!day) return '-';
		const key = `wrapped.days.${day.toLowerCase()}`;
		const translated = t(key);
		return translated === key ? day : translated;
	}

	function formatShortDate(dateStr: string | undefined | null): string {
		if (!dateStr) return '-';
		const parts = dateStr.split('-');
		if (parts.length !== 3) return dateStr;
		const year = parts[0];
		const monthIdx = parseInt(parts[1], 10) - 1;
		const day = parseInt(parts[2], 10);
		const month = monthShortNames[monthIdx] || parts[1];
		return `${day} ${month} ${year}`;
	}
</script>

<div class="grid grid-cols-1 lg:grid-cols-2 {isReceipt ? 'gap-9 lg:gap-6' : 'gap-5 lg:gap-6'}">
	<!-- Theater Rhythm -->
	<div
		class="{isDiary
			? 'diary-paper-card p-5 sm:p-6 pt-6'
			: isMagazine
				? 'mag-card p-5 sm:p-6'
				: isReceipt
					? 'rcpt-slip p-5 sm:p-6'
					: isIdol
						? 'idol-card p-6'
						: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 transition-all duration-300 hover:shadow-red-500/15'} flex flex-col justify-between"
	>
		{#if isDiary}
			<DiaryFastener variant="clip" tone="brass" class="-top-3 right-6 rotate-6" />
		{/if}

		<div>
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
						<span class="mag-issue-index">06</span>
						{t('wrapped.rhythm.title')}
					</span>
					<Flame class="w-3.5 h-3.5 text-[var(--mag-accent)]" />
				{:else if isReceipt}
					<span>{t('wrapped.rhythm.title')}</span>
					<span class="text-[9px] text-[var(--rcpt-ink-muted)]">#06</span>
				{:else if isIdol}
					<span class="flex items-center gap-2">
						<Flame class="w-3.5 h-3.5 text-[var(--idol-accent)]" />
						{t('wrapped.rhythm.title')}
					</span>
					<span class="idol-jp-sub">✦ リズム</span>
				{:else}
					{#if isDiary}
						<Flame class="w-4 h-4 text-[var(--diary-accent)]" />
					{:else}
						<span
							class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
							><Flame class="w-4 h-4 text-white" /></span
						>
					{/if}
					{t('wrapped.rhythm.title')}
				{/if}
			</h3>

			<div class="grid grid-cols-2 gap-3 mb-6">
				<div
					class="p-3.5 {isDiary
						? 'diary-note-inset'
						: isMagazine
							? 'mag-cell'
							: isReceipt
								? 'rcpt-box'
								: isIdol
									? 'idol-tile'
									: 'rounded-2xl bg-red-50/60 dark:bg-red-950/20 border border-red-100/80 dark:border-red-900/25'}"
				>
					<div
						class="text-[10px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-accent)]'
							: isMagazine
								? 'text-[var(--mag-accent)]'
								: isReceipt
									? 'text-[var(--rcpt-accent)]'
									: isIdol
										? 'text-[var(--idol-accent)]'
										: 'text-red-500 dark:text-red-400'}"
					>
						{t('wrapped.rhythm.peakMonth')}
					</div>
					<div
						class="mt-1 truncate {isDiary
							? 'text-lg sm:text-xl diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'text-lg sm:text-xl mag-display font-bold text-[var(--mag-ink)]'
								: isReceipt
									? 'text-base sm:text-lg font-extrabold uppercase text-[var(--rcpt-ink)]'
									: isIdol
										? 'text-lg sm:text-xl idol-display font-bold text-[var(--idol-ink)]'
										: 'text-lg sm:text-xl font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.peakMonth ? monthFullNames[wrapped.peakMonth.monthIndex - 1] : '-'}
					</div>
					{#if wrapped.peakMonth}
						<div
							class="text-xs font-bold mt-0.5 {isDiary
								? 'text-[var(--diary-ink-muted)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)]'
										: isIdol
											? 'text-[var(--idol-ink-muted)]'
											: 'text-gray-500 dark:text-zinc-400'}"
						>
							{wrapped.peakMonth.count}x {t('wrapped.kpi.shows')}
						</div>
					{/if}
				</div>

				<div
					class="p-3.5 {isDiary
						? 'diary-note-inset'
						: isMagazine
							? 'mag-cell'
							: isReceipt
								? 'rcpt-box'
								: isIdol
									? 'idol-tile'
									: 'rounded-2xl bg-purple-50/60 dark:bg-purple-950/20 border border-purple-100/80 dark:border-purple-900/25'}"
				>
					<div
						class="text-[10px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-plum)]'
							: isMagazine
								? 'text-[var(--mag-ink)]'
								: isReceipt
									? 'text-[var(--rcpt-ink-secondary)]'
									: isIdol
										? 'text-[var(--idol-navy)]'
										: 'text-purple-600 dark:text-purple-400'}"
					>
						{t('wrapped.rhythm.favoriteDay')}
					</div>
					<div
						class="mt-1 truncate {isDiary
							? 'text-lg sm:text-xl diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'text-lg sm:text-xl mag-display font-bold text-[var(--mag-ink)]'
								: isReceipt
									? 'text-base sm:text-lg font-extrabold uppercase text-[var(--rcpt-ink)]'
									: isIdol
										? 'text-lg sm:text-xl idol-display font-bold text-[var(--idol-ink)]'
										: 'text-lg sm:text-xl font-black text-gray-900 dark:text-white'}"
					>
						{getDayLabel(wrapped.favoriteDay?.day)}
					</div>
					{#if wrapped.favoriteDay}
						<div
							class="text-xs font-bold mt-0.5 {isDiary
								? 'text-[var(--diary-ink-muted)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)]'
										: isIdol
											? 'text-[var(--idol-ink-muted)]'
											: 'text-gray-500 dark:text-zinc-400'}"
						>
							{wrapped.favoriteDay.count}x {t('wrapped.kpi.shows')}
						</div>
					{/if}
				</div>
			</div>
		</div>

		<!-- 12-Month Bar Sparkline -->
		<div>
			<div
				class="text-[10px] font-bold uppercase tracking-widest mb-3 {isDiary
					? 'text-[var(--diary-ink-muted)]'
					: isMagazine
						? 'text-[var(--mag-ink-muted)]'
						: isReceipt
							? 'text-[var(--rcpt-ink-muted)]'
							: isIdol
								? 'text-[var(--idol-ink-muted)]'
								: 'text-gray-400'}"
			>
				{t('wrapped.rhythm.monthlyActivity')}
			</div>
			<div
				class="grid grid-cols-12 gap-1.5 items-end h-28 pt-4 {isDiary
					? 'px-2 pb-1 rounded-xl bg-[var(--diary-paper-alt)] border border-[var(--diary-border)]'
					: isMagazine
						? 'px-2 pb-1 border-b border-[var(--mag-rule)] bg-[var(--mag-surface-alt)]/50'
						: isReceipt
							? 'px-2 pb-1 rcpt-box'
							: isIdol
								? 'px-2 pb-1 idol-tile'
								: ''}"
			>
				{#each wrapped.monthlyCounts as count, idx}
					{@const heightPct =
						count > 0 ? Math.max(14, Math.round((count / maxMonthCount) * 100)) : 5}
					{@const isPeak = wrapped.peakMonth && wrapped.peakMonth.monthIndex === idx + 1}
					<div class="flex flex-col items-center gap-1.5 h-full justify-end">
						<div class="w-full flex-1 flex items-end justify-center">
							<div
								class="w-full transition-all duration-300 {isMagazine || isReceipt
									? 'rounded-none'
									: 'rounded-t-md'} {isDiary
									? isPeak
										? 'bg-[var(--diary-accent)]'
										: count > 0
											? 'bg-[var(--diary-accent)]/35'
											: 'bg-[var(--diary-border)]/70'
									: isMagazine
										? isPeak
											? 'bg-[var(--mag-accent)]'
											: count > 0
												? 'bg-[var(--mag-ink)]/75'
												: 'bg-[var(--mag-rule-soft)]'
										: isReceipt
											? isPeak
												? 'bg-[var(--rcpt-accent)]'
												: count > 0
													? 'bg-[var(--rcpt-ink)]/75'
													: 'bg-[var(--rcpt-border)]'
											: isIdol
												? isPeak
													? 'bg-[var(--idol-accent)]'
													: count > 0
														? 'bg-[var(--idol-accent)]/35'
														: 'bg-[var(--idol-border)]/70'
												: isPeak
													? 'idol-gradient shadow-md shadow-red-500/30'
													: count > 0
														? 'bg-red-200 dark:bg-red-900/50'
														: 'bg-white/60 dark:bg-white/5'}"
								style="height: {heightPct}%"
								title={`${monthFullNames[idx]}: ${count}`}
							></div>
						</div>
						<span
							class="text-[9px] font-bold {isDiary
								? isPeak
									? 'text-[var(--diary-accent)]'
									: 'text-[var(--diary-ink-muted)]'
								: isMagazine
									? isPeak
										? 'text-[var(--mag-accent)]'
										: 'text-[var(--mag-ink-muted)]'
									: isReceipt
										? isPeak
											? 'text-[var(--rcpt-accent)]'
											: 'text-[var(--rcpt-ink-muted)]'
										: isIdol
											? isPeak
												? 'text-[var(--idol-accent)]'
												: 'text-[var(--idol-ink-muted)]'
											: isPeak
												? 'text-red-600 dark:text-red-400'
												: 'text-gray-400'}"
						>
							{monthShortNames[idx]}
						</span>
					</div>
				{/each}
			</div>
		</div>
	</div>

	<!-- Milestones, Hours, Lucky Seat & 2-Shot Breakdown -->
	<div
		class="{isDiary
			? 'diary-paper-card p-5 sm:p-6 pt-6'
			: isMagazine
				? 'mag-card p-5 sm:p-6'
				: isReceipt
					? 'rcpt-slip p-5 sm:p-6'
					: isIdol
						? 'idol-card p-6'
						: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 transition-all duration-300 hover:shadow-red-500/15'} flex flex-col justify-between gap-4"
	>
		{#if isDiary}
			<DiaryFastener variant="clip" tone="amber" class="-top-3 right-6 -rotate-6" />
		{/if}

		<div>
			<h3
				class="mb-4 flex items-center gap-2 {isDiary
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
						<span class="mag-issue-index">07</span>
						{t('wrapped.milestones.title')}
					</span>
					<Trophy class="w-3.5 h-3.5 text-[var(--mag-accent)]" />
				{:else if isReceipt}
					<span>{t('wrapped.milestones.title')}</span>
					<span class="text-[9px] text-[var(--rcpt-ink-muted)]">#07</span>
				{:else if isIdol}
					<span class="flex items-center gap-2">
						<Trophy class="w-3.5 h-3.5 text-[var(--idol-gold)]" />
						{t('wrapped.milestones.title')}
					</span>
					<span class="idol-jp-sub">✦ マイルストーン</span>
				{:else}
					{#if isDiary}
						<Trophy class="w-4 h-4 text-[var(--diary-amber)]" />
					{:else}
						<span
							class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-amber-400 to-amber-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(245,158,11,0.45)]"
							><Trophy class="w-4 h-4 text-white" /></span
						>
					{/if}
					{t('wrapped.milestones.title')}
				{/if}
			</h3>

			<!-- Compact Highlights Row -->
			<div class="grid grid-cols-3 gap-1.5 sm:gap-2.5 mb-4">
				<div
					class="px-2 py-2.5 sm:p-3 min-w-0 {isDiary
						? 'diary-note-inset'
						: isMagazine
							? 'mag-cell'
							: isReceipt
								? 'rcpt-box'
								: isIdol
									? 'idol-tile'
									: 'rounded-2xl bg-red-50/50 dark:bg-red-950/15 border border-red-100/70 dark:border-red-900/25'}"
				>
					<div
						class="flex items-center gap-1 min-w-0 text-[8px] sm:text-[9px] font-black uppercase tracking-tight sm:tracking-wider {isDiary
							? 'text-[var(--diary-accent)]'
							: isMagazine
								? 'text-[var(--mag-accent)]'
								: isReceipt
									? 'text-[var(--rcpt-ink-muted)]'
									: isIdol
										? 'text-[var(--idol-accent)]'
										: 'text-red-500'}"
					>
						<Clock class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0" />
						<span class="truncate">{t('wrapped.kpi.theaterTime')}</span>
					</div>
					<div
						class="text-sm sm:text-lg mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'mag-display font-extrabold text-[var(--mag-ink)]'
								: isReceipt
									? 'text-xs sm:text-base font-extrabold text-[var(--rcpt-ink)]'
									: isIdol
										? 'idol-display font-extrabold text-[var(--idol-ink)]'
										: 'font-black text-gray-900 dark:text-white'}"
					>
						{t('wrapped.kpi.hoursValue', { hours: wrapped.estimatedHours })}
					</div>
				</div>

				<div
					class="px-2 py-2.5 sm:p-3 min-w-0 {isDiary
						? 'diary-note-inset'
						: isMagazine
							? 'mag-cell'
							: isReceipt
								? 'rcpt-box'
								: isIdol
									? 'idol-tile'
									: 'rounded-2xl bg-amber-50/50 dark:bg-amber-950/15 border border-amber-100/70 dark:border-amber-900/25'}"
				>
					<div
						class="flex items-center gap-1 min-w-0 text-[8px] sm:text-[9px] font-black uppercase tracking-tight sm:tracking-wider {isDiary
							? 'text-[var(--diary-amber)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isReceipt
									? 'text-[var(--rcpt-ink-muted)]'
									: isIdol
										? 'text-[var(--idol-gold)]'
										: 'text-amber-600'}"
					>
						<Armchair class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0" />
						<span class="truncate">
							{wrapped.topSeat ? t('wrapped.kpi.topSeat') : t('wrapped.kpi.topRow')}
						</span>
					</div>
					<div
						class="text-sm sm:text-lg mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'mag-display font-extrabold text-[var(--mag-ink)]'
								: isReceipt
									? 'text-xs sm:text-base font-extrabold text-[var(--rcpt-accent)]'
									: isIdol
										? 'idol-display font-extrabold text-[var(--idol-ink)]'
										: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.topSeat || wrapped.topRow || '-'}
					</div>
				</div>

				<div
					class="px-2 py-2.5 sm:p-3 min-w-0 {isDiary
						? 'diary-note-inset'
						: isMagazine
							? 'mag-cell'
							: isReceipt
								? 'rcpt-box'
								: isIdol
									? 'idol-tile'
									: 'rounded-2xl bg-purple-50/50 dark:bg-purple-950/15 border border-purple-100/70 dark:border-purple-900/25'}"
				>
					<div
						class="flex items-center gap-1 min-w-0 text-[8px] sm:text-[9px] font-black uppercase tracking-tight sm:tracking-wider {isDiary
							? 'text-[var(--diary-plum)]'
							: isMagazine
								? 'text-[var(--mag-ink-muted)]'
								: isReceipt
									? 'text-[var(--rcpt-ink-muted)]'
									: isIdol
										? 'text-[var(--idol-navy)]'
										: 'text-purple-600'}"
					>
						<Trophy class="w-2.5 h-2.5 sm:w-3 sm:h-3 flex-shrink-0" />
						<span class="truncate">{t('wrapped.achievements')}</span>
					</div>
					<div
						class="text-sm sm:text-lg mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: isMagazine
								? 'mag-display font-extrabold text-[var(--mag-ink)]'
								: isReceipt
									? 'text-xs sm:text-base font-extrabold text-[var(--rcpt-ink)]'
									: isIdol
										? 'idol-display font-extrabold text-[var(--idol-ink)]'
										: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.unlockedAchievements}/{wrapped.totalAchievements}
					</div>
				</div>
			</div>

			<!-- Opening Act & Curtain Call (Ticket Stubs in Diary & Receipt Modes) -->
			{#if wrapped.firstShow || wrapped.lastShow}
				<div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
					{#if wrapped.firstShow}
						<div
							class="p-3.5 {isDiary
								? 'diary-ticket-stub'
								: isMagazine
									? 'mag-cell border-l-2 border-l-[var(--mag-ink)]'
									: isReceipt
										? 'rcpt-ticket'
										: isIdol
											? 'idol-tile border-l-2 border-l-[var(--idol-gold)]'
											: 'rounded-2xl bg-white/60 dark:bg-white/5 border border-white/60 dark:border-white/10'}"
						>
							<div
								class="text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 mb-1 {isDiary
									? 'text-[var(--diary-sage)]'
									: isMagazine
										? 'text-[var(--mag-ink-muted)]'
										: isReceipt
											? 'text-[var(--rcpt-ink-secondary)]'
											: isIdol
												? 'text-[var(--idol-gold)]'
												: 'text-emerald-600 dark:text-emerald-400'}"
							>
								<Calendar class="w-3 h-3" />
								{t('wrapped.milestones.firstShow')}
							</div>
							<p
								class="truncate {isDiary
									? 'text-sm diary-serif font-bold text-[var(--diary-ink)]'
									: isMagazine
										? 'text-sm mag-editorial-serif font-bold text-[var(--mag-ink)]'
										: isReceipt
											? 'text-xs font-extrabold uppercase text-[var(--rcpt-ink)]'
											: isIdol
												? 'text-sm idol-serif font-bold text-[var(--idol-ink)]'
												: 'text-sm font-black text-gray-900 dark:text-white'}"
								title={wrapped.firstShow.title}
							>
								{wrapped.firstShow.title}
							</p>
							{#if isDiary}
								<div aria-hidden="true" class="diary-ticket-perforation">
									<span class="diary-ticket-notch-left"></span>
									<span class="diary-ticket-dash"></span>
									<span class="diary-ticket-notch-right"></span>
								</div>
							{:else if isReceipt}
								<div aria-hidden="true" class="rcpt-ticket-perforation">
									<span class="rcpt-notch-left"></span>
									<span class="rcpt-ticket-dash"></span>
									<span class="rcpt-notch-right"></span>
								</div>
							{/if}
							<p
								class="text-[11px] font-semibold {isDiary
									? 'text-[var(--diary-ink-muted)]'
									: isMagazine
										? 'mt-1.5 text-[var(--mag-ink-muted)] text-[10px] uppercase tracking-wider'
										: isReceipt
											? 'text-[var(--rcpt-ink-muted)] text-[10px]'
											: isIdol
												? 'mt-1.5 text-[var(--idol-ink-muted)]'
												: 'mt-1.5 text-gray-500 dark:text-zinc-400'}"
							>
								{formatShortDate(wrapped.firstShow.date)}
								{#if wrapped.firstShow.seat}
									• {wrapped.firstShow.seat}
								{/if}
							</p>
						</div>
					{/if}

					{#if wrapped.lastShow}
						<div
							class="p-3.5 {isDiary
								? 'diary-ticket-stub'
								: isMagazine
									? 'mag-cell border-l-2 border-l-[var(--mag-accent)]'
									: isReceipt
										? 'rcpt-ticket'
										: isIdol
											? 'idol-tile border-l-2 border-l-[var(--idol-accent)]'
											: 'rounded-2xl bg-white/60 dark:bg-white/5 border border-white/60 dark:border-white/10'}"
						>
							<div
								class="text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 mb-1 {isDiary
									? 'text-[var(--diary-accent)]'
									: isMagazine
										? 'text-[var(--mag-accent)]'
										: isReceipt
											? 'text-[var(--rcpt-accent)]'
											: isIdol
												? 'text-[var(--idol-accent)]'
												: 'text-red-500 dark:text-red-400'}"
							>
								<Clock class="w-3 h-3" />
								{t('wrapped.milestones.lastShow')}
							</div>
							<p
								class="truncate {isDiary
									? 'text-sm diary-serif font-bold text-[var(--diary-ink)]'
									: isMagazine
										? 'text-sm mag-editorial-serif font-bold text-[var(--mag-ink)]'
										: isReceipt
											? 'text-xs font-extrabold uppercase text-[var(--rcpt-ink)]'
											: isIdol
												? 'text-sm idol-serif font-bold text-[var(--idol-ink)]'
												: 'text-sm font-black text-gray-900 dark:text-white'}"
								title={wrapped.lastShow.title}
							>
								{wrapped.lastShow.title}
							</p>
							{#if isDiary}
								<div aria-hidden="true" class="diary-ticket-perforation">
									<span class="diary-ticket-notch-left"></span>
									<span class="diary-ticket-dash"></span>
									<span class="diary-ticket-notch-right"></span>
								</div>
							{:else if isReceipt}
								<div aria-hidden="true" class="rcpt-ticket-perforation">
									<span class="rcpt-notch-left"></span>
									<span class="rcpt-ticket-dash"></span>
									<span class="rcpt-notch-right"></span>
								</div>
							{/if}
							<p
								class="text-[11px] font-semibold {isDiary
									? 'text-[var(--diary-ink-muted)]'
									: isMagazine
										? 'mt-1.5 text-[var(--mag-ink-muted)] text-[10px] uppercase tracking-wider'
										: isReceipt
											? 'text-[var(--rcpt-ink-muted)] text-[10px]'
											: isIdol
												? 'mt-1.5 text-[var(--idol-ink-muted)]'
												: 'mt-1.5 text-gray-500 dark:text-zinc-400'}"
							>
								{formatShortDate(wrapped.lastShow.date)}
								{#if wrapped.lastShow.seat}
									• {wrapped.lastShow.seat}
								{/if}
							</p>
						</div>
					{/if}
				</div>
			{:else}
				<div
					class="flex flex-col items-center justify-center text-center py-6 {isDiary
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
						class="w-12 h-12 rounded-2xl mb-2.5 flex items-center justify-center {isDiary
							? 'bg-[var(--diary-accent-soft)] border border-dashed border-[var(--diary-accent)]/30'
							: isMagazine
								? 'rounded-[2px] bg-[var(--mag-surface-alt)] border border-[var(--mag-rule-soft)]'
								: isReceipt
									? 'rounded-[2px] bg-[var(--rcpt-paper-alt)] border border-dashed border-[var(--rcpt-border-strong)]'
									: isIdol
										? 'bg-[var(--idol-accent-soft)] border border-[var(--idol-gold-border)]'
										: 'bg-red-50 dark:bg-red-900/20'}"
					>
						<Calendar
							class="w-6 h-6 opacity-40 {isDiary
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
						{t('profile.recentActivity.noActivity')}
					</p>
				</div>
			{/if}
		</div>

		<!-- 2-Shot Breakdown Strip -->
		<div
			class="pt-3 border-t {isDiary
				? 'border-dashed border-[var(--diary-border-strong)]'
				: isMagazine
					? 'border-[var(--mag-rule)]'
					: isReceipt
						? 'border-dashed border-[var(--rcpt-border-strong)]'
						: isIdol
							? 'border-[var(--idol-gold-border)]'
							: 'border-gray-100 dark:border-zinc-800'}"
		>
			<div
				class="text-[10px] font-bold uppercase tracking-widest mb-2 flex items-center gap-1.5 {isDiary
					? 'text-[var(--diary-ink-muted)]'
					: isMagazine
						? 'text-[var(--mag-ink-muted)]'
						: isReceipt
							? 'text-[var(--rcpt-ink-muted)]'
							: isIdol
								? 'text-[var(--idol-ink-muted)]'
								: 'text-gray-400'}"
			>
				<Camera
					class="w-3 h-3 {isDiary
						? 'text-[var(--diary-rose)]'
						: isMagazine
							? 'text-[var(--mag-accent)]'
							: isReceipt
								? 'text-[var(--rcpt-accent)]'
								: isIdol
									? 'text-[var(--idol-accent)]'
									: 'text-pink-500'}"
				/>
				2-Shot Breakdown
			</div>
			<div class="grid grid-cols-4 gap-2">
				{#each [{ label: 'Roulette', value: wrapped.twoShotBreakdown.roulette }, { label: 'Birthday', value: wrapped.twoShotBreakdown.birthday }, { label: 'Graduate', value: wrapped.twoShotBreakdown.graduate }, { label: 'Chekicha', value: wrapped.twoShotBreakdown.chekicha }] as item}
					<div
						class="text-center p-2 {isDiary
							? 'diary-note-inset'
							: isMagazine
								? 'mag-cell'
								: isReceipt
									? 'rcpt-box'
									: isIdol
										? 'idol-tile'
										: 'rounded-xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/60 dark:border-pink-900/20'}"
					>
						<div
							class="text-sm {isDiary
								? 'diary-serif font-bold text-[var(--diary-ink)]'
								: isMagazine
									? 'mag-display font-extrabold text-[var(--mag-ink)]'
									: isReceipt
										? 'font-extrabold text-[var(--rcpt-ink)]'
										: isIdol
											? 'idol-display font-extrabold text-[var(--idol-ink)]'
											: 'font-black text-gray-900 dark:text-white'}"
						>
							{item.value}
						</div>
						<div
							class="text-[9px] font-bold uppercase tracking-wider {isDiary
								? 'text-[var(--diary-ink-muted)]'
								: isMagazine
									? 'text-[var(--mag-ink-muted)]'
									: isReceipt
										? 'text-[var(--rcpt-ink-muted)]'
										: isIdol
											? 'text-[var(--idol-ink-muted)]'
											: 'text-gray-400'}"
						>
							{item.label}
						</div>
					</div>
				{/each}
			</div>
		</div>
	</div>
</div>
