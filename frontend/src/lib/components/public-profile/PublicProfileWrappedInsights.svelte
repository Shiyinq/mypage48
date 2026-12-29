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

<div class="grid grid-cols-1 lg:grid-cols-2 gap-5 lg:gap-6">
	<!-- Theater Rhythm -->
	<div
		class="{isDiary
			? 'diary-paper-card p-5 sm:p-6 pt-6'
			: 'bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15'} flex flex-col justify-between"
	>
		{#if isDiary}
			<DiaryFastener variant="clip" tone="brass" class="-top-3 right-6 rotate-6" />
		{/if}

		<div>
			<h3
				class="text-[10px] sm:text-xs uppercase mb-5 flex items-center gap-2 {isDiary
					? 'diary-section-eyebrow font-bold'
					: 'font-black tracking-[0.2em] text-gray-400'}"
			>
				<Flame class="w-4 h-4 {isDiary ? 'text-[var(--diary-accent)]' : 'text-red-500'}" />
				{t('wrapped.rhythm.title')}
			</h3>

			<div class="grid grid-cols-2 gap-3 mb-6">
				<div
					class="p-3.5 {isDiary
						? 'diary-note-inset'
						: 'rounded-2xl bg-red-50/60 dark:bg-red-950/20 border border-red-100/80 dark:border-red-900/25'}"
				>
					<div
						class="text-[10px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-accent)]'
							: 'text-red-500 dark:text-red-400'}"
					>
						{t('wrapped.rhythm.peakMonth')}
					</div>
					<div
						class="text-lg sm:text-xl mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.peakMonth ? monthFullNames[wrapped.peakMonth.monthIndex - 1] : '-'}
					</div>
					{#if wrapped.peakMonth}
						<div
							class="text-xs font-bold mt-0.5 {isDiary
								? 'text-[var(--diary-ink-muted)]'
								: 'text-gray-500 dark:text-zinc-400'}"
						>
							{wrapped.peakMonth.count}x {t('wrapped.kpi.shows')}
						</div>
					{/if}
				</div>

				<div
					class="p-3.5 {isDiary
						? 'diary-note-inset'
						: 'rounded-2xl bg-purple-50/60 dark:bg-purple-950/20 border border-purple-100/80 dark:border-purple-900/25'}"
				>
					<div
						class="text-[10px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-plum)]'
							: 'text-purple-600 dark:text-purple-400'}"
					>
						{t('wrapped.rhythm.favoriteDay')}
					</div>
					<div
						class="text-lg sm:text-xl mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{getDayLabel(wrapped.favoriteDay?.day)}
					</div>
					{#if wrapped.favoriteDay}
						<div
							class="text-xs font-bold mt-0.5 {isDiary
								? 'text-[var(--diary-ink-muted)]'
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
					: 'text-gray-400'}"
			>
				{t('wrapped.rhythm.monthlyActivity')}
			</div>
			<div
				class="grid grid-cols-12 gap-1.5 items-end h-28 pt-4 {isDiary
					? 'px-2 pb-1 rounded-xl bg-[var(--diary-paper-alt)] border border-[var(--diary-border)]'
					: ''}"
			>
				{#each wrapped.monthlyCounts as count, idx}
					{@const heightPct =
						count > 0 ? Math.max(14, Math.round((count / maxMonthCount) * 100)) : 5}
					{@const isPeak = wrapped.peakMonth && wrapped.peakMonth.monthIndex === idx + 1}
					<div class="flex flex-col items-center gap-1.5 h-full justify-end">
						<div class="w-full flex-1 flex items-end justify-center">
							<div
								class="w-full rounded-t-md transition-all duration-300 {isDiary
									? isPeak
										? 'bg-[var(--diary-accent)]'
										: count > 0
											? 'bg-[var(--diary-accent)]/35'
											: 'bg-[var(--diary-border)]/70'
									: isPeak
										? 'idol-gradient shadow-md shadow-red-500/30'
										: count > 0
											? 'bg-red-200 dark:bg-red-900/50'
											: 'bg-gray-100 dark:bg-zinc-800'}"
								style="height: {heightPct}%"
								title={`${monthFullNames[idx]}: ${count}`}
							></div>
						</div>
						<span
							class="text-[9px] font-bold {isDiary
								? isPeak
									? 'text-[var(--diary-accent)]'
									: 'text-[var(--diary-ink-muted)]'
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
			: 'bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15'} flex flex-col justify-between gap-4"
	>
		{#if isDiary}
			<DiaryFastener variant="clip" tone="amber" class="-top-3 right-6 -rotate-6" />
		{/if}

		<div>
			<h3
				class="text-[10px] sm:text-xs uppercase mb-4 flex items-center gap-2 {isDiary
					? 'diary-section-eyebrow font-bold'
					: 'font-black tracking-[0.2em] text-gray-400'}"
			>
				<Trophy class="w-4 h-4 {isDiary ? 'text-[var(--diary-amber)]' : 'text-amber-500'}" />
				{t('wrapped.milestones.title')}
			</h3>

			<!-- Compact Highlights Row -->
			<div class="grid grid-cols-3 gap-2.5 mb-4">
				<div
					class="p-3 {isDiary
						? 'diary-note-inset'
						: 'rounded-2xl bg-red-50/50 dark:bg-red-950/15 border border-red-100/70 dark:border-red-900/25'}"
				>
					<div
						class="text-[9px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-accent)]'
							: 'text-red-500'}"
					>
						<Clock class="w-3 h-3 inline mr-0.5" />
						{t('wrapped.kpi.theaterTime')}
					</div>
					<div
						class="text-base sm:text-lg mt-1 {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{t('wrapped.kpi.hoursValue', { hours: wrapped.estimatedHours })}
					</div>
				</div>

				<div
					class="p-3 {isDiary
						? 'diary-note-inset'
						: 'rounded-2xl bg-amber-50/50 dark:bg-amber-950/15 border border-amber-100/70 dark:border-amber-900/25'}"
				>
					<div
						class="text-[9px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-amber)]'
							: 'text-amber-600'}"
					>
						<Armchair class="w-3 h-3 inline mr-0.5" />
						{wrapped.topSeat ? t('wrapped.kpi.topSeat') : t('wrapped.kpi.topRow')}
					</div>
					<div
						class="text-base sm:text-lg mt-1 truncate {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.topSeat || wrapped.topRow || '-'}
					</div>
				</div>

				<div
					class="p-3 {isDiary
						? 'diary-note-inset'
						: 'rounded-2xl bg-purple-50/50 dark:bg-purple-950/15 border border-purple-100/70 dark:border-purple-900/25'}"
				>
					<div
						class="text-[9px] font-black uppercase tracking-wider {isDiary
							? 'text-[var(--diary-plum)]'
							: 'text-purple-600'}"
					>
						<Trophy class="w-3 h-3 inline mr-0.5" />
						{t('wrapped.achievements')}
					</div>
					<div
						class="text-base sm:text-lg mt-1 {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.unlockedAchievements}/{wrapped.totalAchievements}
					</div>
				</div>
			</div>

			<!-- Opening Act & Curtain Call (Vintage Ticket Stubs in Diary Mode) -->
			{#if wrapped.firstShow || wrapped.lastShow}
				<div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
					{#if wrapped.firstShow}
						<div
							class="p-3.5 {isDiary
								? 'diary-ticket-stub'
								: 'rounded-2xl bg-gray-50/90 dark:bg-zinc-800/50 border border-gray-100 dark:border-zinc-800'}"
						>
							<div
								class="text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 mb-1 {isDiary
									? 'text-[var(--diary-sage)]'
									: 'text-emerald-600 dark:text-emerald-400'}"
							>
								<Calendar class="w-3 h-3" />
								{t('wrapped.milestones.firstShow')}
							</div>
							<p
								class="text-sm truncate {isDiary
									? 'diary-serif font-bold text-[var(--diary-ink)]'
									: 'font-black text-gray-900 dark:text-white'}"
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
							{/if}
							<p
								class="text-[11px] font-semibold {isDiary
									? 'text-[var(--diary-ink-muted)]'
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
								: 'rounded-2xl bg-gray-50/90 dark:bg-zinc-800/50 border border-gray-100 dark:border-zinc-800'}"
						>
							<div
								class="text-[10px] font-black uppercase tracking-wider flex items-center gap-1.5 mb-1 {isDiary
									? 'text-[var(--diary-accent)]'
									: 'text-red-500 dark:text-red-400'}"
							>
								<Clock class="w-3 h-3" />
								{t('wrapped.milestones.lastShow')}
							</div>
							<p
								class="text-sm truncate {isDiary
									? 'diary-serif font-bold text-[var(--diary-ink)]'
									: 'font-black text-gray-900 dark:text-white'}"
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
							{/if}
							<p
								class="text-[11px] font-semibold {isDiary
									? 'text-[var(--diary-ink-muted)]'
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
						: 'text-gray-400'}"
				>
					<div
						class="w-12 h-12 rounded-2xl mb-2.5 flex items-center justify-center {isDiary
							? 'bg-[var(--diary-accent-soft)] border border-dashed border-[var(--diary-accent)]/30'
							: 'bg-red-50 dark:bg-red-900/20'}"
					>
						<Calendar
							class="w-6 h-6 opacity-40 {isDiary ? 'text-[var(--diary-accent)]' : 'text-red-500'}"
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
				: 'border-gray-100 dark:border-zinc-800'}"
		>
			<div
				class="text-[10px] font-bold uppercase tracking-widest mb-2 flex items-center gap-1.5 {isDiary
					? 'text-[var(--diary-ink-muted)]'
					: 'text-gray-400'}"
			>
				<Camera class="w-3 h-3 {isDiary ? 'text-[var(--diary-rose)]' : 'text-pink-500'}" />
				2-Shot Breakdown
			</div>
			<div class="grid grid-cols-4 gap-2">
				<div
					class="text-center p-2 {isDiary
						? 'diary-note-inset'
						: 'rounded-xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/60 dark:border-pink-900/20'}"
				>
					<div
						class="text-sm {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.twoShotBreakdown.roulette}
					</div>
					<div
						class="text-[9px] font-bold uppercase tracking-wider {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: 'text-gray-400'}"
					>
						Roulette
					</div>
				</div>
				<div
					class="text-center p-2 {isDiary
						? 'diary-note-inset'
						: 'rounded-xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/60 dark:border-pink-900/20'}"
				>
					<div
						class="text-sm {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.twoShotBreakdown.birthday}
					</div>
					<div
						class="text-[9px] font-bold uppercase tracking-wider {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: 'text-gray-400'}"
					>
						Birthday
					</div>
				</div>
				<div
					class="text-center p-2 {isDiary
						? 'diary-note-inset'
						: 'rounded-xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/60 dark:border-pink-900/20'}"
				>
					<div
						class="text-sm {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.twoShotBreakdown.graduate}
					</div>
					<div
						class="text-[9px] font-bold uppercase tracking-wider {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: 'text-gray-400'}"
					>
						Graduate
					</div>
				</div>
				<div
					class="text-center p-2 {isDiary
						? 'diary-note-inset'
						: 'rounded-xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/60 dark:border-pink-900/20'}"
				>
					<div
						class="text-sm {isDiary
							? 'diary-serif font-bold text-[var(--diary-ink)]'
							: 'font-black text-gray-900 dark:text-white'}"
					>
						{wrapped.twoShotBreakdown.chekicha}
					</div>
					<div
						class="text-[9px] font-bold uppercase tracking-wider {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: 'text-gray-400'}"
					>
						Chekicha
					</div>
				</div>
			</div>
		</div>
	</div>
</div>
