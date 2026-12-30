<script lang="ts">
	import { isImmersive } from '$lib/stores';
	import {
		X,
		ArrowLeft,
		Tv,
		LayoutGrid,
		Globe,
		History,
		Image as ImageIcon,
		RotateCcw,
		ChevronRight
	} from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { page } from '$app/stores';
	import { afterNavigate } from '$app/navigation';
	import NavPills from '$lib/components/navigation/NavPills.svelte';
	import { liveNavbarStore } from '$lib/stores/liveNavbar.svelte';
	import { fade, fly } from 'svelte/transition';
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicOut } from 'svelte/easing';
	import type { Snippet } from 'svelte';

	const [send, receive] = safeCrossfade({
		duration: 280,
		easing: cubicOut
	});

	const { t } = useTranslation();

	interface Props {
		children: Snippet;
		basePath: string;
		backPath: string;
	}

	let { children, basePath, backPath }: Props = $props();

	const isLiveRoom = $derived(
		!!($page.params.platform && $page.params.id) ||
			($page.url.pathname.includes('/replay/') && $page.params.id)
	);

	let isHistoryPage = $derived(
		$page.url.pathname.startsWith(`${basePath}/history`) &&
			$page.url.pathname !== `${basePath}/history` &&
			$page.url.pathname !== `${basePath}/history/watched`
	);

	const navItems = $derived([
		{
			label: t('nav.live'),
			mobileLabel: t('nav.live'),
			href: basePath,
			exact: true,
			icon: Tv
		},
		{
			label: t('nav.switchMultiview') || 'Multi-View',
			mobileLabel: t('nav.multiview') || 'Multi',
			href: `${basePath}/multiview`,
			exact: true,
			icon: LayoutGrid
		},
		{
			label: t('replay.nav') || 'Replay',
			mobileLabel: t('replay.nav') || 'Replay',
			href: `${basePath}/replay`,
			match: (path: string) => path.startsWith(`${basePath}/replay`),
			icon: RotateCcw
		},
		{
			label: t('nav.liveHistory') || 'Riwayat Live',
			mobileLabel: t('nav.history') || 'History',
			href: `${basePath}/history`,
			match: (path: string) =>
				path === `${basePath}/history` ||
				path.startsWith(`${basePath}/history/members`) ||
				path.startsWith(`${basePath}/history/live`),
			icon: Globe
		},
		{
			label: t('nav.watchHistory') || 'Riwayat Menonton',
			mobileLabel: t('nav.watched') || 'Watched',
			href: `${basePath}/history/watched`,
			match: (path: string) => path.startsWith(`${basePath}/history/watched`),
			icon: History
		},
		{
			label: t('nav.pcLive') || 'PC Live',
			mobileLabel: t('nav.pcLive') || 'PC Live',
			href: `${basePath}/pc`,
			activeHref: `${basePath}/pc`,
			exact: false,
			icon: ImageIcon
		}
	]);

	let isHistoryDrawerOpen = $state(false);

	const historyDrawerLinks = $derived([
		{
			label: t('nav.liveHistory') || 'Riwayat Live',
			href: `${basePath}/history`,
			match: (path: string) =>
				path === `${basePath}/history` ||
				path.startsWith(`${basePath}/history/members`) ||
				path.startsWith(`${basePath}/history/live`),
			icon: Globe
		},
		{
			label: t('nav.watchHistory') || 'Riwayat Menonton',
			href: `${basePath}/history/watched`,
			match: (path: string) => path.startsWith(`${basePath}/history/watched`),
			icon: History
		}
	]);

	type MobileNavItem =
		| { isDrawer: true; icon: typeof Globe; mobileLabel: string }
		| {
				isDrawer?: false;
				label: string;
				mobileLabel: string;
				href: string;
				exact?: boolean;
				match?: (path: string) => boolean;
				activeHref?: string;
				icon: typeof Globe;
		  };

	const mobileNavItems = $derived<MobileNavItem[]>([
		{
			label: t('nav.live'),
			mobileLabel: t('nav.live'),
			href: basePath,
			exact: true,
			icon: Tv
		},
		{
			label: t('nav.switchMultiview') || 'Multi-View',
			mobileLabel: t('nav.multiview') || 'Multi',
			href: `${basePath}/multiview`,
			exact: true,
			icon: LayoutGrid
		},
		{
			label: t('replay.nav') || 'Replay',
			mobileLabel: t('replay.nav') || 'Replay',
			href: `${basePath}/replay`,
			match: (path: string) => path.startsWith(`${basePath}/replay`),
			icon: RotateCcw
		},
		{ isDrawer: true, icon: Globe, mobileLabel: t('nav.history') || 'History' },
		{
			label: t('nav.pcLive') || 'PC Live',
			mobileLabel: t('nav.pcLive') || 'PC Live',
			href: `${basePath}/pc`,
			activeHref: `${basePath}/pc`,
			exact: false,
			icon: ImageIcon
		}
	]);

	function closeHistoryDrawer() {
		isHistoryDrawerOpen = false;
	}

	function toggleHistoryDrawer() {
		isHistoryDrawerOpen = !isHistoryDrawerOpen;
	}

	afterNavigate(() => {
		closeHistoryDrawer();
	});

	$effect(() => {
		isImmersive.set(true);
		document.body.style.overflow = 'hidden';
		return () => {
			isImmersive.set(false);
			document.body.style.overflow = '';
		};
	});
</script>

<div class="flex flex-col h-screen w-full relative overflow-hidden bg-slate-50 dark:bg-zinc-950">
	{#if !isLiveRoom}
		<!-- Soft mobile top edge fade -->
		<div
			class="md:hidden fixed top-0 left-0 right-0 h-20 ios-edge-fade-top pointer-events-none z-[9999]"
		></div>

		<!-- Main Live Navbar -->
		<div
			class="fixed top-0 left-0 right-0 w-full z-[10000] pointer-events-none md:pointer-events-auto md:border-b md:border-black/5 md:dark:border-white/5 md:bg-white/85 md:dark:bg-zinc-950/60 md:backdrop-blur-xl transition-all duration-300 ease-in-out"
		>
			<div
				class="max-w-7xl mx-auto w-full pt-[max(0.625rem,env(safe-area-inset-top))] pb-1.5 px-3.5 md:py-0 md:h-16 flex items-center justify-between gap-2 sm:px-6 lg:px-8"
			>
				<div class="flex-1 min-w-0">
					{#if isHistoryPage}
						<button
							onclick={() => history.back()}
							class="ios-liquid-glass-mobile-md pointer-events-auto h-11 pl-1.5 pr-3.5 rounded-full md:h-auto md:p-0 md:rounded-none flex items-center gap-2 sm:gap-3 text-slate-900 dark:text-white hover:text-red-600 transition-all active:scale-[0.97] md:active:scale-100 cursor-pointer inline-flex group"
						>
							<div
								class="w-8 h-8 flex items-center justify-center rounded-full bg-black/[0.05] dark:bg-white/[0.08] md:bg-white md:dark:bg-zinc-800 md:shadow-sm md:border md:border-gray-200 md:dark:border-zinc-700 group-hover:border-red-200 dark:group-hover:border-red-900 group-hover:shadow-md transition-all"
							>
								<ArrowLeft
									size={16}
									class="shrink-0 text-slate-700 dark:text-slate-200 md:text-slate-500 md:dark:text-slate-400 group-hover:text-red-600 dark:group-hover:text-red-500"
								/>
							</div>
							<span class="font-extrabold tracking-tight text-base md:text-lg whitespace-nowrap"
								>Oshi <span class="text-red-600 italic">Live</span></span
							>
						</button>
					{:else}
						<a
							href={backPath}
							class="ios-liquid-glass-mobile-md pointer-events-auto h-11 pl-1.5 pr-3.5 rounded-full md:h-auto md:p-0 md:rounded-none flex items-center gap-2 sm:gap-3 text-slate-900 dark:text-white hover:text-red-600 transition-all active:scale-[0.97] md:active:scale-100 cursor-pointer inline-flex group"
						>
							<div
								class="w-8 h-8 flex items-center justify-center rounded-full bg-black/[0.05] dark:bg-white/[0.08] md:bg-white md:dark:bg-zinc-800 md:shadow-sm md:border md:border-gray-200 md:dark:border-zinc-700 group-hover:border-red-200 dark:group-hover:border-red-900 group-hover:shadow-md transition-all"
							>
								<X
									size={16}
									class="shrink-0 text-slate-700 dark:text-slate-200 md:text-slate-500 md:dark:text-slate-400 group-hover:text-red-600 dark:group-hover:text-red-500"
								/>
							</div>
							<span class="font-extrabold tracking-tight text-base md:text-lg whitespace-nowrap"
								>Oshi <span class="text-red-600 italic">Live</span></span
							>
						</a>
					{/if}
				</div>

				<div class="hidden md:flex items-center justify-center">
					<NavPills
						items={navItems}
						currentPath={$page.url.pathname}
						className="bg-gray-100/50 dark:bg-zinc-900/50 border-gray-200 dark:border-zinc-800 shadow-sm shrink-0"
					>
						{#snippet item({ item, isActive })}
							{#if item.label === 'LIVE'}
								<span
									class="font-extrabold tracking-tight whitespace-nowrap normal-case text-[11px]"
									>{item.label}</span
								>
							{:else}
								<span>{item.label}</span>
							{/if}
							{#if item.showBadge}
								<span
									class="px-1.5 py-0.5 rounded-full {isActive
										? 'bg-white/20 text-white'
										: 'bg-slate-200 text-slate-600 dark:bg-zinc-700 dark:text-zinc-300'} font-black text-[9px]"
									>{item.badgeValue}</span
								>
							{/if}
						{/snippet}
					</NavPills>
				</div>

				<!-- Right: Page Specific Actions -->
				<div class="flex-1 flex justify-end items-center">
					{#if liveNavbarStore.rightSnippet}
						<div class="relative pointer-events-auto px-1.5 py-1 md:p-0 flex items-center">
							<div
								class="md:hidden absolute inset-0 ios-liquid-glass rounded-full pointer-events-none"
							></div>
							<div class="relative z-10 flex items-center">
								{@render liveNavbarStore.rightSnippet()}
							</div>
						</div>
					{/if}
				</div>
			</div>
		</div>
	{/if}

	<!-- Content Area -->
	<div class="flex-1 relative overflow-hidden {isLiveRoom ? 'pt-12 sm:pt-16' : 'pt-0 md:pt-16'}">
		{@render children()}
	</div>

	<!-- Mobile Specific Live Navbar (Bottom) - iOS 26/27 Liquid Glass -->
	{#if !isLiveRoom}
		<div
			class="md:hidden fixed bottom-0 left-0 right-0 h-24 ios-edge-fade-bottom pointer-events-none z-[10001]"
		></div>
		<nav
			class="md:hidden fixed bottom-0 left-0 right-0 z-[10002] px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pointer-events-none"
		>
			<div
				class="ios-liquid-glass pointer-events-auto flex h-[58px] items-center justify-between w-full max-w-[420px] mx-auto rounded-full p-1"
			>
				{#each mobileNavItems as item}
					{#if item.isDrawer}
						{@const isDrawerActive =
							isHistoryDrawerOpen || $page.url.pathname.startsWith('/live/history')}
						<button
							onclick={toggleHistoryDrawer}
							class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {isDrawerActive
								? 'text-red-600 dark:text-red-400'
								: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
						>
							{#if isDrawerActive}
								<span
									class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
									in:receive={{ key: 'live-mobile-tab-pill' }}
									out:send={{ key: 'live-mobile-tab-pill' }}
								></span>
							{/if}
							<Globe
								class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {isDrawerActive
									? 'scale-105'
									: ''}"
								strokeWidth={isDrawerActive ? 2.3 : 1.9}
							/>
							<span
								class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {isDrawerActive
									? 'font-bold'
									: 'font-medium'}"
							>
								{item.mobileLabel}
							</span>
						</button>
					{:else}
						{@const isActive =
							!isHistoryDrawerOpen &&
							(item.match
								? item.match($page.url.pathname)
								: item.exact
									? $page.url.pathname === (item.activeHref || item.href)
									: (item.activeHref || item.href) === '/'
										? $page.url.pathname === '/'
										: $page.url.pathname.startsWith(item.activeHref || item.href))}
						<a
							href={item.href}
							class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {isActive
								? 'text-red-600 dark:text-red-400'
								: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
						>
							{#if isActive}
								<span
									class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
									in:receive={{ key: 'live-mobile-tab-pill' }}
									out:send={{ key: 'live-mobile-tab-pill' }}
								></span>
							{/if}
							<item.icon
								class={`relative z-10 w-[20px] h-[20px] transition-transform duration-200 ${isActive ? 'scale-105' : ''}`}
								strokeWidth={isActive ? 2.3 : 1.9}
							/>
							<span
								class={`relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 ${isActive ? 'font-bold' : 'font-medium'}`}
							>
								{item.mobileLabel || item.label}
							</span>
						</a>
					{/if}
				{/each}
			</div>
		</nav>
	{/if}

	{#if !isLiveRoom && isHistoryDrawerOpen}
		<div
			role="presentation"
			class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[10000]"
			onclick={closeHistoryDrawer}
			onkeydown={() => {}}
			transition:fade={{ duration: 200 }}
		></div>
		<div
			class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[10001] overflow-hidden"
			transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
		>
			<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
			<div
				class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
			>
				<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
					{t('nav.history') || 'History'}
				</h3>
				<button
					onclick={closeHistoryDrawer}
					class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
				>
					<X size={16} class="text-gray-500 dark:text-zinc-300" />
				</button>
			</div>
			<div class="p-2.5 max-h-[calc(100dvh-14rem)] overflow-y-auto space-y-1">
				{#each historyDrawerLinks as link}
					{@const isActive = link.match($page.url.pathname)}
					<a
						href={link.href}
						onclick={closeHistoryDrawer}
						class="flex items-center gap-3.5 px-3 py-2.5 rounded-2xl transition-all active:scale-[0.98] {isActive
							? 'bg-red-500/10 dark:bg-red-500/15 text-red-600 dark:text-red-400 border border-red-500/15'
							: 'text-gray-800 dark:text-gray-100 hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}"
					>
						<div
							class="w-10 h-10 rounded-2xl flex items-center justify-center {isActive
								? 'bg-white dark:bg-zinc-800 shadow-xs'
								: 'bg-black/[0.04] dark:bg-white/[0.07]'} shrink-0"
						>
							<link.icon size={19} />
						</div>
						<span class="font-bold text-sm flex-1">{link.label}</span>
						<ChevronRight size={16} class="text-gray-400/70 shrink-0" />
					</a>
				{/each}
			</div>
		</div>
	{/if}
</div>
