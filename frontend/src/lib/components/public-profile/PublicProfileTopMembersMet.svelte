<script lang="ts">
	import { UserCheck, Users, Crown, Heart, Ticket, Camera } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import { OptimizedImage } from '$lib/components/common';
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

	let topMember = $derived(wrapped.topMembersMet?.[0] ?? null);
	let otherTopMembers = $derived(wrapped.topMembersMet?.slice(1, 5) ?? []);
	let oshiCount = $derived(wrapped.oshiSpotlight?.length ?? 0);
	let oshiGridClass = $derived.by(() => {
		if (oshiCount === 1) return 'grid-cols-1';
		if (oshiCount === 2) return 'grid-cols-1 sm:grid-cols-2';
		if (oshiCount === 3) return 'grid-cols-1 sm:grid-cols-3';
		if (oshiCount === 4) return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-4';
		return 'grid-cols-1 sm:grid-cols-2 lg:grid-cols-5';
	});
	let usePortraitCards = $derived(oshiCount >= 3);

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

<div class="flex flex-col {isReceipt ? 'gap-9' : 'gap-6'}">
	<!-- Oshi Spotlight (above Most Met in Theater) -->
	{#if wrapped.oshiSpotlight && wrapped.oshiSpotlight.length > 0}
		<div
			class="{isDiary
				? 'diary-paper-card p-5 sm:p-6 pt-6'
				: isMagazine
					? 'mag-card mag-card-accent p-5 sm:p-6'
					: isReceipt
						? 'rcpt-slip p-5 sm:p-6'
						: isIdol
							? 'idol-card p-6'
							: 'ios-liquid-glass rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 transition-all duration-300 hover:shadow-pink-500/15'} {oshiCount ===
			1
				? 'w-full max-w-xl mx-auto'
				: ''}"
		>
			{#if isDiary}
				{#if oshiCount === 1}
					<DiaryFastener variant="clip" tone="rose" class="-top-3 right-6 rotate-6" />
				{:else}
					<DiaryFastener variant="pin" tone="rose" class="-top-2.5 left-1/2 -translate-x-1/2" />
				{/if}
			{/if}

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
						<span class="mag-issue-index">OSHI</span>
						{t('wrapped.oshiSpotlight.title')}
					</span>
					<Heart class="w-3.5 h-3.5 text-[var(--mag-accent)] fill-[var(--mag-accent)]" />
				{:else if isReceipt}
					<span>{t('wrapped.oshiSpotlight.title')}</span>
					<span class="text-[9px] text-[var(--rcpt-accent)]">★ VIP</span>
				{:else if isIdol}
					<span class="flex items-center gap-2">
						<Heart class="w-3.5 h-3.5 text-[var(--idol-accent)] fill-[var(--idol-accent)]" />
						{t('wrapped.oshiSpotlight.title')}
					</span>
					<span class="idol-jp-sub">✦ 推しスポットライト</span>
				{:else}
					{#if isDiary}
						<Heart class="w-4 h-4 text-[var(--diary-rose)] fill-[var(--diary-rose)]" />
					{:else}
						<span
							class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)]"
							><Heart class="w-4 h-4 text-white" /></span
						>
					{/if}
					{t('wrapped.oshiSpotlight.title')}
				{/if}
			</h3>

			<div class="grid {oshiGridClass} gap-3">
				{#each wrapped.oshiSpotlight as oshi, oshiIdx}
					<div
						class="flex items-center gap-3 p-3 sm:p-3.5 {isDiary
							? 'diary-note-inset'
							: isMagazine
								? 'mag-cell'
								: isReceipt
									? 'rcpt-box'
									: isIdol
										? 'idol-tile'
										: 'rounded-2xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/80 dark:border-pink-900/25'} {usePortraitCards
							? 'sm:flex-col sm:text-center sm:gap-2.5 sm:p-4'
							: 'sm:justify-between'}"
					>
						<div
							class="flex items-center gap-3 min-w-0 {usePortraitCards
								? 'sm:flex-col sm:gap-2.5 sm:w-full'
								: 'flex-1'}"
						>
							{#if isDiary}
								<div
									class="p-1 pb-2 bg-[var(--diary-polaroid-bg)] border border-[var(--diary-polaroid-border)] rounded-[3px] shadow-sm flex-shrink-0 {oshiIdx %
										2 ===
									0
										? '-rotate-2'
										: 'rotate-2'}"
								>
									<div
										class="w-11 h-11 {usePortraitCards
											? 'sm:w-16 sm:h-16'
											: 'sm:w-12 sm:h-12'} rounded-[2px] overflow-hidden bg-[var(--diary-paper-soft)]"
									>
										{#if oshi.profilePicture}
											<OptimizedImage
												src={getExternalMediaUrl(oshi.profilePicture)}
												srcMedium={getExternalMediaUrl(oshi.profilePicture_medium)}
												srcSmall={getExternalMediaUrl(oshi.profilePicture_small)}
												alt={oshi.name}
												blurHash={oshi.blurHash}
												sizes="64px"
												class="w-full h-full object-cover object-top"
											/>
										{:else}
											<div
												class="w-full h-full flex items-center justify-center font-black text-[var(--diary-rose)]"
											>
												{oshi.name.charAt(0)}
											</div>
										{/if}
									</div>
								</div>
							{:else if isMagazine || isReceipt}
								<div
									class="p-0.5 flex-shrink-0 {isMagazine
										? 'border border-[var(--mag-rule)] bg-[var(--mag-surface)]'
										: 'border border-dashed border-[var(--rcpt-border-strong)] bg-[var(--rcpt-paper)]'}"
								>
									<div
										class="w-11 h-11 {usePortraitCards
											? 'sm:w-16 sm:h-16'
											: 'sm:w-12 sm:h-12'} overflow-hidden bg-gray-100 dark:bg-zinc-800"
									>
										{#if oshi.profilePicture}
											<OptimizedImage
												src={getExternalMediaUrl(oshi.profilePicture)}
												srcMedium={getExternalMediaUrl(oshi.profilePicture_medium)}
												srcSmall={getExternalMediaUrl(oshi.profilePicture_small)}
												alt={oshi.name}
												blurHash={oshi.blurHash}
												sizes="64px"
												class="w-full h-full object-cover object-top"
											/>
										{:else}
											<div class="w-full h-full flex items-center justify-center font-bold">
												{oshi.name.charAt(0)}
											</div>
										{/if}
									</div>
								</div>
							{:else if isIdol}
								<div class="idol-photocard p-1 flex-shrink-0">
									<div
										class="w-11 h-11 {usePortraitCards
											? 'sm:w-16 sm:h-16'
											: 'sm:w-12 sm:h-12'} rounded-[3px] overflow-hidden bg-[var(--idol-surface-soft)]"
									>
										{#if oshi.profilePicture}
											<OptimizedImage
												src={getExternalMediaUrl(oshi.profilePicture)}
												srcMedium={getExternalMediaUrl(oshi.profilePicture_medium)}
												srcSmall={getExternalMediaUrl(oshi.profilePicture_small)}
												alt={oshi.name}
												blurHash={oshi.blurHash}
												sizes="64px"
												class="w-full h-full object-cover object-top"
											/>
										{:else}
											<div
												class="w-full h-full flex items-center justify-center font-bold text-[var(--idol-accent)]"
											>
												{oshi.name.charAt(0)}
											</div>
										{/if}
									</div>
								</div>
							{:else}
								<div
									class="w-11 h-11 {usePortraitCards
										? 'sm:w-16 sm:h-16'
										: 'sm:w-12 sm:h-12'} rounded-full p-0.5 bg-gradient-to-tr from-pink-400 via-rose-500 to-red-500 flex-shrink-0"
								>
									<div
										class="w-full h-full rounded-full overflow-hidden border-2 border-white dark:border-zinc-900 bg-gray-100 dark:bg-zinc-800"
									>
										{#if oshi.profilePicture}
											<OptimizedImage
												src={getExternalMediaUrl(oshi.profilePicture)}
												srcMedium={getExternalMediaUrl(oshi.profilePicture_medium)}
												srcSmall={getExternalMediaUrl(oshi.profilePicture_small)}
												alt={oshi.name}
												blurHash={oshi.blurHash}
												sizes="64px"
												class="w-full h-full object-cover object-top"
											/>
										{:else}
											<div
												class="w-full h-full flex items-center justify-center font-black text-pink-400"
											>
												{oshi.name.charAt(0)}
											</div>
										{/if}
									</div>
								</div>
							{/if}
							<div class="min-w-0 {usePortraitCards ? 'w-full' : 'flex-1'}">
								<p
									class="text-sm truncate {isDiary
										? 'diary-serif font-bold text-[var(--diary-ink)]'
										: isMagazine
											? 'mag-display font-bold text-[var(--mag-ink)]'
											: isReceipt
												? 'font-extrabold uppercase text-[var(--rcpt-ink)] text-xs'
												: isIdol
													? 'idol-serif font-bold text-[var(--idol-ink)]'
													: 'font-black text-gray-900 dark:text-white'}"
								>
									{oshi.name}
								</p>
								<div
									class="flex flex-wrap items-center gap-1.5 mt-1.5 {usePortraitCards
										? 'sm:justify-center'
										: 'sm:hidden'}"
								>
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-bold whitespace-nowrap {isDiary
											? 'rounded-md bg-[var(--diary-accent-soft)] text-[var(--diary-accent)] border border-dashed border-[var(--diary-accent)]/35'
											: isMagazine
												? 'rounded-[2px] bg-[var(--mag-accent)] text-white text-[10px]'
												: isReceipt
													? 'rounded-[2px] border border-[var(--rcpt-accent)] text-[var(--rcpt-accent)] text-[10px]'
													: isIdol
														? 'rounded-full bg-[var(--idol-accent-soft)] text-[var(--idol-accent)] border border-[var(--idol-accent)]/25'
														: 'rounded-full bg-red-100/80 dark:bg-red-900/30 text-red-600 dark:text-red-400'}"
									>
										<Ticket class="w-3 h-3 flex-shrink-0" />
										{t('wrapped.oshiSpotlight.theaterMeetings', {
											count: oshi.theaterMeetings
										})}
									</span>
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-bold whitespace-nowrap {isDiary
											? 'rounded-md bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] border border-dashed border-[var(--diary-rose)]/35'
											: isMagazine
												? 'rounded-[2px] bg-[var(--mag-ink)] text-[var(--mag-surface)] text-[10px]'
												: isReceipt
													? 'rounded-[2px] border border-[var(--rcpt-border-strong)] text-[var(--rcpt-ink)] text-[10px]'
													: isIdol
														? 'rounded-full bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]'
														: 'rounded-full bg-pink-100/80 dark:bg-pink-900/30 text-pink-600 dark:text-pink-400'}"
									>
										<Camera class="w-3 h-3 flex-shrink-0" />
										{oshi.twoShotCount}x
									</span>
								</div>
							</div>
						</div>
						{#if !usePortraitCards}
							<div
								class="hidden sm:flex items-center justify-end gap-1.5 flex-shrink-0 {oshiCount ===
								1
									? 'flex-nowrap'
									: 'flex-wrap md:flex-nowrap'}"
							>
								<span
									class="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-bold whitespace-nowrap {isDiary
										? 'rounded-md bg-[var(--diary-accent-soft)] text-[var(--diary-accent)] border border-dashed border-[var(--diary-accent)]/35'
										: isMagazine
											? 'rounded-[2px] bg-[var(--mag-accent)] text-white text-[10px] uppercase tracking-wider'
											: isReceipt
												? 'rounded-[2px] border border-[var(--rcpt-accent)] text-[var(--rcpt-accent)] text-[10px]'
												: isIdol
													? 'rounded-full bg-[var(--idol-accent-soft)] text-[var(--idol-accent)] border border-[var(--idol-accent)]/25'
													: 'rounded-full bg-red-100/80 dark:bg-red-900/30 text-red-600 dark:text-red-400'}"
								>
									<Ticket class="w-3 h-3 flex-shrink-0" />
									{t('wrapped.oshiSpotlight.theaterMeetings', {
										count: oshi.theaterMeetings
									})}
								</span>
								<span
									class="inline-flex items-center gap-1 px-2.5 py-1 text-[11px] font-bold whitespace-nowrap {isDiary
										? 'rounded-md bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] border border-dashed border-[var(--diary-rose)]/35'
										: isMagazine
											? 'rounded-[2px] bg-[var(--mag-ink)] text-[var(--mag-surface)] text-[10px] uppercase tracking-wider'
											: isReceipt
												? 'rounded-[2px] border border-[var(--rcpt-border-strong)] text-[var(--rcpt-ink)] text-[10px]'
												: isIdol
													? 'rounded-full bg-[var(--idol-gold-soft)] text-[var(--idol-gold)] border border-[var(--idol-gold-border)]'
													: 'rounded-full bg-pink-100/80 dark:bg-pink-900/30 text-pink-600 dark:text-pink-400'}"
								>
									<Camera class="w-3 h-3 flex-shrink-0" />
									{oshi.twoShotCount}x
								</span>
							</div>
						{/if}
					</div>
				{/each}
			</div>
		</div>
	{/if}

	<!-- Top Members Met in Theater -->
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
			<DiaryFastener variant="pin" tone="brass" class="-top-2.5 left-1/2 -translate-x-1/2" />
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
					<span class="mag-issue-index">04</span>
				{:else if !isReceipt}
					{#if isDiary}
						<UserCheck class="w-4 h-4 text-[var(--diary-accent)]" />
					{:else if isIdol}
						<UserCheck class="w-4 h-4 text-[var(--idol-accent)]" />
					{:else}
						<span
							class="flex items-center justify-center w-6 h-6 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
							><UserCheck class="w-4 h-4 text-white" /></span
						>
					{/if}
				{/if}
				{t('wrapped.mostMet.eyebrow')}
				{#if isIdol}
					<span class="idol-jp-sub hidden sm:inline">✦ 劇場メンバー</span>
				{/if}
			</h3>

			{#if wrapped.uniqueMembersMet > 0}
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
					{wrapped.uniqueMembersMet}
					{#if wrapped.totalActiveMembers > 0}
						/ {wrapped.totalActiveMembers}
					{/if}
					{t('wrapped.kpi.membersMet')}
				</span>
			{/if}
		</div>

		{#if topMember}
			<div class="grid grid-cols-1 lg:grid-cols-12 gap-3.5 sm:gap-5 items-stretch">
				<!-- #1 Member Spotlight -->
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
							<div
								class="diary-polaroid p-1.5 pb-4 sm:p-2 sm:pb-5 -rotate-2 hover:rotate-0 relative"
							>
								<DiaryFastener
									variant="clip"
									tone="brass"
									size="sm"
									class="-top-3 right-2 rotate-6"
								/>
								<div
									class="w-20 h-20 sm:w-28 sm:h-28 rounded-[2px] overflow-hidden bg-[var(--diary-paper-soft)] border border-[var(--diary-border)]"
								>
									{#if topMember.imageUrl}
										<OptimizedImage
											src={getExternalMediaUrl(topMember.imageUrl)}
											srcMedium={getExternalMediaUrl(topMember.imageUrl_medium)}
											srcSmall={getExternalMediaUrl(topMember.imageUrl_small)}
											alt={topMember.name}
											blurHash={topMember.blurHash}
											sizes="112px"
											class="w-full h-full object-cover object-top"
										/>
									{:else}
										<div
											class="w-full h-full flex items-center justify-center text-2xl sm:text-3xl font-black text-[var(--diary-accent)]"
										>
											{topMember.name.charAt(0)}
										</div>
									{/if}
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
								<div class="w-20 h-24 sm:w-28 sm:h-32 overflow-hidden bg-[var(--mag-surface-alt)]">
									{#if topMember.imageUrl}
										<OptimizedImage
											src={getExternalMediaUrl(topMember.imageUrl)}
											srcMedium={getExternalMediaUrl(topMember.imageUrl_medium)}
											srcSmall={getExternalMediaUrl(topMember.imageUrl_small)}
											alt={topMember.name}
											blurHash={topMember.blurHash}
											sizes="112px"
											class="w-full h-full object-cover object-top"
										/>
									{:else}
										<div
											class="w-full h-full flex items-center justify-center text-2xl sm:text-3xl font-bold text-[var(--mag-accent)]"
										>
											{topMember.name.charAt(0)}
										</div>
									{/if}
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
								<div class="w-20 h-20 sm:w-24 sm:h-24 overflow-hidden bg-[var(--rcpt-paper-alt)]">
									{#if topMember.imageUrl}
										<OptimizedImage
											src={getExternalMediaUrl(topMember.imageUrl)}
											srcMedium={getExternalMediaUrl(topMember.imageUrl_medium)}
											srcSmall={getExternalMediaUrl(topMember.imageUrl_small)}
											alt={topMember.name}
											blurHash={topMember.blurHash}
											sizes="96px"
											class="w-full h-full object-cover object-top"
										/>
									{:else}
										<div
											class="w-full h-full flex items-center justify-center text-2xl font-bold text-[var(--rcpt-ink)]"
										>
											{topMember.name.charAt(0)}
										</div>
									{/if}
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
									class="w-20 h-20 sm:w-28 sm:h-28 rounded-[3px] overflow-hidden bg-[var(--idol-surface-soft)]"
								>
									{#if topMember.imageUrl}
										<OptimizedImage
											src={getExternalMediaUrl(topMember.imageUrl)}
											srcMedium={getExternalMediaUrl(topMember.imageUrl_medium)}
											srcSmall={getExternalMediaUrl(topMember.imageUrl_small)}
											alt={topMember.name}
											blurHash={topMember.blurHash}
											sizes="112px"
											class="w-full h-full object-cover object-top"
										/>
									{:else}
										<div
											class="w-full h-full flex items-center justify-center text-2xl sm:text-3xl font-bold text-[var(--idol-accent)]"
										>
											{topMember.name.charAt(0)}
										</div>
									{/if}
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
								class="w-20 h-20 sm:w-28 sm:h-28 rounded-full p-1 idol-gradient shadow-lg sm:shadow-xl shadow-red-500/20"
							>
								<div
									class="w-full h-full rounded-full overflow-hidden border-2 border-white dark:border-zinc-900 bg-gray-100 dark:bg-zinc-800"
								>
									{#if topMember.imageUrl}
										<OptimizedImage
											src={getExternalMediaUrl(topMember.imageUrl)}
											srcMedium={getExternalMediaUrl(topMember.imageUrl_medium)}
											srcSmall={getExternalMediaUrl(topMember.imageUrl_small)}
											alt={topMember.name}
											blurHash={topMember.blurHash}
											sizes="112px"
											class="w-full h-full object-cover object-top"
										/>
									{:else}
										<div
											class="w-full h-full flex items-center justify-center text-2xl sm:text-3xl font-black text-red-400"
										>
											{topMember.name.charAt(0)}
										</div>
									{/if}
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
							{topMember.name}
						</h4>

						<div class="flex flex-wrap items-center sm:justify-center gap-1.5 sm:gap-2 mt-1">
							{#if topMember.generation}
								<span
									class="text-[11px] sm:text-xs font-bold {isDiary
										? 'text-[var(--diary-ink-muted)]'
										: isMagazine
											? 'text-[var(--mag-ink-muted)] uppercase tracking-wider text-[10px]'
											: isReceipt
												? 'text-[var(--rcpt-ink-muted)] text-[10px]'
												: isIdol
													? 'text-[var(--idol-ink-muted)]'
													: 'text-gray-500 dark:text-zinc-400'}"
								>
									Gen {topMember.generation}
								</span>
							{/if}
							{#if topMember.isOshi}
								<span
									class="inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-black uppercase tracking-wider whitespace-nowrap {isDiary
										? 'rounded-md bg-[var(--diary-rose-soft)] border border-dashed border-[var(--diary-rose)]/45 text-[var(--diary-rose)]'
										: isMagazine
											? 'mag-badge-accent'
											: isReceipt
												? 'border border-[var(--rcpt-accent)] text-[var(--rcpt-accent)]'
												: isIdol
													? 'rounded-full idol-crest-badge'
													: 'rounded-full bg-pink-100 dark:bg-pink-900/30 border border-pink-200 dark:border-pink-800/40 text-pink-600 dark:text-pink-400'}"
								>
									<Heart
										class="w-2.5 h-2.5 flex-shrink-0 {isDiary
											? 'fill-[var(--diary-rose)] text-[var(--diary-rose)]'
											: isMagazine || isIdol
												? 'fill-white text-white'
												: isReceipt
													? 'fill-[var(--rcpt-accent)] text-[var(--rcpt-accent)]'
													: 'fill-pink-500 text-pink-500'}"
									/>
									Oshi
								</span>
							{/if}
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
							{t('wrapped.mostMet.metCount', { count: topMember.count })}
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
							{t('wrapped.mostMet.ofShows', { pct: Math.round(topMember.percentageOfShows) })}
						</p>
					</div>
				</div>

				<!-- #2 - #5: Compact single-row list on mobile, 2x2 portrait card grid on sm+ -->
				<div class="lg:col-span-7 flex flex-col">
					{#if otherTopMembers.length > 0}
						<div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 sm:gap-3.5 h-full">
							{#each otherTopMembers as member, idx}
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
									<!-- Desktop Top Row: Rank Badge + Oshi Tag -->
									<div class="hidden sm:flex items-center justify-between gap-2">
										<span
											class="inline-flex items-center justify-center px-2.5 py-0.5 font-black text-xs {isMagazine ||
											isReceipt
												? 'rounded-[2px] text-[10px]'
												: 'rounded-full'} {rankBadgeStyle(idx + 1)}"
										>
											{isMagazine || isReceipt ? `#0${idx + 2}` : `#${idx + 2}`}
										</span>
										{#if member.isOshi}
											<span
												class="inline-flex items-center gap-1 px-2 py-0.5 text-[10px] font-bold whitespace-nowrap {isDiary
													? 'rounded-md bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] border border-dashed border-[var(--diary-rose)]/40'
													: isMagazine
														? 'mag-badge-accent'
														: isReceipt
															? 'border border-[var(--rcpt-accent)] text-[var(--rcpt-accent)]'
															: isIdol
																? 'rounded-full bg-[var(--idol-accent-soft)] text-[var(--idol-accent)] border border-[var(--idol-gold-border)]'
																: 'rounded-full bg-pink-100 dark:bg-pink-900/30 text-pink-600 dark:text-pink-400'}"
											>
												<Heart
													class="w-2.5 h-2.5 flex-shrink-0 {isDiary
														? 'fill-[var(--diary-rose)] text-[var(--diary-rose)]'
														: isMagazine
															? 'fill-white text-white'
															: isReceipt
																? 'fill-[var(--rcpt-accent)] text-[var(--rcpt-accent)]'
																: isIdol
																	? 'fill-[var(--idol-accent)] text-[var(--idol-accent)]'
																	: 'fill-pink-500 text-pink-500'}"
												/>
												Oshi
											</span>
										{/if}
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

									<!-- Portrait + Name + Generation -->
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
													class="w-10 h-10 sm:w-12 sm:h-12 rounded-[2px] overflow-hidden bg-[var(--diary-paper-soft)]"
												>
													{#if member.imageUrl}
														<OptimizedImage
															src={getExternalMediaUrl(member.imageUrl)}
															srcMedium={getExternalMediaUrl(member.imageUrl_medium)}
															srcSmall={getExternalMediaUrl(member.imageUrl_small)}
															alt={member.name}
															blurHash={member.blurHash}
															sizes="56px"
															class="w-full h-full object-cover object-top"
														/>
													{:else}
														<div
															class="w-full h-full flex items-center justify-center text-sm sm:text-lg font-black text-[var(--diary-accent)]"
														>
															{member.name.charAt(0)}
														</div>
													{/if}
												</div>
											</div>
										{:else if isMagazine || isReceipt}
											<div
												class="w-10 h-10 sm:w-12 sm:h-12 overflow-hidden flex-shrink-0 {isMagazine
													? 'border border-[var(--mag-rule-soft)] bg-[var(--mag-surface)]'
													: 'border border-[var(--rcpt-border-strong)] bg-[var(--rcpt-paper)]'}"
											>
												{#if member.imageUrl}
													<OptimizedImage
														src={getExternalMediaUrl(member.imageUrl)}
														srcMedium={getExternalMediaUrl(member.imageUrl_medium)}
														srcSmall={getExternalMediaUrl(member.imageUrl_small)}
														alt={member.name}
														blurHash={member.blurHash}
														sizes="56px"
														class="w-full h-full object-cover object-top"
													/>
												{:else}
													<div
														class="w-full h-full flex items-center justify-center text-sm font-bold"
													>
														{member.name.charAt(0)}
													</div>
												{/if}
											</div>
										{:else if isIdol}
											<div class="idol-photocard p-0.5 flex-shrink-0">
												<div
													class="w-10 h-10 sm:w-12 sm:h-12 rounded-[3px] overflow-hidden bg-[var(--idol-surface-soft)]"
												>
													{#if member.imageUrl}
														<OptimizedImage
															src={getExternalMediaUrl(member.imageUrl)}
															srcMedium={getExternalMediaUrl(member.imageUrl_medium)}
															srcSmall={getExternalMediaUrl(member.imageUrl_small)}
															alt={member.name}
															blurHash={member.blurHash}
															sizes="56px"
															class="w-full h-full object-cover object-top"
														/>
													{:else}
														<div
															class="w-full h-full flex items-center justify-center text-sm font-bold text-[var(--idol-accent)]"
														>
															{member.name.charAt(0)}
														</div>
													{/if}
												</div>
											</div>
										{:else}
											<div
												class="w-10 h-10 sm:w-14 sm:h-14 rounded-full overflow-hidden bg-gray-100 dark:bg-zinc-800 ring-2 ring-white dark:ring-zinc-800 shadow-sm flex-shrink-0"
											>
												{#if member.imageUrl}
													<OptimizedImage
														src={getExternalMediaUrl(member.imageUrl)}
														srcMedium={getExternalMediaUrl(member.imageUrl_medium)}
														srcSmall={getExternalMediaUrl(member.imageUrl_small)}
														alt={member.name}
														blurHash={member.blurHash}
														sizes="56px"
														class="w-full h-full object-cover object-top"
													/>
												{:else}
													<div
														class="w-full h-full flex items-center justify-center text-sm sm:text-lg font-black text-red-400"
													>
														{member.name.charAt(0)}
													</div>
												{/if}
											</div>
										{/if}

										<div class="min-w-0 flex-1">
											<div class="flex items-center gap-1.5">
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
													title={member.name}
												>
													{member.name}
												</p>
												{#if member.isOshi}
													<Heart
														class="sm:hidden w-3.5 h-3.5 flex-shrink-0 {isDiary
															? 'text-[var(--diary-rose)] fill-[var(--diary-rose)]'
															: isMagazine
																? 'text-[var(--mag-accent)] fill-[var(--mag-accent)]'
																: isReceipt
																	? 'text-[var(--rcpt-accent)] fill-[var(--rcpt-accent)]'
																	: isIdol
																		? 'text-[var(--idol-accent)] fill-[var(--idol-accent)]'
																		: 'text-pink-500 fill-pink-500'}"
													/>
												{/if}
											</div>
											{#if member.generation}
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
													Gen {member.generation}
												</p>
											{/if}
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
											{member.count}x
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
											{Math.round(member.percentageOfShows)}%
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
											{t('wrapped.mostMet.metCount', { count: member.count })}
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
											{t('wrapped.mostMet.ofShowsShort', {
												pct: Math.round(member.percentageOfShows)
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
							{t('wrapped.mostMet.singleMemberNote')}
						</div>
					{/if}
				</div>
			</div>
			{#if wrapped.matchedShowsCount > 0}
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
					{t('wrapped.mostMet.matchedBasis', {
						matched: wrapped.matchedShowsCount,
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
					<Users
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
						: t('wrapped.mostMet.noLineupData')}
				</p>
			</div>
		{/if}
	</div>
</div>
