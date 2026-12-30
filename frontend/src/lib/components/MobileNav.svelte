<script lang="ts">
	import { page } from '$app/stores';
	import { afterNavigate } from '$app/navigation';
	import { userProfile } from '$lib/stores';
	import {
		LayoutDashboard,
		LayoutGrid,
		Tv,
		ArrowUpDown,
		AudioLines,
		Plus,
		Image as ImageIcon,
		History,
		Menu,
		BookOpen,
		Trophy,
		ChevronRight,
		X,
		User,
		Crown,
		ShieldCheck,
		Upload
	} from 'lucide-svelte';
	import { theaterNavItems } from '$lib/constants/theaterNav';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicOut } from 'svelte/easing';
	import { fade, fly } from 'svelte/transition';

	const [send, receive] = safeCrossfade({
		duration: 280,
		easing: cubicOut
	});

	const { t } = useTranslation();
	let isMenuOpen = $state(false);
	let isTheaterMenuOpen = $state(false);
	let isAdminMenuOpen = $state(false);
	let isAppsMenuOpen = $state(false);

	let lastScrollY = $state(0);
	let isScrollingDown = $state(false);

	function handleScroll() {
		const currentScrollY = window.scrollY;
		if (currentScrollY > 60 && currentScrollY > lastScrollY) {
			isScrollingDown = true;
		} else {
			isScrollingDown = false;
		}
		lastScrollY = currentScrollY;
	}

	const secondaryLinks = [
		{ href: '/memories', icon: ImageIcon, label: 'nav.memories', color: 'text-pink-500' },
		{ href: '/top-2shot', icon: Crown, label: 'nav.top2shot', color: 'text-indigo-500' },
		{ href: '/journal', icon: BookOpen, label: 'nav.journal', color: 'text-green-500' },
		{ href: '/achievements', icon: Trophy, label: 'nav.achievements', color: 'text-amber-500' },
		{ href: '/history', icon: History, label: 'nav.history', color: 'text-red-500' },
		{ href: '/upload', icon: Upload, label: 'nav.newTicket', color: 'text-rose-500' }
	];

	const adminLinks = [
		{ href: '/profile', icon: User, label: 'nav.profile', color: 'text-zinc-500' },
		{
			href: '/admin',
			icon: ShieldCheck,
			label: 'nav.admin',
			color: 'text-indigo-500',
			exact: false
		}
	];

	function toggleMenu() {
		isMenuOpen = !isMenuOpen;
		if (isMenuOpen) {
			isAppsMenuOpen = false;
			isTheaterMenuOpen = false;
			isAdminMenuOpen = false;
		}
	}

	function toggleTheaterMenu() {
		isTheaterMenuOpen = !isTheaterMenuOpen;
		if (isTheaterMenuOpen) {
			isAppsMenuOpen = false;
			isMenuOpen = false;
			isAdminMenuOpen = false;
		}
	}

	function toggleAdminMenu() {
		isAdminMenuOpen = !isAdminMenuOpen;
		if (isAdminMenuOpen) {
			isAppsMenuOpen = false;
			isMenuOpen = false;
			isTheaterMenuOpen = false;
		}
	}

	function toggleAppsMenu() {
		isAppsMenuOpen = !isAppsMenuOpen;
		if (isAppsMenuOpen) {
			isMenuOpen = false;
			isTheaterMenuOpen = false;
			isAdminMenuOpen = false;
		}
	}

	function closeAllMenus() {
		isAppsMenuOpen = false;
		isMenuOpen = false;
		isTheaterMenuOpen = false;
		isAdminMenuOpen = false;
	}

	afterNavigate(() => {
		closeAllMenus();
	});

	let isRouteMore = $derived(
		secondaryLinks.some((link) => $page.url.pathname.startsWith(link.href))
	);
	let isRouteTheater = $derived($page.url.pathname.startsWith('/theater'));
	let anyDrawerOpen = $derived(
		isMenuOpen || isTheaterMenuOpen || isAdminMenuOpen || isAppsMenuOpen
	);

	let activeTab = $derived.by(() => {
		if (isTheaterMenuOpen) return 'theater';
		if (isMenuOpen) return 'journey';
		if (isAppsMenuOpen) return 'apps';
		if (isAdminMenuOpen) return 'admin';
		if ($page.url.pathname === '/') return 'home';
		if (isRouteTheater) return 'theater';
		if (isRouteMore) return 'journey';
		if (
			$page.url.pathname.startsWith('/page48') ||
			$page.url.pathname.startsWith('/sorter') ||
			$page.url.pathname.startsWith('/live')
		) {
			return 'apps';
		}
		if ($page.url.pathname.startsWith('/admin') || $page.url.pathname === '/profile') {
			return 'admin';
		}
		return '';
	});

	let showUploadIsland = $derived(!isScrollingDown && !anyDrawerOpen && $page.url.pathname === '/');

	let theaterIsActive = $derived((href: string, exact: boolean = false) => {
		const currentPath = $page.url.pathname;
		if (href === '/theater/events') {
			return (
				currentPath === href ||
				(currentPath.startsWith(href + '/') &&
					!currentPath.includes('/history') &&
					!currentPath.includes('/calendar'))
			);
		}
		if (href === '/theater') {
			const parts = currentPath.split('/').filter(Boolean);
			if (parts.length === 1 && parts[0] === 'theater') return true;
			if (parts.length === 2 && parts[0] === 'theater') {
				return !['members', 'news', 'events', 'live', 'sorter'].includes(parts[1]);
			}
			return false;
		}
		if (exact) {
			return currentPath === href;
		}
		return currentPath.startsWith(href);
	});
</script>

<svelte:window onscroll={handleScroll} />

<!-- Apps Floating Liquid Glass Sheet -->
{#if isAppsMenuOpen}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[60]"
		onclick={closeAllMenus}
		transition:fade={{ duration: 200 }}
	></div>

	<div
		class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[70] overflow-hidden"
		transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
	>
		<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
		<div
			class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
		>
			<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
				{t('nav.apps') || 'Apps'}
			</h3>
			<button
				class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center text-gray-500 dark:text-zinc-300 hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
				onclick={closeAllMenus}
				aria-label={t('common.close')}
			>
				<X class="w-4 h-4" />
			</button>
		</div>
		<div class="p-2.5 grid grid-cols-1 gap-1 max-h-[calc(100dvh-14rem)] overflow-y-auto">
			<a
				href="/page48"
				class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${$page.url.pathname.startsWith('/page48') ? 'bg-red-500/10 dark:bg-red-500/15 border border-red-500/15 shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
				onclick={closeAllMenus}
			>
				<div class="flex items-center gap-3">
					<div
						class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${$page.url.pathname.startsWith('/page48') ? 'bg-white dark:bg-zinc-800 shadow-xs text-red-500' : 'bg-black/[0.04] dark:bg-white/[0.07] text-red-500'} group-hover:scale-105`}
					>
						<span class="font-black text-[15px] italic leading-none">48</span>
					</div>
					<span
						class={`text-sm font-bold transition-colors ${$page.url.pathname.startsWith('/page48') ? 'text-red-600 dark:text-red-400' : 'text-gray-800 dark:text-gray-100'}`}
						>{t('nav.page48')}</span
					>
				</div>
				<ChevronRight
					class={`w-4 h-4 transition-all ${$page.url.pathname.startsWith('/page48') ? 'text-red-500 translate-x-0.5' : 'text-gray-400/70'}`}
				/>
			</a>
			<a
				href="/sorter"
				class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${$page.url.pathname.startsWith('/sorter') ? 'bg-rose-500/10 dark:bg-rose-500/15 border border-rose-500/15 shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
				onclick={closeAllMenus}
			>
				<div class="flex items-center gap-3">
					<div
						class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${$page.url.pathname.startsWith('/sorter') ? 'bg-white dark:bg-zinc-800 shadow-xs text-rose-500' : 'bg-black/[0.04] dark:bg-white/[0.07] text-rose-500'} group-hover:scale-105`}
					>
						<ArrowUpDown class="w-5 h-5" />
					</div>
					<span
						class={`text-sm font-bold transition-colors ${$page.url.pathname.startsWith('/sorter') ? 'text-rose-600 dark:text-rose-400' : 'text-gray-800 dark:text-gray-100'}`}
						>{t('nav.sorter') || 'Sorter'}</span
					>
				</div>
				<ChevronRight
					class={`w-4 h-4 transition-all ${$page.url.pathname.startsWith('/sorter') ? 'text-rose-500 translate-x-0.5' : 'text-gray-400/70'}`}
				/>
			</a>
			<a
				href="/live"
				class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${$page.url.pathname.startsWith('/live') ? 'bg-red-500/10 dark:bg-red-500/15 border border-red-500/15 shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
				onclick={closeAllMenus}
			>
				<div class="flex items-center gap-3">
					<div
						class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${$page.url.pathname.startsWith('/live') ? 'bg-white dark:bg-zinc-800 shadow-xs text-red-500' : 'bg-black/[0.04] dark:bg-white/[0.07] text-red-500'} group-hover:scale-105`}
					>
						<Tv class="w-5 h-5" />
					</div>
					<span
						class={`text-sm font-bold transition-colors ${$page.url.pathname.startsWith('/live') ? 'text-red-600 dark:text-red-400' : 'text-gray-800 dark:text-gray-100'}`}
						>{t('nav.live') || 'Live'}</span
					>
				</div>
				<ChevronRight
					class={`w-4 h-4 transition-all ${$page.url.pathname.startsWith('/live') ? 'text-red-500 translate-x-0.5' : 'text-gray-400/70'}`}
				/>
			</a>
		</div>
	</div>
{/if}

<!-- Journey Floating Liquid Glass Sheet -->
{#if isMenuOpen}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[60]"
		onclick={closeAllMenus}
		transition:fade={{ duration: 200 }}
	></div>

	<div
		class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[70] overflow-hidden"
		transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
	>
		<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
		<div
			class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
		>
			<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
				{t('nav.journey') || 'Journey'}
			</h3>
			<button
				class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center text-gray-500 dark:text-zinc-300 hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
				onclick={closeAllMenus}
				aria-label={t('common.close')}
			>
				<X class="w-4 h-4" />
			</button>
		</div>
		<div class="p-2.5 grid grid-cols-1 gap-1 max-h-[calc(100dvh-14rem)] overflow-y-auto">
			{#each secondaryLinks as link}
				{@const isActive = $page.url.pathname.startsWith(link.href)}
				<a
					href={link.href}
					class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${isActive ? 'bg-indigo-500/10 dark:bg-indigo-500/15 border border-indigo-500/15 shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
					onclick={closeAllMenus}
				>
					<div class="flex items-center gap-3">
						<div
							class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${isActive ? 'bg-white dark:bg-zinc-800 shadow-xs ' + link.color : 'bg-black/[0.04] dark:bg-white/[0.07] ' + link.color} group-hover:scale-105`}
						>
							<link.icon class="w-5 h-5" />
						</div>
						<span
							class={`text-sm font-bold transition-colors ${isActive ? 'text-indigo-600 dark:text-indigo-400' : 'text-gray-800 dark:text-gray-100'}`}
							>{t(link.label)}</span
						>
					</div>
					<ChevronRight
						class={`w-4 h-4 transition-all ${isActive ? 'text-indigo-500 translate-x-0.5' : 'text-gray-400/70'}`}
					/>
				</a>
			{/each}
		</div>
	</div>
{/if}

<!-- Theater Floating Liquid Glass Sheet -->
{#if isTheaterMenuOpen}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[60]"
		onclick={closeAllMenus}
		transition:fade={{ duration: 200 }}
	></div>

	<div
		class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[70] overflow-hidden"
		transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
	>
		<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
		<div
			class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
		>
			<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
				{t('nav.theater') || 'Theater'}
			</h3>
			<button
				class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center text-gray-500 dark:text-zinc-300 hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
				onclick={closeAllMenus}
				aria-label={t('common.close')}
			>
				<X class="w-4 h-4" />
			</button>
		</div>
		<div class="p-2.5 grid grid-cols-1 gap-1 max-h-[calc(100dvh-14rem)] overflow-y-auto relative">
			{#each theaterNavItems as link}
				{@const isActive = theaterIsActive(link.href, link.exact)}
				<a
					href={link.href}
					class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${isActive ? 'bg-purple-500/10 dark:bg-purple-500/15 border border-purple-500/15 shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
					onclick={closeAllMenus}
				>
					<div class="flex items-center gap-3">
						<div
							class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${isActive ? 'bg-white dark:bg-zinc-800 shadow-xs ' + link.color : 'bg-black/[0.04] dark:bg-white/[0.07] ' + link.color} group-hover:scale-105`}
						>
							<link.icon class="w-5 h-5" />
						</div>
						<span
							class={`text-sm font-bold transition-colors ${isActive ? 'text-purple-600 dark:text-purple-400' : 'text-gray-800 dark:text-gray-100'}`}
							>{t(link.labelKey) || link.labelDefault}</span
						>
					</div>
					<ChevronRight
						class={`w-4 h-4 transition-all ${isActive ? 'text-purple-500 translate-x-0.5' : 'text-gray-400/70'}`}
					/>
				</a>
			{/each}
		</div>
	</div>
{/if}

<!-- Admin Floating Liquid Glass Sheet -->
{#if isAdminMenuOpen}
	<!-- svelte-ignore a11y_click_events_have_key_events -->
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[60]"
		onclick={closeAllMenus}
		transition:fade={{ duration: 200 }}
	></div>

	<div
		class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[70] overflow-hidden"
		transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
	>
		<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
		<div
			class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
		>
			<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
				{t('nav.admin') || 'Admin'}
			</h3>
			<button
				class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center text-gray-500 dark:text-zinc-300 hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
				onclick={closeAllMenus}
				aria-label={t('common.close')}
			>
				<X class="w-4 h-4" />
			</button>
		</div>
		<div class="p-2.5 grid grid-cols-1 gap-1 max-h-[calc(100dvh-14rem)] overflow-y-auto">
			{#each adminLinks as link}
				{@const isActive = link.exact
					? $page.url.pathname === link.href
					: $page.url.pathname.startsWith(link.href)}
				<a
					href={link.href}
					class={`flex items-center justify-between p-2.5 rounded-2xl transition-all duration-200 active:scale-[0.98] group ${isActive ? 'bg-black/[0.06] dark:bg-white/[0.1] border border-black/[0.06] dark:border-white/[0.1] shadow-xs' : 'hover:bg-black/[0.04] dark:hover:bg-white/[0.06]'}`}
					onclick={closeAllMenus}
				>
					<div class="flex items-center gap-3">
						<div
							class={`w-10 h-10 rounded-2xl flex items-center justify-center transition-transform ${isActive ? 'bg-white dark:bg-zinc-800 shadow-xs ' + link.color : 'bg-black/[0.04] dark:bg-white/[0.07] ' + link.color} group-hover:scale-105`}
						>
							<link.icon class="w-5 h-5" />
						</div>
						<span
							class={`text-sm font-bold transition-colors ${isActive ? 'text-zinc-900 dark:text-white' : 'text-gray-800 dark:text-gray-100'}`}
							>{link.label.includes('.') ? t(link.label) : link.label}</span
						>
					</div>
					<ChevronRight
						class={`w-4 h-4 transition-all ${isActive ? 'text-zinc-700 dark:text-zinc-200 translate-x-0.5' : 'text-gray-400/70'}`}
					/>
				</a>
			{/each}
		</div>
	</div>
{/if}

<!-- Soft iOS bottom edge fade -->
<div
	class="md:hidden fixed bottom-0 left-0 right-0 h-24 ios-edge-fade-bottom pointer-events-none z-[79]"
></div>

<!-- iOS 26/27 Floating Liquid Glass Tab Bar -->
<nav
	class="md:hidden fixed bottom-0 left-0 right-0 z-[80] px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pointer-events-none"
>
	<div
		class="relative flex items-center justify-center max-w-[420px] mx-auto transition-all duration-300 ease-out {isScrollingDown &&
		!anyDrawerOpen
			? 'scale-[0.98] translate-y-0.5'
			: 'scale-100 translate-y-0'}"
	>
		<!-- Centered Floating Action Button (FAB) above the glass tab bar -->
		<div
			class="absolute left-1/2 -translate-x-1/2 -top-[3.75rem] flex justify-center transition-all duration-300 ease-out z-10 {showUploadIsland
				? 'translate-y-0 opacity-100 scale-100 pointer-events-auto'
				: 'translate-y-16 opacity-0 scale-50 pointer-events-none'}"
		>
			<a
				href="/upload"
				aria-label={t('nav.newTicket')}
				title={t('nav.newTicket')}
				tabindex={showUploadIsland ? 0 : -1}
				class="flex items-center justify-center w-12 h-12 rounded-full ios-liquid-btn-accent text-white transition-transform duration-200 active:scale-90 hover:scale-105"
			>
				<Plus class="w-6 h-6" strokeWidth={2.5} />
			</a>
		</div>

		<!-- Primary Floating Liquid Glass Tab Capsule -->
		<div
			class="ios-liquid-glass pointer-events-auto w-full h-[58px] rounded-full p-1 flex items-center justify-between transition-all duration-300"
		>
			<a
				href="/"
				class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
				'home'
					? 'text-red-600 dark:text-red-400'
					: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
			>
				{#if activeTab === 'home'}
					<span
						class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
						in:receive={{ key: 'mobile-tab-active-pill' }}
						out:send={{ key: 'mobile-tab-active-pill' }}
					></span>
				{/if}
				<LayoutDashboard
					class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
					'home'
						? 'scale-105'
						: ''}"
					strokeWidth={activeTab === 'home' ? 2.3 : 1.9}
				/>
				<span
					class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
					'home'
						? 'font-bold'
						: 'font-medium'}"
				>
					{t('nav.home')}
				</span>
			</a>

			<button
				onclick={toggleTheaterMenu}
				class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
				'theater'
					? 'text-purple-600 dark:text-purple-400'
					: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
			>
				{#if activeTab === 'theater'}
					<span
						class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
						in:receive={{ key: 'mobile-tab-active-pill' }}
						out:send={{ key: 'mobile-tab-active-pill' }}
					></span>
				{/if}
				<AudioLines
					class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
					'theater'
						? 'scale-105'
						: ''}"
					strokeWidth={activeTab === 'theater' ? 2.3 : 1.9}
				/>
				<span
					class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
					'theater'
						? 'font-bold'
						: 'font-medium'}"
				>
					{t('nav.theater')}
				</span>
			</button>

			<button
				onclick={toggleMenu}
				class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
				'journey'
					? 'text-indigo-600 dark:text-indigo-400'
					: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
			>
				{#if activeTab === 'journey'}
					<span
						class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
						in:receive={{ key: 'mobile-tab-active-pill' }}
						out:send={{ key: 'mobile-tab-active-pill' }}
					></span>
				{/if}
				<Menu
					class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
					'journey'
						? 'scale-105'
						: ''}"
					strokeWidth={activeTab === 'journey' ? 2.3 : 1.9}
				/>
				<span
					class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
					'journey'
						? 'font-bold'
						: 'font-medium'}"
				>
					{t('nav.journey') || 'Journey'}
				</span>
			</button>

			<button
				onclick={toggleAppsMenu}
				class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
				'apps'
					? 'text-cyan-600 dark:text-cyan-400'
					: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
			>
				{#if activeTab === 'apps'}
					<span
						class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
						in:receive={{ key: 'mobile-tab-active-pill' }}
						out:send={{ key: 'mobile-tab-active-pill' }}
					></span>
				{/if}
				<LayoutGrid
					class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
					'apps'
						? 'scale-105'
						: ''}"
					strokeWidth={activeTab === 'apps' ? 2.3 : 1.9}
				/>
				<span
					class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
					'apps'
						? 'font-bold'
						: 'font-medium'}"
				>
					{t('nav.apps') || 'Apps'}
				</span>
			</button>

			{#if userProfile.data?.isAdmin}
				<button
					onclick={toggleAdminMenu}
					class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
					'admin'
						? 'text-zinc-900 dark:text-white'
						: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
				>
					{#if activeTab === 'admin'}
						<span
							class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
							in:receive={{ key: 'mobile-tab-active-pill' }}
							out:send={{ key: 'mobile-tab-active-pill' }}
						></span>
					{/if}
					<User
						class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
						'admin'
							? 'scale-105'
							: ''}"
						strokeWidth={activeTab === 'admin' ? 2.3 : 1.9}
					/>
					<span
						class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
						'admin'
							? 'font-bold'
							: 'font-medium'}"
					>
						{t('nav.admin') || 'Admin'}
					</span>
				</button>
			{:else}
				<a
					href="/profile"
					class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {activeTab ===
					'admin'
						? 'text-zinc-900 dark:text-white'
						: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
				>
					{#if activeTab === 'admin'}
						<span
							class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
							in:receive={{ key: 'mobile-tab-active-pill' }}
							out:send={{ key: 'mobile-tab-active-pill' }}
						></span>
					{/if}
					<User
						class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {activeTab ===
						'admin'
							? 'scale-105'
							: ''}"
						strokeWidth={activeTab === 'admin' ? 2.3 : 1.9}
					/>
					<span
						class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {activeTab ===
						'admin'
							? 'font-bold'
							: 'font-medium'}"
					>
						{t('nav.profile') || 'Profile'}
					</span>
				</a>
			{/if}
		</div>
	</div>
</nav>
