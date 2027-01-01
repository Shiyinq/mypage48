<script lang="ts">
	import { isImmersive } from '$lib/stores';
	import {
		X,
		ArrowLeft,
		ArrowUpDown,
		History,
		LayoutGrid,
		List,
		RotateCcw,
		Save,
		Check
	} from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { page } from '$app/stores';
	import { goto } from '$app/navigation';
	import NavPills from '$lib/components/navigation/NavPills.svelte';
	import { sorterNavbarStore } from '$lib/stores/sorterNavbar.svelte';
	import type { Snippet } from 'svelte';
	import { AppBackground } from '$lib/components/common';
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicOut } from 'svelte/easing';
	import SorterDownloadButton from '$lib/components/sorter/SorterDownloadButton.svelte';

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

	// If basePath is for public jkt48, hide history
	const isPublic = $derived(basePath.includes('/jkt48'));

	const navItems = $derived.by(() => {
		const isSorterActive =
			sorterNavbarStore.pageType === 'sorter' &&
			(sorterNavbarStore.sorterState === 'sorting' || sorterNavbarStore.sorterState === 'results');

		const items: Array<{
			label: string;
			mobileLabel: string;
			href: string;
			exact: boolean;
			match?: (path: string) => boolean;
			icon: typeof ArrowUpDown;
			disabled?: boolean;
		}> = [
			{
				label: t('nav.startSorter') || 'Mulai Sorter',
				mobileLabel: t('nav.sorter') || 'Sorter',
				href: basePath,
				exact: true,
				icon: ArrowUpDown,
				disabled: isSorterActive
			}
		];

		items.push({
			label: t('nav.sorterHistory') || 'Riwayat Sorter',
			mobileLabel: t('nav.history') || 'History',
			href: `${basePath}/history`,
			exact: false,
			match: (path: string) => path.startsWith(`${basePath}/history`),
			icon: History,
			disabled: isSorterActive
		});

		return items;
	});

	$effect(() => {
		isImmersive.set(true);
		return () => {
			isImmersive.set(false);
		};
	});

	const isBackIcon = $derived(
		sorterNavbarStore.pageType === 'history-detail' ||
			(sorterNavbarStore.pageType === 'sorter' &&
				(sorterNavbarStore.sorterState === 'sorting' ||
					sorterNavbarStore.sorterState === 'results'))
	);

	const showBottomNav = $derived(
		!(
			sorterNavbarStore.pageType === 'history-detail' ||
			(sorterNavbarStore.pageType === 'sorter' &&
				(sorterNavbarStore.sorterState === 'sorting' ||
					sorterNavbarStore.sorterState === 'results'))
		)
	);

	function handleBackClick(e: MouseEvent) {
		const isSorterActive =
			sorterNavbarStore.pageType === 'sorter' &&
			(sorterNavbarStore.sorterState === 'sorting' || sorterNavbarStore.sorterState === 'results');

		if (isSorterActive) {
			e.preventDefault();
			if (sorterNavbarStore.onRestart) {
				sorterNavbarStore.onRestart();
			} else {
				goto(basePath);
			}
		} else if (isBackIcon) {
			e.preventDefault();
			window.history.back();
		}
	}
</script>

<div
	data-sorter-layout="true"
	class="flex flex-col min-h-screen w-full relative bg-red-50/30 dark:bg-zinc-950"
>
	<AppBackground hideDecorationsOnMobile={true} />

	<!-- Main Sorter Navbar (Floating Liquid Glass Islands) -->
	<div class="fixed top-0 left-0 right-0 w-full z-[50] pointer-events-none">
		<div
			class="max-w-7xl mx-auto w-full pt-[max(0.625rem,env(safe-area-inset-top))] sm:pt-3 pb-1.5 px-3.5 sm:px-6 lg:px-8 flex items-center justify-between gap-2"
		>
			<div class="sm:flex-1 min-w-0">
				<a
					href={backPath}
					onclick={handleBackClick}
					class="ios-liquid-glass pointer-events-auto h-11 sm:h-12 pl-1.5 pr-4 rounded-full flex items-center gap-2 sm:gap-2.5 text-slate-900 dark:text-white hover:text-red-600 transition-all active:scale-[0.97] cursor-pointer inline-flex group"
				>
					<div
						class="w-8 h-8 flex items-center justify-center rounded-full bg-black/[0.05] dark:bg-white/[0.08] group-hover:bg-red-500/15 transition-all"
					>
						{#if isBackIcon}
							<ArrowLeft
								size={16}
								class="shrink-0 text-slate-700 dark:text-slate-200 group-hover:text-red-600 dark:group-hover:text-red-400"
							/>
						{:else}
							<X
								size={16}
								class="shrink-0 text-slate-700 dark:text-slate-200 group-hover:text-red-600 dark:group-hover:text-red-400"
							/>
						{/if}
					</div>
					<span class="font-extrabold tracking-tight text-base sm:text-lg whitespace-nowrap"
						>Oshi <span class="text-red-600 italic">Sorter</span></span
					>
				</a>
			</div>

			<div class="hidden sm:flex items-center justify-center">
				<NavPills
					items={navItems}
					currentPath={$page.url.pathname}
					className="pointer-events-auto h-12 items-center shrink-0"
				/>
			</div>

			<!-- Right: Page Specific Actions (rendered from store data, no Snippets) -->
			<div class="sm:flex-1 flex justify-end items-center shrink-0">
				{#if (sorterNavbarStore.pageType === 'sorter' && sorterNavbarStore.sorterState === 'results') || sorterNavbarStore.pageType === 'history-detail'}
					<div
						class="ios-liquid-glass pointer-events-auto h-11 sm:h-12 rounded-full p-1 flex items-center gap-1.5 sm:gap-2"
					>
						{#if sorterNavbarStore.pageType === 'sorter' || (sorterNavbarStore.pageType === 'history-detail' && sorterNavbarStore.isLocalHistory)}
							{#if !isPublic}
								{#if !sorterNavbarStore.savedHistoryId}
									<button
										onclick={() => sorterNavbarStore.onSave?.()}
										disabled={sorterNavbarStore.isSaving}
										class="w-9 h-9 ios-liquid-btn-success text-white font-black rounded-full transition-all flex items-center justify-center cursor-pointer disabled:opacity-50 hover:brightness-110 active:scale-95"
										title={t('theater.sorter.save') || 'Save Results'}
									>
										{#if sorterNavbarStore.isSaving}
											<div
												class="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"
											></div>
										{:else}
											<Save size={14} />
										{/if}
									</button>
								{:else}
									<div
										class="w-9 h-9 bg-green-500/20 text-green-600 dark:text-green-400 font-black rounded-full flex items-center justify-center cursor-default"
										title={t('theater.sorter.saveSuccess') || 'Tersimpan'}
									>
										<Check size={14} />
									</div>
								{/if}
							{/if}

							{#if sorterNavbarStore.pageType === 'sorter'}
								<button
									onclick={() => sorterNavbarStore.onRestart?.()}
									class="w-9 h-9 ios-liquid-btn-warning font-black rounded-full transition-all flex items-center justify-center cursor-pointer text-white hover:brightness-110 active:scale-95 max-sm:hidden"
									title={t('theater.sorter.restart')}
								>
									<RotateCcw size={14} />
								</button>
							{/if}
						{/if}

						{#if sorterNavbarStore.download}
							<SorterDownloadButton
								targetEl={sorterNavbarStore.download.targetEl}
								title={sorterNavbarStore.download.title}
								layoutMode={sorterNavbarStore.layoutMode}
								onBeforeCapture={sorterNavbarStore.download.onBeforeCapture}
							/>
						{/if}

						<div class="flex bg-black/[0.04] dark:bg-white/[0.07] rounded-full p-0.5">
							<button
								onclick={() => sorterNavbarStore.onSetLayout?.('card')}
								class={`p-1.5 rounded-full border border-transparent transition-[color,border-color,box-shadow] duration-150 cursor-pointer ${sorterNavbarStore.layoutMode === 'card' ? 'ios-liquid-btn-accent text-white' : 'text-slate-500 dark:text-zinc-400 hover:text-slate-900 dark:hover:text-white'}`}
								title={t('theater.sorter.gridView')}
							>
								<LayoutGrid size={16} />
							</button>
							<button
								onclick={() => sorterNavbarStore.onSetLayout?.('list')}
								class={`p-1.5 rounded-full border border-transparent transition-[color,border-color,box-shadow] duration-150 cursor-pointer ${sorterNavbarStore.layoutMode === 'list' ? 'ios-liquid-btn-accent text-white' : 'text-slate-500 dark:text-zinc-400 hover:text-slate-900 dark:hover:text-white'}`}
								title={t('theater.sorter.listView')}
							>
								<List size={16} />
							</button>
						</div>
					</div>
				{:else if sorterNavbarStore.pageType === 'sorter' && sorterNavbarStore.sorterState === 'sorting'}
					<div
						class="ios-liquid-glass pointer-events-auto h-11 sm:h-12 px-3 sm:px-4 rounded-full flex items-center gap-2 shrink-0"
					>
						<div
							class="hidden xs:flex items-center gap-2 px-2.5 py-1 rounded-full bg-red-500/15 dark:bg-red-500/20"
						>
							<span
								class="text-[10px] font-black uppercase tracking-widest text-red-600 dark:text-red-400 whitespace-nowrap"
							>
								{t('theater.sorter.sorting')}
							</span>
						</div>
						<span
							class="text-[11px] sm:text-xs font-black text-slate-700 dark:text-slate-200 uppercase tracking-wider sm:tracking-widest whitespace-nowrap"
						>
							{t('theater.sorter.questionLabel', { num: sorterNavbarStore.numQuestion })}
						</span>
					</div>
				{/if}
			</div>
		</div>
	</div>

	<!-- Content Area -->
	<div
		class="flex-1 relative w-full pt-[4.5rem] {showBottomNav
			? 'pb-[calc(4.75rem+env(safe-area-inset-bottom))] sm:pb-0'
			: ''}"
	>
		{@render children()}
	</div>

	<!-- Mobile Specific Sorter Navbar (Bottom) - iOS 26/27 Liquid Glass -->
	{#if showBottomNav}
		<div
			class="sm:hidden fixed bottom-0 left-0 right-0 h-24 ios-edge-fade-bottom pointer-events-none z-[49]"
		></div>
		<nav
			class="sm:hidden fixed bottom-0 left-0 right-0 z-[50] px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] pointer-events-none"
		>
			<div
				class="ios-liquid-glass pointer-events-auto flex h-[58px] items-center justify-between w-full max-w-[280px] mx-auto rounded-full p-1"
			>
				{#each navItems as item}
					{@const isActive = item.match
						? item.match($page.url.pathname)
						: item.exact
							? $page.url.pathname === item.href
							: $page.url.pathname.startsWith(item.href)}
					<a
						href={item.href}
						class="relative flex-1 min-w-0 h-full rounded-full flex flex-col items-center justify-center gap-[3px] px-1 active:scale-90 transition-all duration-200 cursor-pointer {isActive
							? 'text-red-600 dark:text-red-400'
							: 'text-zinc-600 dark:text-zinc-400 hover:text-zinc-900 dark:hover:text-zinc-200'}"
					>
						{#if isActive}
							<span
								class="absolute inset-0 rounded-full ios-liquid-glass-pill-active z-0"
								in:receive={{ key: 'sorter-mobile-tab-pill' }}
								out:send={{ key: 'sorter-mobile-tab-pill' }}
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
	{/if}
</div>
