<script lang="ts">
	import { onMount, untrack } from 'svelte';
	import { fade, slide } from 'svelte/transition';
	import { goto } from '$app/navigation';
	import type { ReplayVideo } from '$lib/types/replay';
	import { page as pageStore } from '$app/stores';
	import { replayStore } from '$lib/stores/replay.svelte';
	import { liveNavbarStore } from '$lib/stores/liveNavbar.svelte';
	import { membersStore } from '$lib/stores/theater.svelte';
	import OptimizedImage from '$lib/components/common/OptimizedImage.svelte';
	import PlatformLogo from '$lib/components/live/PlatformLogo.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getPlatformIcon } from '$lib/constants/live';
	import {
		formatTimeAgo,
		formatLiveDate,
		formatDateOnly,
		formatDurationColon
	} from '$lib/utils/time';
	import {
		Search,
		Play,
		RotateCcw,
		User,
		List,
		ExternalLink,
		ChevronLeft,
		ChevronRight,
		X,
		LoaderCircle
	} from 'lucide-svelte';

	const { t, locale } = useTranslation();

	interface Props {
		basePath?: string;
	}

	let { basePath = '/jkt48/live/replay' }: Props = $props();

	let search = $state('');
	let platformFilter = $state('all');

	let memberFilter = $state<string | null>(null);
	let page = $state(1);
	const perPage = 20;
	let isFilterOpen = $state(false);

	let isSearchOpen = $state(false);
	let searchInput: HTMLInputElement | undefined = $state();
	let memberMap = $derived.by(() => {
		const map = new Map<string, { id?: string | number; img_small?: string; blurHash?: string }>();
		for (const m of membersStore.list) {
			const key = m.nickname?.toLowerCase();
			if (key) {
				map.set(key, { id: m.id, img_small: m.img_small, blurHash: m.blurHash });
			}
		}
		return map;
	});

	function getIsoDate(dateStr: string | null | undefined): string {
		if (!dateStr) return '';
		if (dateStr.includes(' WIB')) {
			return dateStr.replace(' WIB', '').replace(' ', 'T') + '+07:00';
		}
		return dateStr;
	}

	function getDisplayDate(dateStr: string | null | undefined, loc: string): string {
		if (!dateStr) return '';
		if (dateStr.includes(' WIB')) {
			return formatLiveDate(getIsoDate(dateStr), loc);
		}
		return formatDateOnly(dateStr, loc);
	}
	let memberList = $derived.by(() => {
		const list: { nickname: string; img_small?: string; blurHash?: string }[] = [];
		for (const m of membersStore.list) {
			const key = m.nickname?.toLowerCase();
			if (key) {
				list.push({ nickname: key, img_small: m.img_small, blurHash: m.blurHash });
			}
		}
		return list;
	});
	let avatarScrollRef: HTMLDivElement | undefined = $state();
	let atEnd = $state(true);
	let containerRef: HTMLDivElement | undefined = $state();

	$effect(() => {
		if (avatarScrollRef) {
			atEnd =
				avatarScrollRef.scrollLeft + avatarScrollRef.clientWidth >= avatarScrollRef.scrollWidth - 4;
		}
	});

	function onAvatarScroll() {
		if (!avatarScrollRef) return;
		atEnd =
			avatarScrollRef.scrollLeft + avatarScrollRef.clientWidth >= avatarScrollRef.scrollWidth - 4;
	}

	onMount(() => {
		membersStore.load({ limit: 100 }, true);
	});

	let debouncedSearch = $state('');

	$effect(() => {
		const currentSearch = search;
		const timeout = setTimeout(() => {
			debouncedSearch = currentSearch;
		}, 300);
		return () => clearTimeout(timeout);
	});

	$effect(() => {
		// Reset page when search query changes
		const _ = search;
		untrack(() => {
			page = 1;
		});
	});

	$effect(() => {
		replayStore.loadVideos(page, perPage, debouncedSearch, platformFilter, memberFilter || '');
	});

	$effect(() => {
		liveNavbarStore.rightSnippet = rightActions;
		return () => {
			if (liveNavbarStore.rightSnippet === rightActions) {
				liveNavbarStore.rightSnippet = undefined;
			}
		};
	});

	function clickOutside(node: HTMLElement, param: { close: () => void; exclude?: string }) {
		const handle = (event: MouseEvent) => {
			const target = event.target as Element;
			if (node && !node.contains(target) && (!param.exclude || !target.closest(param.exclude))) {
				param.close();
			}
		};
		document.addEventListener('click', handle, true);
		return {
			destroy() {
				document.removeEventListener('click', handle, true);
			}
		};
	}

	let paginatedVideos = $derived(replayStore.videos);
	let totalCount = $derived(replayStore.pagination.total_data);
	let totalPages = $derived(replayStore.pagination.last_page);

	let startIndex = $derived(totalCount === 0 ? 0 : (page - 1) * perPage + 1);
	let endIndex = $derived(totalCount === 0 ? 0 : Math.min(page * perPage, totalCount));

	function getYouTubeThumbnail(youtubeId: string | undefined): string {
		if (!youtubeId) return '';
		return `https://img.youtube.com/vi/${youtubeId}/mqdefault.jpg`;
	}

	function handleVideoClick(vid: ReplayVideo) {
		try {
			localStorage.setItem('replay_video', JSON.stringify(vid));
		} catch (e) {
			console.error('Failed to save replay_video to localStorage:', e);
		}
		goto(`${basePath}/${vid.youtube_id}`);
	}

	$effect(() => {
		if (isSearchOpen) {
			requestAnimationFrame(() => searchInput?.focus());
		}
	});

	function setPlatform(filter: string) {
		platformFilter = filter;
		isFilterOpen = false;
		page = 1;
	}

	function goToPage(p: number) {
		page = p;
		containerRef?.scrollTo({ top: 0, behavior: 'smooth' });
	}

	function setMemberFilter(nickname: string | null) {
		memberFilter = memberFilter === nickname ? null : nickname;
		page = 1;
	}

	let pageNumbers = $derived.by(() => {
		const pages: (number | string)[] = [];
		if (totalPages <= 7) {
			for (let i = 1; i <= totalPages; i++) pages.push(i);
		} else {
			pages.push(1);
			if (page > 3) pages.push('...');
			for (let i = Math.max(2, page - 1); i <= Math.min(totalPages - 1, page + 1); i++) {
				pages.push(i);
			}
			if (page < totalPages - 2) pages.push('...');
			pages.push(totalPages);
		}
		return pages;
	});

	const platformOptions = [
		{ label: t('replay.list.all'), value: 'all', icon: null },
		{ label: t('replay.list.idn'), value: 'idn', icon: 'idn' },
		{ label: t('replay.list.showroom'), value: 'showroom', icon: 'showroom' }
	];

	let selectedOption = $derived(
		platformOptions.find((o) => o.value === platformFilter) || platformOptions[0]
	);
</script>

{#snippet rightActions()}
	<div class="flex items-center gap-1 md:gap-2">
		<span
			class="text-xs text-slate-600 dark:text-slate-300 md:text-slate-500 md:dark:text-slate-400 font-semibold md:font-medium whitespace-nowrap tabular-nums pl-1.5 md:pl-0"
		>
			{startIndex}-{endIndex}/{totalCount}
		</span>
		<div class="relative">
			<button
				data-replay-search="true"
				onclick={() => (isSearchOpen = !isSearchOpen)}
				class="flex items-center justify-center rounded-full transition-all cursor-pointer h-8 sm:h-9 w-8 sm:w-9 md:border md:shadow-sm {isSearchOpen
					? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400 md:bg-red-50 md:dark:bg-red-900/20 md:border-red-100 md:dark:border-red-800'
					: 'text-slate-700 dark:text-slate-200 hover:bg-black/[0.06] dark:hover:bg-white/[0.1] md:bg-white md:dark:bg-zinc-800 md:text-slate-700 md:dark:text-slate-300 md:border-slate-200 md:dark:border-zinc-700 md:hover:border-red-200 md:dark:hover:border-red-500/50 md:hover:text-red-600 md:dark:hover:text-red-400'}"
			>
				<Search size={15} />
			</button>

			{#if isSearchOpen}
				<div
					use:clickOutside={{
						close: () => (isSearchOpen = false),
						exclude: '[data-replay-search]'
					}}
					transition:slide={{ duration: 150 }}
					class="ios-liquid-popover-mobile fixed md:absolute top-[72px] left-3.5 right-3.5 md:top-full md:left-auto md:right-0 mt-0 md:mt-2 z-[7000] md:w-64 md:bg-white md:dark:bg-zinc-900 rounded-[24px] md:rounded-2xl md:border md:border-slate-200 md:dark:border-zinc-700 md:shadow-xl overflow-hidden p-3"
				>
					<div class="relative flex items-center w-full">
						<input
							bind:this={searchInput}
							type="text"
							placeholder={t('replay.list.searchPlaceholder')}
							bind:value={search}
							class="w-full pl-3.5 pr-8 py-2.5 md:py-2 bg-black/[0.04] dark:bg-white/[0.07] md:bg-slate-50 md:dark:bg-zinc-800 border border-black/[0.07] dark:border-white/[0.1] md:border-slate-200 md:dark:border-zinc-700 rounded-2xl md:rounded-xl text-sm text-slate-900 dark:text-white placeholder-slate-400 dark:placeholder-zinc-500 outline-none focus:border-red-500/50 focus:ring-2 focus:ring-red-500/10 transition-all"
						/>
						<div class="absolute right-2.5 flex items-center justify-center">
							{#if replayStore.loading || search !== debouncedSearch}
								<LoaderCircle size={15} class="animate-spin text-slate-400 dark:text-zinc-500" />
							{:else if search}
								<button
									onclick={() => {
										search = '';
										searchInput?.focus();
									}}
									class="p-0.5 rounded-full hover:bg-slate-200 dark:hover:bg-zinc-700 text-slate-400 hover:text-slate-600 dark:text-zinc-500 dark:hover:text-zinc-300 transition-colors"
									aria-label="Clear search"
								>
									<X size={14} />
								</button>
							{/if}
						</div>
					</div>
				</div>
			{/if}
		</div>

		<div class="relative">
			<button
				data-replay-filter="true"
				onclick={() => (isFilterOpen = !isFilterOpen)}
				class="flex items-center justify-center rounded-full transition-all cursor-pointer h-8 sm:h-9 w-8 sm:w-9 md:border md:shadow-sm {isFilterOpen
					? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400 md:bg-red-50 md:dark:bg-red-900/20 md:border-red-100 md:dark:border-red-800'
					: 'text-slate-700 dark:text-slate-200 hover:bg-black/[0.06] dark:hover:bg-white/[0.1] md:bg-white md:dark:bg-zinc-800 md:text-slate-700 md:dark:text-slate-300 md:border-slate-200 md:dark:border-zinc-700 md:hover:border-red-200 md:dark:hover:border-red-500/50 md:hover:text-red-600 md:dark:hover:text-red-400'}"
			>
				{#if selectedOption.icon}
					<span
						class="text-[10px] sm:text-xs font-black uppercase text-slate-700 dark:text-slate-200"
						>{getPlatformIcon(selectedOption.icon).charAt(0)}</span
					>
				{:else}
					<List size={15} />
				{/if}
			</button>

			{#if isFilterOpen}
				<div
					use:clickOutside={{
						close: () => (isFilterOpen = false),
						exclude: '[data-replay-filter]'
					}}
					transition:slide={{ duration: 150 }}
					class="ios-liquid-popover-mobile absolute top-full right-0 mt-3.5 md:mt-2 z-[7000] min-w-[190px] md:min-w-[180px] md:bg-white md:dark:bg-zinc-900 rounded-[24px] md:rounded-2xl md:border md:border-slate-200 md:dark:border-zinc-700 md:shadow-xl overflow-hidden p-1.5 md:p-0"
				>
					{#each platformOptions as opt}
						<button
							class="w-full flex items-center gap-3 px-3.5 py-2.5 md:px-4 text-sm font-bold rounded-2xl md:rounded-none transition-colors text-left cursor-pointer {platformFilter ===
							opt.value
								? 'bg-red-500/15 dark:bg-red-500/20 text-red-600 dark:text-red-400 md:bg-red-50 md:dark:bg-red-900/20'
								: 'text-slate-800 dark:text-slate-200 hover:bg-black/[0.04] dark:hover:bg-white/[0.06] md:text-slate-700 md:dark:text-slate-300 md:hover:bg-slate-50 md:dark:hover:bg-zinc-800'}"
							onclick={() => setPlatform(opt.value)}
						>
							{#if opt.icon}
								<PlatformLogo platform={opt.icon} size="xs" />
							{:else}
								{opt.label}
							{/if}
						</button>
					{/each}
				</div>
			{/if}
		</div>
	</div>
{/snippet}

<div
	bind:this={containerRef}
	class="h-full w-full overflow-y-auto pt-[calc(4.75rem+env(safe-area-inset-top))] md:pt-4 px-4 sm:px-6 lg:px-8 pb-28"
>
	<div class="max-w-7xl mx-auto w-full">
		<div class="flex flex-col gap-2">
			{#if !(replayStore.error && replayStore.videos.length === 0)}
				{#if memberList.length === 0}
					<div class="flex gap-3 py-2 px-1">
						{#each Array(5) as _}
							<div class="shrink-0 flex flex-col items-center gap-1">
								<div
									class="w-10 h-10 sm:w-11 sm:h-11 rounded-full bg-slate-200 dark:bg-zinc-800 animate-pulse"
								></div>
								<div class="w-8 h-2 rounded bg-slate-200 dark:bg-zinc-800 animate-pulse"></div>
							</div>
						{/each}
					</div>
				{:else}
					<div class="flex gap-3 py-2 px-1">
						<div class="shrink-0">
							<button
								onclick={() => setMemberFilter(null)}
								class="flex flex-col items-center gap-1 cursor-pointer"
								title={t('replay.list.allMembers')}
							>
								<div
									class="w-10 h-10 sm:w-11 sm:h-11 rounded-full flex items-center justify-center text-xs font-bold transition-all {!memberFilter
										? 'ring-2 ring-red-500 ring-offset-2 ring-offset-white dark:ring-offset-zinc-900 bg-red-500 text-white'
										: 'bg-slate-200 dark:bg-zinc-700 text-slate-500 dark:text-slate-400 hover:bg-slate-300 dark:hover:bg-zinc-600'}"
								>
									<List size={16} />
								</div>
								<span
									class="text-[10px] text-slate-500 dark:text-slate-400 truncate max-w-12 text-center font-medium"
								>
									{t('replay.list.all')}
								</span>
							</button>
						</div>
						<div
							bind:this={avatarScrollRef}
							onscroll={onAvatarScroll}
							class="flex gap-3 overflow-x-auto overflow-y-clip hide-scrollbar flex-1 py-1 pl-1"
							style="scrollbar-width: none; -ms-overflow-style: none; -webkit-mask-image: {!atEnd
								? 'linear-gradient(to right, black calc(100% - 40px), transparent 100%)'
								: 'none'}; mask-image: {!atEnd
								? 'linear-gradient(to right, black calc(100% - 40px), transparent 100%)'
								: 'none'};"
						>
							{#each memberList as m (m.nickname)}
								<button
									onclick={() => setMemberFilter(m.nickname)}
									class="shrink-0 flex flex-col items-center gap-1 cursor-pointer"
									title={m.nickname}
								>
									<div
										class="w-10 h-10 sm:w-11 sm:h-11 rounded-full overflow-hidden transition-all {memberFilter ===
										m.nickname
											? 'ring-2 ring-red-500 ring-offset-2 ring-offset-white dark:ring-offset-zinc-900'
											: 'ring-1 ring-slate-300 dark:ring-zinc-600 hover:ring-slate-400 dark:hover:ring-zinc-500'}"
									>
										<OptimizedImage
											src={m.img_small}
											srcSmall={m.img_small}
											blurHash={m.blurHash}
											alt={m.nickname}
											class="w-full h-full object-cover"
											noBackground={true}
										/>
									</div>
									<span
										class="text-[10px] text-slate-500 dark:text-slate-400 truncate max-w-12 text-center font-medium"
									>
										{m.nickname}
									</span>
								</button>
							{/each}
						</div>
					</div>
				{/if}
			{/if}
			{#if replayStore.loading && replayStore.videos.length === 0}
				<div class="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-4 gap-4">
					{#each Array(8) as _, index (index)}
						<div class="animate-pulse">
							<div class="aspect-video bg-slate-200 dark:bg-zinc-800 rounded-xl"></div>
							<div class="mt-3 space-y-2 px-1">
								<div class="h-4 w-3/4 bg-slate-200 dark:bg-zinc-800 rounded"></div>
								<div class="h-3 w-1/2 bg-slate-200 dark:bg-zinc-800 rounded"></div>
							</div>
						</div>
					{/each}
				</div>
			{:else if replayStore.error && replayStore.videos.length === 0}
				<div class="flex flex-col items-center justify-center py-24 text-center px-6" in:fade>
					<div
						class="w-24 h-24 rounded-full bg-slate-100 dark:bg-zinc-900 flex items-center justify-center mb-6 text-slate-300 dark:text-zinc-800"
					>
						<RotateCcw size={40} />
					</div>
					<h2 class="text-2xl font-black text-slate-900 dark:text-white mb-2">
						{t('replay.list.loadError')}
					</h2>
					<p class="text-slate-500 dark:text-slate-400 font-medium max-w-md text-sm">
						{replayStore.error}
					</p>
					<button
						class="mt-6 px-6 py-3 bg-red-600 text-white rounded-xl text-xs font-black uppercase tracking-widest hover:bg-red-500 transition-all"
						onclick={() => replayStore.loadVideos()}
					>
						{t('replay.list.retry')}
					</button>
				</div>
			{:else if paginatedVideos.length === 0}
				<div class="flex flex-col items-center justify-center py-24 text-center px-6" in:fade>
					<div
						class="w-24 h-24 rounded-full bg-slate-100 dark:bg-zinc-900 flex items-center justify-center mb-6 text-slate-300 dark:text-zinc-800"
					>
						<RotateCcw size={40} />
					</div>
					<h2 class="text-2xl font-black text-slate-900 dark:text-white mb-2">
						{t('replay.list.empty')}
					</h2>
					<p class="text-slate-500 dark:text-slate-400 font-medium max-w-md text-sm">
						{search || platformFilter !== 'all'
							? t('replay.list.noSearchResults')
							: t('replay.list.noVideos')}
					</p>
				</div>
			{:else}
				<div class="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-4 gap-3 sm:gap-4">
					{#each paginatedVideos as video, index (video.live_id || video.youtube_id ? `${video.live_id || video.youtube_id}-${index}` : index)}
						{@const memberData = memberMap.get(video.member.toLowerCase())}
						<button
							class="group flex flex-col justify-start text-left w-full h-full focus:outline-none cursor-pointer"
							onclick={() => {
								if (video.youtube_id) handleVideoClick(video);
							}}
						>
							<div
								class="relative aspect-video rounded-xl overflow-hidden bg-slate-100 dark:bg-zinc-800"
							>
								<img
									src={getYouTubeThumbnail(video.youtube_id)}
									alt={video.title}
									loading="lazy"
									class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
								/>
								<div
									class="absolute inset-0 bg-black/0 group-hover:bg-black/40 transition-all duration-300 flex flex-col items-center justify-center gap-2"
								>
									<div
										class="w-12 h-12 rounded-full bg-white/90 shadow-lg flex items-center justify-center opacity-0 group-hover:opacity-100 scale-50 group-hover:scale-100 transition-all duration-300"
									>
										<Play size={20} class="text-red-600 ml-0.5" fill="currentColor" />
									</div>
									<a
										href={'https://www.youtube.com/watch?v=' + video.youtube_id}
										target="_blank"
										rel="noopener noreferrer"
										class="relative inline-flex items-center justify-center text-[10px] text-white/80 hover:text-white underline underline-offset-2 opacity-0 group-hover:opacity-100 pointer-events-none group-hover:pointer-events-auto transition-all duration-300 group/link"
										onclick={(e) => e.stopPropagation()}
									>
										<span>MyPage48</span>
										<span
											class="absolute -right-4 opacity-0 group-hover/link:opacity-100 transition-opacity"
										>
											<ExternalLink size={10} />
										</span>
									</a>
								</div>
								<div class="absolute top-2 right-2">
									<PlatformLogo
										platform={video.platform === 'SHOWROOM' ? 'showroom' : 'idn'}
										size="xs"
									/>
								</div>
								{#if video.duration}
									<div
										class="absolute bottom-1.5 right-1.5 bg-black/80 text-white text-[11px] font-medium px-1.5 py-0.5 rounded tracking-wide tabular-nums"
									>
										{formatDurationColon(video.duration)}
									</div>
								{/if}
							</div>
							<div class="flex gap-2.5 mt-2.5 px-1">
								<div class="shrink-0">
									{#if membersStore.isLoading}
										<div
											class="w-9 h-9 rounded-full bg-slate-200 dark:bg-zinc-800 animate-pulse"
										></div>
									{:else if memberData}
										{#if memberData.id && video.member.toUpperCase() !== 'JKT48'}
											<a
												href={$pageStore.url.pathname.startsWith('/jkt48')
													? `/jkt48/members?id=${memberData.id}`
													: `/theater/members/${memberData.id}`}
												class="block w-9 h-9 rounded-full hover:ring-2 hover:ring-red-500 transition-all cursor-pointer z-10 relative"
												onclick={(e) => {
													e.preventDefault();
													e.stopPropagation();
													goto(
														$pageStore.url.pathname.startsWith('/jkt48')
															? `/jkt48/members?id=${memberData.id}`
															: `/theater/members/${memberData.id}`
													);
												}}
												data-sveltekit-preload-data="hover"
											>
												<OptimizedImage
													src={memberData.img_small}
													srcSmall={memberData.img_small}
													blurHash={memberData.blurHash}
													alt={video.member}
													class="w-9 h-9 rounded-full object-cover"
													noBackground={true}
												/>
											</a>
										{:else}
											<OptimizedImage
												src={memberData.img_small}
												srcSmall={memberData.img_small}
												blurHash={memberData.blurHash}
												alt={video.member}
												class="w-9 h-9 rounded-full object-cover"
												noBackground={true}
											/>
										{/if}
									{:else}
										<div
											class="w-9 h-9 rounded-full bg-slate-200 dark:bg-zinc-700 flex items-center justify-center"
										>
											<User size={16} class="text-slate-400 dark:text-zinc-500" />
										</div>
									{/if}
								</div>
								<div class="min-w-0 flex-1">
									{#if video.title}
										<h3
											class="text-sm sm:text-[15px] font-semibold text-slate-900 dark:text-white line-clamp-2 leading-snug mb-1"
											title={video.title}
										>
											{video.title}
										</h3>
									{/if}
									<div class="flex flex-col gap-0.5">
										<p
											class="text-xs sm:text-[13px] text-slate-500 dark:text-[#AAAAAA] truncate leading-snug"
										>
											{#if memberData?.id && video.member.toUpperCase() !== 'JKT48'}
												<a
													href={$pageStore.url.pathname.startsWith('/jkt48')
														? `/jkt48/members?id=${memberData.id}`
														: `/theater/members/${memberData.id}`}
													class="font-semibold text-slate-700 dark:text-slate-300 hover:text-red-500 dark:hover:text-red-400 transition-colors cursor-pointer z-10 relative"
													onclick={(e) => {
														e.preventDefault();
														e.stopPropagation();
														goto(
															$pageStore.url.pathname.startsWith('/jkt48')
																? `/jkt48/members?id=${memberData.id}`
																: `/theater/members/${memberData.id}`
														);
													}}
													data-sveltekit-preload-data="hover"
												>
													{video.member}
												</a>
											{:else}
												<span class="font-semibold text-slate-700 dark:text-slate-300"
													>{video.member}</span
												>
											{/if}
											• {video.date ? formatTimeAgo(getIsoDate(video.date), t) : ''}
										</p>
										<div
											class="text-xs sm:text-[13px] text-slate-500 dark:text-[#AAAAAA] truncate leading-snug"
										>
											{getDisplayDate(video.date, locale.value)}
										</div>
									</div>
								</div>
							</div>
						</button>
					{/each}
				</div>

				{#if totalPages > 1}
					<div class="flex items-center justify-center gap-1 sm:gap-2 mt-8 flex-wrap">
						<button
							class="flex items-center justify-center h-9 px-2.5 sm:px-3.5 rounded-xl text-xs font-bold transition-all cursor-pointer shrink-0 {page ===
							1
								? 'text-slate-400 dark:text-zinc-600 cursor-not-allowed'
								: 'text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-zinc-800'}"
							disabled={page === 1}
							onclick={() => goToPage(page - 1)}
						>
							<ChevronLeft size={16} />
							<span class="hidden sm:inline ml-1">{t('replay.list.prev')}</span>
						</button>

						{#each pageNumbers as p}
							{#if p === '...'}
								<span
									class="w-9 h-9 flex items-center justify-center text-xs text-slate-400 dark:text-zinc-600 shrink-0 select-none"
									>...</span
								>
							{:else}
								<button
									class="w-9 h-9 flex items-center justify-center rounded-xl text-xs font-bold transition-all cursor-pointer shrink-0 {page ===
									p
										? 'bg-red-600 text-white shadow-md shadow-red-600/20'
										: 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-zinc-800'}"
									onclick={() => goToPage(p as number)}
								>
									{p}
								</button>
							{/if}
						{/each}

						<button
							class="flex items-center justify-center h-9 px-2.5 sm:px-3.5 rounded-xl text-xs font-bold transition-all cursor-pointer shrink-0 {page ===
							totalPages
								? 'text-slate-400 dark:text-zinc-600 cursor-not-allowed'
								: 'text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-zinc-800'}"
							disabled={page === totalPages}
							onclick={() => goToPage(page + 1)}
						>
							<span class="hidden sm:inline mr-1">{t('replay.list.next')}</span>
							<ChevronRight size={16} />
						</button>
					</div>
				{/if}
			{/if}
			<div class="flex justify-center mt-10 pb-6">
				<a
					href="https://www.youtube.com/@MyPage48"
					target="_blank"
					rel="noopener noreferrer"
					class="group flex items-center gap-1 text-[11px] text-slate-400 dark:text-zinc-600 hover:text-slate-600 dark:hover:text-zinc-400 transition-colors font-medium"
				>
					<span>
						{t('replay.list.originalSource')}
						MyPage48
					</span>
					<ExternalLink
						size={12}
						class="opacity-0 -translate-x-2 transition-all duration-300 group-hover:opacity-100 group-hover:translate-x-0"
					/>
				</a>
			</div>
		</div>
	</div>
</div>

<style>
	:global(.hide-scrollbar)::-webkit-scrollbar {
		display: none;
	}
</style>
