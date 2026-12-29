<script lang="ts">
	import { UserCheck, Users, Crown, Heart, Ticket, Camera } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import { OptimizedImage } from '$lib/components/common';
	import type { WrappedStats } from '$lib/types';

	interface Props {
		wrapped: WrappedStats;
	}

	let { wrapped }: Props = $props();

	const { t } = useTranslation();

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
		if (rankIndex === 0)
			return 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900/30 dark:text-yellow-500';
		if (rankIndex === 1) return 'bg-gray-200 text-gray-600 dark:bg-zinc-800 dark:text-gray-400';
		if (rankIndex === 2)
			return 'bg-orange-100 text-orange-700 dark:bg-orange-900/30 dark:text-orange-500';
		return 'bg-red-50 text-red-500 dark:bg-red-900/20 dark:text-red-400';
	}
</script>

<div class="space-y-6">
	<!-- Oshi Spotlight (above Most Met in Theater) -->
	{#if wrapped.oshiSpotlight && wrapped.oshiSpotlight.length > 0}
		<div
			class="bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 shadow-2xl shadow-pink-500/10 dark:shadow-pink-950/40 transition-all duration-300 hover:shadow-pink-500/15 {oshiCount ===
			1
				? 'max-w-xl mx-auto'
				: ''}"
		>
			<h3
				class="font-black text-[10px] sm:text-xs uppercase tracking-[0.2em] text-gray-400 mb-4 flex items-center gap-2"
			>
				<Heart class="w-4 h-4 text-pink-500 fill-pink-500" />
				{t('wrapped.oshiSpotlight.title')}
			</h3>

			<div class="grid {oshiGridClass} gap-3">
				{#each wrapped.oshiSpotlight as oshi}
					<div
						class="flex items-center gap-3 p-3 sm:p-3.5 rounded-2xl bg-pink-50/50 dark:bg-pink-950/15 border border-pink-100/80 dark:border-pink-900/25 {usePortraitCards
							? 'sm:flex-col sm:text-center sm:gap-2.5 sm:p-4'
							: 'sm:justify-between'}"
					>
						<div
							class="flex items-center gap-3 min-w-0 {usePortraitCards
								? 'sm:flex-col sm:gap-2.5 sm:w-full'
								: 'flex-1'}"
						>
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
							<div class="min-w-0 {usePortraitCards ? 'w-full' : 'flex-1'}">
								<p class="text-sm font-black text-gray-900 dark:text-white truncate">
									{oshi.name}
								</p>
								<div
									class="flex flex-wrap items-center gap-1.5 mt-1.5 {usePortraitCards
										? 'sm:justify-center'
										: 'sm:hidden'}"
								>
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-red-100/80 dark:bg-red-900/30 text-[11px] font-bold text-red-600 dark:text-red-400 whitespace-nowrap"
									>
										<Ticket class="w-3 h-3 flex-shrink-0" />
										{t('wrapped.oshiSpotlight.theaterMeetings', {
											count: oshi.theaterMeetings
										})}
									</span>
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-pink-100/80 dark:bg-pink-900/30 text-[11px] font-bold text-pink-600 dark:text-pink-400 whitespace-nowrap"
									>
										<Camera class="w-3 h-3 flex-shrink-0" />
										{oshi.twoShotCount}x
									</span>
								</div>
							</div>
						</div>
						{#if !usePortraitCards}
							<div class="hidden sm:flex flex-wrap items-center justify-end gap-1.5 flex-shrink-0">
								<span
									class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-red-100/80 dark:bg-red-900/30 text-[11px] font-bold text-red-600 dark:text-red-400 whitespace-nowrap"
								>
									<Ticket class="w-3 h-3 flex-shrink-0" />
									{t('wrapped.oshiSpotlight.theaterMeetings', {
										count: oshi.theaterMeetings
									})}
								</span>
								<span
									class="inline-flex items-center gap-1 px-2.5 py-1 rounded-full bg-pink-100/80 dark:bg-pink-900/30 text-[11px] font-bold text-pink-600 dark:text-pink-400 whitespace-nowrap"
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
		class="bg-white/90 dark:bg-zinc-900/90 backdrop-blur-xl border border-white/40 dark:border-white/10 rounded-3xl sm:rounded-[2rem] p-5 sm:p-6 shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15"
	>
		<div class="flex flex-wrap items-center justify-between gap-2.5 mb-4 sm:mb-5">
			<h3
				class="font-black text-[10px] sm:text-xs uppercase tracking-[0.2em] text-gray-400 flex items-center gap-2"
			>
				<UserCheck class="w-4 h-4 text-red-500" />
				{t('wrapped.mostMet.eyebrow')}
			</h3>

			{#if wrapped.uniqueMembersMet > 0}
				<span
					class="inline-flex items-center gap-1.5 px-2.5 sm:px-3 py-1 rounded-full bg-pink-50 dark:bg-pink-950/30 border border-pink-200/70 dark:border-pink-900/40 text-[11px] sm:text-xs font-bold text-pink-600 dark:text-pink-400 whitespace-nowrap flex-shrink-0"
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
				<!-- #1 Member Spotlight (compact horizontal on mobile, full card on sm+) -->
				<div
					class="lg:col-span-5 rounded-2xl p-4 sm:p-6 bg-gradient-to-br from-red-50 via-pink-50/70 to-white dark:from-red-950/30 dark:via-pink-950/15 dark:to-zinc-900 border border-red-100 dark:border-red-900/30 flex flex-row sm:flex-col items-center sm:text-center sm:justify-center gap-4 sm:gap-0"
				>
					<div class="relative sm:mb-4 flex-shrink-0">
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
					</div>

					<div class="min-w-0 flex-1 sm:flex-initial">
						<h4
							class="text-base sm:text-xl font-black text-gray-900 dark:text-white leading-tight sm:mt-1 truncate"
						>
							{topMember.name}
						</h4>

						<div class="flex flex-wrap items-center sm:justify-center gap-1.5 sm:gap-2 mt-1">
							{#if topMember.generation}
								<span class="text-[11px] sm:text-xs font-bold text-gray-500 dark:text-zinc-400">
									Gen {topMember.generation}
								</span>
							{/if}
							{#if topMember.isOshi}
								<span
									class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-pink-100 dark:bg-pink-900/30 border border-pink-200 dark:border-pink-800/40 text-[10px] font-black uppercase tracking-wider text-pink-600 dark:text-pink-400 whitespace-nowrap"
								>
									<Heart class="w-2.5 h-2.5 fill-pink-500 text-pink-500 flex-shrink-0" />
									Oshi
								</span>
							{/if}
						</div>

						<div
							class="mt-1.5 sm:mt-2.5 text-xl sm:text-2xl font-black tracking-tight idol-text-gradient"
						>
							{t('wrapped.mostMet.metCount', { count: topMember.count })}
						</div>
						<p
							class="text-[11px] sm:text-xs text-gray-500 dark:text-zinc-400 font-semibold mt-0.5 sm:mt-1"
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
									class="relative rounded-2xl p-2.5 sm:p-4 bg-red-50/40 dark:bg-red-950/10 border border-red-100/70 dark:border-red-900/20 flex flex-row sm:flex-col items-center sm:items-stretch sm:justify-between gap-3 transition-all duration-200 hover:bg-red-50/70 dark:hover:bg-red-950/20"
								>
									<!-- Desktop Top Row: Rank Badge + Oshi Tag -->
									<div class="hidden sm:flex items-center justify-between gap-2">
										<span
											class="inline-flex items-center justify-center px-2.5 py-0.5 rounded-full font-black text-xs {rankBadgeStyle(
												idx + 1
											)}"
										>
											#{idx + 2}
										</span>
										{#if member.isOshi}
											<span
												class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-pink-100 dark:bg-pink-900/30 text-[10px] font-bold text-pink-600 dark:text-pink-400 whitespace-nowrap"
											>
												<Heart class="w-2.5 h-2.5 fill-pink-500 text-pink-500 flex-shrink-0" />
												Oshi
											</span>
										{/if}
									</div>

									<!-- Mobile Rank Circle -->
									<div
										class="sm:hidden w-7 h-7 rounded-full flex items-center justify-center font-black text-xs flex-shrink-0 {rankBadgeStyle(
											idx + 1
										)}"
									>
										{idx + 2}
									</div>

									<!-- Portrait + Name + Generation -->
									<div class="flex items-center gap-3 sm:gap-3.5 flex-1 min-w-0">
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

										<div class="min-w-0 flex-1">
											<div class="flex items-center gap-1.5">
												<p
													class="text-sm sm:text-base font-bold sm:font-black text-gray-900 dark:text-white leading-tight truncate"
													title={member.name}
												>
													{member.name}
												</p>
												{#if member.isOshi}
													<Heart
														class="sm:hidden w-3.5 h-3.5 text-pink-500 fill-pink-500 flex-shrink-0"
													/>
												{/if}
											</div>
											{#if member.generation}
												<p class="text-[11px] font-semibold sm:font-bold text-gray-400 mt-0.5">
													Gen {member.generation}
												</p>
											{/if}
										</div>
									</div>

									<!-- Mobile Right-Aligned Count -->
									<div class="sm:hidden text-right flex-shrink-0 pl-1">
										<div class="text-sm font-black idol-text-gradient leading-none">
											{member.count}x
										</div>
										<div class="text-[10px] font-semibold text-gray-400 mt-0.5">
											{Math.round(member.percentageOfShows)}%
										</div>
									</div>

									<!-- Desktop Bottom Footer: Crisp Count & Show Share -->
									<div
										class="hidden sm:flex items-baseline justify-between pt-2.5 border-t border-red-100/70 dark:border-red-900/20"
									>
										<span class="text-lg font-black idol-text-gradient leading-none">
											{t('wrapped.mostMet.metCount', { count: member.count })}
										</span>
										<span class="text-[11px] font-bold text-gray-400">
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
							class="h-full flex items-center justify-center p-6 rounded-2xl bg-gray-50 dark:bg-zinc-800/50 border border-gray-100 dark:border-zinc-800 text-center text-xs text-gray-500 dark:text-zinc-400"
						>
							{t('wrapped.mostMet.singleMemberNote')}
						</div>
					{/if}
				</div>
			</div>
			{#if wrapped.matchedShowsCount > 0}
				<p
					class="mt-3.5 text-[11px] font-medium text-gray-400 dark:text-zinc-500 text-center sm:text-right"
				>
					{t('wrapped.mostMet.matchedBasis', {
						matched: wrapped.matchedShowsCount,
						total: wrapped.totalShows
					})}
				</p>
			{/if}
		{:else}
			<div class="flex flex-col items-center justify-center text-center text-gray-400 py-10">
				<div
					class="w-14 h-14 rounded-2xl bg-red-50 dark:bg-red-900/20 mb-3 flex items-center justify-center"
				>
					<Users class="w-7 h-7 opacity-30 text-red-500" />
				</div>
				<p class="text-xs font-bold uppercase tracking-wide opacity-50">
					{wrapped.totalShows === 0
						? t('profile.recentActivity.noActivity')
						: t('wrapped.mostMet.noLineupData')}
				</p>
			</div>
		{/if}
	</div>
</div>
