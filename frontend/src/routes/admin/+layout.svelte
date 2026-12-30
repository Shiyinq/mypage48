<script lang="ts">
	import { browser } from '$app/environment';
	import { page } from '$app/stores';
	import { userProfile, isInitialDataLoaded, isImmersive } from '$lib/stores';
	import NotFound from '$lib/components/NotFound.svelte';
	import {
		ShieldCheck,
		Users,
		Music,
		UserCheck,
		MessageSquare,
		Settings,
		X,
		Flag,
		ChevronRight,
		Menu
	} from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { goto, afterNavigate } from '$app/navigation';
	import NavPills from '$lib/components/navigation/NavPills.svelte';
	import AppBackground from '$lib/components/common/AppBackground.svelte';
	import { fade, fly } from 'svelte/transition';
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicOut } from 'svelte/easing';
	import type { UserWithProfileStats } from '$lib/types';
	import type { ComponentType } from 'svelte';

	const [send, receive] = safeCrossfade({
		duration: 280,
		easing: cubicOut
	});
	interface Props {
		children?: import('svelte').Snippet;
	}

	let { children }: Props = $props();

	const { t } = useTranslation();

	// State: 'loading' | 'authorized' | 'unauthorized'
	let authState: 'loading' | 'authorized' | 'unauthorized' = $state('loading');

	function handleAuthCheck(
		isBrowser: boolean,
		loaded: boolean,
		profile: { data: UserWithProfileStats | null; error: string | null }
	) {
		if (!isBrowser) return;

		// If finished loading, we can check permissions
		if (loaded) {
			const profileData = profile.data;
			if (profileData?.isAdmin) {
				authState = 'authorized';
			} else {
				// If loaded and not admin -> unauthorized
				// But maybe we want to redirect?
				// Constructive approach: redirect to home if not admin
				goto('/');
			}
		}
	}

	// Watch for auth/profile changes
	$effect(() => {
		handleAuthCheck(browser, isInitialDataLoaded.value, {
			data: userProfile.data,
			error: userProfile.error
		});
	});
	// Navigation tabs
	let tabs = $derived([
		{
			href: '/admin',
			label: t('admin.dashboard.tabs.dashboard'),
			icon: ShieldCheck,
			exact: true,
			activeClass: 'bg-indigo-500 shadow-indigo-500/20'
		},
		{
			href: '/admin/users',
			label: t('admin.dashboard.tabs.users'),
			icon: UserCheck,
			exact: true,
			activeClass: 'bg-red-500 shadow-red-500/20'
		},
		{
			href: '/admin/members',
			label: t('admin.dashboard.tabs.members'),
			icon: Users,
			activeClass: 'bg-pink-500 shadow-pink-500/20'
		},
		{
			href: '/admin/setlists',
			label: t('admin.dashboard.tabs.setlists'),
			icon: Music,
			activeClass: 'bg-purple-500 shadow-purple-500/20'
		},
		{
			href: '/admin/feedback',
			label: t('admin.dashboard.tabs.feedback'),
			icon: MessageSquare,
			activeClass: 'bg-cyan-500 shadow-cyan-500/20'
		},
		{
			href: '/admin/reports',
			label: t('admin.dashboard.tabs.reports'),
			icon: Flag,
			activeClass: 'bg-rose-500 shadow-rose-500/20'
		},
		{
			href: '/admin/settings',
			label: t('admin.dashboard.tabs.settings'),
			icon: Settings,
			activeClass: 'bg-slate-500 shadow-slate-500/20'
		}
	]);

	type MobileNavItem =
		| { isDrawer: true; icon: ComponentType; mobileLabel: string }
		| {
				isDrawer?: false;
				href: string;
				label: string;
				icon: ComponentType;
				exact?: boolean;
		  };

	let mobileNavItems = $derived<MobileNavItem[]>([
		{
			href: '/admin',
			label: t('admin.dashboard.tabs.dashboard'),
			icon: ShieldCheck,
			exact: true
		},
		{
			href: '/admin/users',
			label: t('admin.dashboard.tabs.users'),
			icon: UserCheck,
			exact: true
		},
		{
			href: '/admin/members',
			label: t('admin.dashboard.tabs.members'),
			icon: Users
		},
		{
			href: '/admin/setlists',
			label: t('admin.dashboard.tabs.setlists'),
			icon: Music
		},
		{ isDrawer: true, icon: Menu, mobileLabel: t('admin.dashboard.tabs.more') || 'Lainnya' }
	]);

	const moreDrawerLinks = $derived<
		{ href: string; label: string; icon: ComponentType; exact?: boolean }[]
	>([
		{
			href: '/admin/reports',
			label: t('admin.dashboard.tabs.reports'),
			icon: Flag
		},
		{
			href: '/admin/feedback',
			label: t('admin.dashboard.tabs.feedback'),
			icon: MessageSquare
		},
		{
			href: '/admin/settings',
			label: t('admin.dashboard.tabs.settings'),
			icon: Settings
		}
	]);

	let currentPath = $derived($page.url.pathname);

	let isMoreDrawerOpen = $state(false);

	function closeMoreDrawer() {
		isMoreDrawerOpen = false;
	}

	function toggleMoreDrawer() {
		isMoreDrawerOpen = !isMoreDrawerOpen;
	}

	afterNavigate(() => {
		closeMoreDrawer();
	});

	$effect(() => {
		isImmersive.set(true);
		return () => {
			isImmersive.set(false);
		};
	});
</script>

<svelte:head>
	<title>{authState === 'authorized' ? t('admin.dashboard.title') : 'Page'} | MyPage48</title>
</svelte:head>

{#if authState === 'authorized'}
	<div class="flex flex-col min-h-screen w-full relative bg-slate-50 dark:bg-zinc-950">
		<AppBackground hideDecorationsOnMobile={true} />
		<!-- Soft mobile top edge fade -->
		<div
			class="md:hidden fixed top-0 left-0 right-0 h-20 ios-edge-fade-top pointer-events-none z-[99]"
		></div>

		<!-- Main Admin Navbar -->
		<div
			class="fixed top-0 left-0 right-0 w-full z-[100] pointer-events-none md:pointer-events-auto md:border-b md:border-black/5 md:dark:border-white/5 md:bg-white/85 md:dark:bg-zinc-950/60 md:backdrop-blur-xl transition-all duration-300 ease-in-out"
		>
			<div
				class="max-w-7xl mx-auto w-full pt-[max(0.625rem,env(safe-area-inset-top))] pb-1.5 px-3.5 md:py-0 md:h-16 flex items-center justify-between gap-2 sm:px-6 lg:px-8"
			>
				<div class="flex-1 min-w-0">
					<a
						href="/"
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
							>Dashboard <span class="text-red-600 italic">Admin</span></span
						>
					</a>
				</div>

				<div class="hidden md:flex items-center justify-center">
					<NavPills
						items={tabs}
						{currentPath}
						className="bg-gray-100/50 dark:bg-zinc-900/50 border-gray-200 dark:border-zinc-800 shadow-sm shrink-0"
					>
						{#snippet item({ item })}
							<div>
								<div class="flex items-center justify-center px-0.5">
									<span>{item.label}</span>
								</div>
							</div>
						{/snippet}
					</NavPills>
				</div>

				<!-- Right: Page Specific Actions -->
				<div class="flex-1 flex justify-end items-center">
					<!-- Optional right section -->
				</div>
			</div>
		</div>

		<!-- Content Area -->
		<div class="flex-1 relative pt-[4.25rem] md:pt-16 pb-24 md:pb-8">
			<div class="max-w-7xl mx-auto">
				<div class="mt-4 sm:mt-8 px-4">
					{@render children?.()}
				</div>
			</div>
		</div>

		<!-- Mobile Specific Admin Navbar (Bottom) - iOS 26/27 Liquid Glass -->
		<div
			class="md:hidden fixed bottom-0 left-0 right-0 h-24 ios-edge-fade-bottom pointer-events-none z-[101]"
		></div>
		<nav
			class="md:hidden fixed bottom-0 left-0 right-0 z-[102] px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pointer-events-none"
		>
			<div
				class="ios-liquid-glass pointer-events-auto flex h-[58px] items-center justify-between w-full max-w-[420px] mx-auto rounded-full p-1"
			>
				{#each mobileNavItems as item}
					{#if item.isDrawer}
						{@const isMoreActive =
							isMoreDrawerOpen ||
							moreDrawerLinks.some((link) =>
								link.exact ? currentPath === link.href : currentPath.startsWith(link.href)
							)}
						<button
							onclick={toggleMoreDrawer}
							class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {isMoreActive
								? 'text-red-600 dark:text-red-400'
								: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
						>
							{#if isMoreActive}
								<span
									class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
									in:receive={{ key: 'admin-mobile-tab-pill' }}
									out:send={{ key: 'admin-mobile-tab-pill' }}
								></span>
							{/if}
							<item.icon
								class="relative z-10 w-[20px] h-[20px] transition-transform duration-200 {isMoreActive
									? 'scale-105'
									: ''}"
								strokeWidth={isMoreActive ? 2.3 : 1.9}
							/>
							<span
								class="relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 {isMoreActive
									? 'font-bold'
									: 'font-medium'}"
							>
								{item.mobileLabel}
							</span>
						</button>
					{:else}
						{@const isActive =
							!isMoreDrawerOpen &&
							(item.exact ? currentPath === item.href : currentPath.startsWith(item.href))}
						<a
							href={item.href}
							class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {isActive
								? 'text-red-600 dark:text-red-400'
								: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
						>
							{#if isActive}
								<span
									class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
									in:receive={{ key: 'admin-mobile-tab-pill' }}
									out:send={{ key: 'admin-mobile-tab-pill' }}
								></span>
							{/if}
							<item.icon
								class={`relative z-10 w-[20px] h-[20px] transition-transform duration-200 ${isActive ? 'scale-105' : ''}`}
								strokeWidth={isActive ? 2.3 : 1.9}
							/>
							<span
								class={`relative z-10 text-[9.5px] leading-none tracking-tight truncate max-w-full px-0.5 ${isActive ? 'font-bold' : 'font-medium'}`}
							>
								{item.label}
							</span>
						</a>
					{/if}
				{/each}
			</div>
		</nav>

		{#if isMoreDrawerOpen}
			<div
				role="presentation"
				class="md:hidden fixed inset-0 bg-black/30 backdrop-blur-xs z-[100]"
				onclick={closeMoreDrawer}
				onkeydown={() => {}}
				transition:fade={{ duration: 200 }}
			></div>
			<div
				class="md:hidden fixed bottom-[calc(5rem+env(safe-area-inset-bottom))] left-3 right-3 max-w-[420px] mx-auto ios-liquid-sheet rounded-[28px] z-[101] overflow-hidden"
				transition:fly={{ y: 24, duration: 240, easing: cubicOut }}
			>
				<div class="w-9 h-1 rounded-full bg-black/15 dark:bg-white/20 mx-auto mt-2.5"></div>
				<div
					class="px-5 pt-2.5 pb-3.5 flex items-center justify-between border-b border-black/[0.06] dark:border-white/[0.08]"
				>
					<h3 class="text-base font-bold tracking-tight text-gray-900 dark:text-white">
						{t('admin.dashboard.tabs.more') || 'Lainnya'}
					</h3>
					<button
						onclick={closeMoreDrawer}
						class="w-8 h-8 rounded-full bg-black/[0.05] dark:bg-white/[0.08] flex items-center justify-center hover:bg-black/10 dark:hover:bg-white/15 transition-colors cursor-pointer"
					>
						<X size={16} class="text-gray-500 dark:text-zinc-300" />
					</button>
				</div>
				<div class="p-2.5 max-h-[calc(100dvh-14rem)] overflow-y-auto space-y-1">
					{#each moreDrawerLinks as link}
						{@const isActive = link.exact
							? currentPath === link.href
							: currentPath.startsWith(link.href)}
						<a
							href={link.href}
							onclick={closeMoreDrawer}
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
{:else if authState === 'unauthorized'}
	<!-- Show 404 page for unauthorized users - no skeleton shown -->
	<NotFound />
{:else}
	<!-- Loading - render nothing until auth check completes -->
{/if}
