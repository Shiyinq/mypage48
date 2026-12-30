<script lang="ts">
	import { isImmersive } from '$lib/stores';
	import {
		ArrowLeft,
		Bell,
		Home,
		User,
		TrendingUp,
		Plus,
		Users,
		Image as ImageIcon,
		Video,
		X,
		ShieldAlert
	} from 'lucide-svelte';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import NavPills from '$lib/components/navigation/NavPills.svelte';
	import PostComposerModal from '$lib/components/page48/PostComposerModal.svelte';
	import type { ComponentType, Snippet } from 'svelte';
	import AppBackground from '$lib/components/common/AppBackground.svelte';
	import {
		page48NavbarStore,
		page48UnreadStore,
		refreshPage48Unread
	} from '$lib/stores/page48.svelte';
	import { userProfile } from '$lib/stores/profile.svelte';
	import { isAuthenticated } from '$lib/stores/authStatus.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { formatDate } from '$lib/i18n';
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicOut } from 'svelte/easing';

	const [send, receive] = safeCrossfade({
		duration: 280,
		easing: cubicOut
	});

	const { t } = useTranslation();

	interface Props {
		children: Snippet;
		basePath: string;
	}

	let { children, basePath }: Props = $props();

	let composerOpen = $state(false);

	let profileHref = $derived(
		isAuthenticated.value && userProfile.data?.username
			? `/page48/u/${userProfile.data.username}`
			: '/login'
	);
	let profileAvatar = $derived(
		userProfile.data?.profilePicture_small || userProfile.data?.profilePicture || null
	);
	/** A Page48-banned viewer is read-only: no composer, no interactions. */
	let isBanned = $derived(!!userProfile.data?.isBanned);
	// Human-readable ban window shown in the notice.
	let bannedPeriod = $derived(
		userProfile.data?.bannedUntil
			? t('page48.banned.temporary', {
					date: formatDate(userProfile.data.bannedUntil, {
						year: 'numeric',
						month: 'short',
						day: 'numeric'
					})
				})
			: t('page48.banned.permanent')
	);

	interface NavItem {
		label: string;
		mobileLabel: string;
		href: string;
		exact: boolean;
		icon: ComponentType;
		mobileOnly?: boolean;
	}

	const navItems = $derived.by((): NavItem[] => {
		return [
			{
				label: t('page48.nav.home'),
				mobileLabel: t('page48.nav.home'),
				href: basePath,
				exact: true,
				icon: Home
			},
			{
				label: t('page48.nav.photos'),
				mobileLabel: t('page48.nav.photos'),
				href: `${basePath}/photos`,
				exact: false,
				icon: ImageIcon
			},
			{
				label: t('page48.nav.videos'),
				mobileLabel: t('page48.nav.videos'),
				href: `${basePath}/videos`,
				exact: false,
				icon: Video
			},
			{
				label: t('page48.nav.following'),
				mobileLabel: t('page48.nav.following'),
				href: `${basePath}/following`,
				exact: false,
				icon: Users
			},
			{
				label: t('page48.nav.trending'),
				mobileLabel: t('page48.nav.trending'),
				href: `${basePath}/trending`,
				exact: false,
				icon: TrendingUp,
				mobileOnly: true
			}
		];
	});

	// Desktop shows the sidebars instead, so only mobile-specific menus are added there.
	const desktopNavItems = $derived(navItems.filter((item) => !item.mobileOnly));

	$effect(() => {
		isImmersive.set(true);
		return () => {
			isImmersive.set(false);
		};
	});

	function refreshUnread() {
		if (isAuthenticated.value) void refreshPage48Unread();
	}

	// There are no push notifications, so the badge is refreshed on every
	// navigation and whenever the tab regains focus.
	$effect(() => {
		void $page.url.pathname;
		refreshUnread();
	});

	const isBackIcon = $derived(
		page48NavbarStore.pageType === 'post-detail' ||
			page48NavbarStore.pageType === 'user-profile' ||
			page48NavbarStore.pageType === 'trending' ||
			page48NavbarStore.pageType === 'notifications' ||
			page48NavbarStore.pageType === 'search'
	);

	// Immersive video mode: hide the top navbar on mobile so the clip fills the screen.
	let isVideoMode = $derived($page.url.pathname.startsWith('/page48/videos'));

	function handleBackClick(e: MouseEvent) {
		if (isBackIcon) {
			e.preventDefault();
			window.history.back();
		} else {
			goto('/');
		}
	}

	/**
	 * Pages whose feed restores its own scroll position. Those links must not let
	 * SvelteKit scroll the new page back to the top; the page restores the saved
	 * offset itself once it has rendered. Returns true when it handled the
	 * navigation (so the caller can prevent the default).
	 */
	function guardFeedNav(href: string | null | undefined, event: MouseEvent): boolean {
		if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey)
			return false;
		const restores = [
			basePath,
			`${basePath}/following`,
			`${basePath}/photos`,
			`${basePath}/videos`
		];
		if (!href || !restores.includes(href)) return false;
		void goto(href, { noScroll: true });
		return true;
	}
</script>

<svelte:window onfocus={refreshUnread} />

<div
	class="flex flex-col min-h-screen w-full relative bg-white sm:bg-[#f0f2f5] dark:bg-zinc-950 transition-colors"
>
	<div class="hidden sm:block">
		<AppBackground hideDecorationsOnMobile={true} />
	</div>

	<!-- Soft mobile/tablet top edge fade -->
	{#if !isVideoMode}
		<div
			class="xl:hidden fixed top-0 left-0 right-0 h-20 bg-gradient-to-b from-white/85 via-white/35 to-transparent dark:from-zinc-950/85 dark:via-zinc-950/35 sm:from-[#f0f2f5]/85 sm:via-[#f0f2f5]/35 sm:dark:from-zinc-950/85 sm:dark:via-zinc-950/35 pointer-events-none z-[49]"
		></div>
	{/if}

	<!-- Main Page48 Navbar (hidden on mobile in immersive video mode) -->
	<div
		class={`fixed top-0 left-0 right-0 w-full z-[50] pointer-events-none xl:pointer-events-auto xl:border-b xl:border-black/5 xl:dark:border-white/5 xl:bg-white/85 xl:dark:bg-zinc-950/60 xl:backdrop-blur-xl ${isVideoMode ? 'hidden xl:block' : ''}`}
	>
		<div
			class="max-w-7xl mx-auto w-full pt-[max(0.625rem,env(safe-area-inset-top))] pb-1.5 px-3.5 xl:py-0 xl:h-16 flex items-center justify-between gap-2 sm:px-6 lg:px-8"
		>
			<div class="flex-1 min-w-0">
				<a
					href="/"
					onclick={handleBackClick}
					class="ios-liquid-glass-mobile-xl pointer-events-auto h-11 pl-1.5 pr-3.5 rounded-full xl:h-auto xl:p-0 xl:rounded-none flex items-center gap-2 sm:gap-3 text-slate-900 dark:text-white hover:text-red-600 transition-all active:scale-[0.97] xl:active:scale-100 cursor-pointer inline-flex group"
				>
					<div
						class="w-8 h-8 flex items-center justify-center rounded-full bg-black/[0.05] dark:bg-white/[0.08] xl:bg-white xl:dark:bg-zinc-900 xl:shadow-sm xl:border xl:border-gray-200 xl:dark:border-zinc-800 group-hover:border-red-200 dark:group-hover:border-red-900/50 group-hover:shadow-md transition-all"
					>
						{#if isBackIcon}
							<ArrowLeft
								size={16}
								class="shrink-0 text-slate-700 dark:text-slate-200 xl:text-slate-500 xl:dark:text-slate-400 group-hover:text-red-600 dark:group-hover:text-red-600"
							/>
						{:else}
							<X
								size={16}
								class="shrink-0 text-slate-700 dark:text-slate-200 xl:text-slate-500 xl:dark:text-slate-400 group-hover:text-red-600 dark:group-hover:text-red-600"
							/>
						{/if}
					</div>
					<span
						class="font-extrabold tracking-tight text-base xl:text-lg whitespace-nowrap inline-block"
						>Page<span class="text-red-600 italic">48</span></span
					>
				</a>
			</div>

			<div class="hidden xl:flex items-center justify-center">
				<NavPills
					items={desktopNavItems}
					currentPath={$page.url.pathname}
					onNavigate={guardFeedNav}
					className="bg-white/50 dark:bg-zinc-900/50 border-gray-200 dark:border-zinc-800 shadow-sm shrink-0"
				/>
			</div>

			<div class="flex-1 flex justify-end items-center">
				<div
					class="ios-liquid-glass-mobile-xl pointer-events-auto h-11 p-1 rounded-full xl:h-auto xl:p-0 xl:rounded-none flex items-center gap-1.5 xl:gap-2"
				>
					{#if isAuthenticated.value && !isBanned}
						<!-- New post -->
						<button
							onclick={() => (composerOpen = true)}
							aria-label={t('page48.composer.submit')}
							title={t('page48.composer.newPost')}
							class="h-9 px-3.5 rounded-full flex items-center gap-1.5 bg-red-600 hover:bg-red-700 text-white text-[12px] xl:text-[13px] font-bold shadow-sm transition-all active:scale-95 shrink-0 cursor-pointer"
						>
							<Plus size={16} />
							{t('page48.composer.submit')}
						</button>
					{/if}

					{#if isAuthenticated.value}
						<a
							href={`${basePath}/notifications`}
							aria-label={t('page48.notifications.title')}
							title={t('page48.notifications.title')}
							class="relative w-9 h-9 rounded-full flex items-center justify-center text-zinc-700 dark:text-zinc-200 xl:text-zinc-600 xl:dark:text-zinc-400 hover:bg-black/[0.06] dark:hover:bg-white/[0.1] xl:hover:bg-zinc-100 xl:dark:hover:bg-zinc-800 transition-colors shrink-0"
						>
							<Bell size={18} />
							{#if page48UnreadStore.total > 0}
								<span
									class="absolute -top-0.5 -right-0.5 min-w-[18px] h-[18px] px-1 rounded-full bg-red-600 text-white text-[10px] font-bold flex items-center justify-center"
								>
									{page48UnreadStore.total > 99 ? '99+' : page48UnreadStore.total}
								</span>
							{/if}
						</a>
					{/if}

					<!-- Profile / account -->
					<a
						href={profileHref}
						aria-label={t('page48.aria.profile')}
						class="w-9 h-9 rounded-full overflow-hidden bg-zinc-100 dark:bg-zinc-800 flex items-center justify-center hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors shrink-0 ring-2 ring-white/80 dark:ring-zinc-900/80 shadow-sm"
					>
						{#if isAuthenticated.value && profileAvatar}
							<img
								src={profileAvatar}
								alt={t('page48.aria.profile')}
								class="w-full h-full object-cover"
								onerror={(e) => {
									(e.target as HTMLImageElement).src =
										`https://ui-avatars.com/api/?name=${encodeURIComponent(userProfile.data?.name || '')}&background=fca5a5&color=fff`;
								}}
							/>
						{:else}
							<User size={18} class="text-zinc-600 dark:text-zinc-400" />
						{/if}
					</a>
				</div>
			</div>
		</div>
	</div>

	<!-- Content Area -->
	<div
		class={`flex-1 relative w-full ${isVideoMode ? 'pt-0 xl:pt-16 pb-0' : 'pt-[4.25rem] xl:pt-16 pb-24 xl:pb-0'}`}
	>
		{#if isBanned}
			<div class="relative z-[45] mx-auto my-4 w-full max-w-[652px] px-4">
				<div
					class="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-amber-800 dark:border-amber-900/40 dark:bg-amber-900/20 dark:text-amber-300"
				>
					<ShieldAlert size={18} class="mt-0.5 shrink-0" />
					<div>
						<p class="text-sm font-bold">{t('page48.banned.title')}</p>
						<p class="text-[13px] font-semibold opacity-90">{bannedPeriod}</p>
						<p class="text-[13px] opacity-90">{t('page48.banned.notice')}</p>
					</div>
				</div>
			</div>
		{/if}
		{@render children()}
	</div>

	<!-- Mobile/tablet bottom navbar (desktop shows pills + sidebars) - iOS 26/27 Liquid Glass -->
	{#if !isVideoMode}
		<div
			class="xl:hidden fixed bottom-0 left-0 right-0 h-24 bg-gradient-to-t from-white/88 via-white/40 to-transparent dark:from-zinc-950/88 dark:via-zinc-950/40 sm:from-[#f0f2f5]/85 sm:via-[#f0f2f5]/35 sm:dark:from-zinc-950/85 sm:dark:via-zinc-950/35 pointer-events-none z-[49]"
		></div>
	{/if}
	<nav
		class="xl:hidden fixed bottom-0 left-0 right-0 z-[50] px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pointer-events-none"
	>
		<div
			class="ios-liquid-glass pointer-events-auto flex h-[58px] items-center justify-between w-full max-w-[420px] mx-auto rounded-full p-1"
		>
			{#each navItems as item}
				{@const isActive = item.exact
					? $page.url.pathname === item.href
					: $page.url.pathname.startsWith(item.href)}
				<a
					href={item.href}
					onclick={(event) => {
						if (guardFeedNav(item.href, event)) event.preventDefault();
					}}
					class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-0.5 active:scale-90 transition-all duration-200 cursor-pointer {isActive
						? 'text-red-600 dark:text-red-400'
						: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
				>
					{#if isActive}
						<span
							class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
							in:receive={{ key: 'page48-mobile-tab-pill' }}
							out:send={{ key: 'page48-mobile-tab-pill' }}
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
			{/each}
		</div>
	</nav>

	{#if composerOpen}
		<PostComposerModal onClose={() => (composerOpen = false)} />
	{/if}
</div>
