<script lang="ts">
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicInOut } from 'svelte/easing';
	import { fly } from 'svelte/transition';
	import { ChevronDown, Check } from 'lucide-svelte';
	import type { ComponentType, Snippet } from 'svelte';

	const [send, receive] = safeCrossfade({
		duration: 300,
		easing: cubicInOut
	});

	export interface NavChildItem {
		label: string;
		href: string;
		icon?: ComponentType;
		isActive?: boolean;
		theme?: string;
	}

	interface NavItem {
		label: string;
		href: string;
		id?: string;
		activeHref?: string;
		exact?: boolean;
		match?: (currentPath: string) => boolean;
		activeClass?: string;
		disabled?: boolean;
		children?: NavChildItem[];
		// eslint-disable-next-line @typescript-eslint/no-explicit-any
		[key: string]: any;
	}

	interface Props {
		items?: NavItem[];
		currentPath: string;
		className?: string;
		item?: Snippet<[{ item: NavItem; isActive: boolean }]>;
		/**
		 * Optional click hook. Returning `true` means the caller handled the
		 * navigation (and the default is prevented) — used to navigate without
		 * SvelteKit resetting the scroll position.
		 */
		onNavigate?: (href: string, event: MouseEvent) => boolean;
	}

	let { items = [], currentPath, className = '', item: itemSnippet, onNavigate }: Props = $props();

	let openDropdownHref = $state<string | null>(null);
	let navRef: HTMLDivElement | undefined = $state();
	let closeTimer: ReturnType<typeof setTimeout> | null = null;

	const childThemeMap: Record<string, { iconBg: string; iconText: string; activeRow: string }> = {
		purple: {
			iconBg: 'bg-purple-500/15 dark:bg-purple-500/25',
			iconText: 'text-purple-600 dark:text-purple-400',
			activeRow: 'bg-purple-500/15 dark:bg-purple-500/25 text-purple-700 dark:text-purple-300'
		},
		pink: {
			iconBg: 'bg-pink-500/15 dark:bg-pink-500/25',
			iconText: 'text-pink-600 dark:text-pink-400',
			activeRow: 'bg-pink-500/15 dark:bg-pink-500/25 text-pink-700 dark:text-pink-300'
		},
		red: {
			iconBg: 'bg-red-500/15 dark:bg-red-500/25',
			iconText: 'text-red-600 dark:text-red-400',
			activeRow: 'bg-red-500/15 dark:bg-red-500/25 text-red-700 dark:text-red-300'
		},
		blue: {
			iconBg: 'bg-blue-500/15 dark:bg-blue-500/25',
			iconText: 'text-blue-600 dark:text-blue-400',
			activeRow: 'bg-blue-500/15 dark:bg-blue-500/25 text-blue-700 dark:text-blue-300'
		},
		orange: {
			iconBg: 'bg-orange-500/15 dark:bg-orange-500/25',
			iconText: 'text-orange-600 dark:text-orange-400',
			activeRow: 'bg-orange-500/15 dark:bg-orange-500/25 text-orange-700 dark:text-orange-300'
		},
		indigo: {
			iconBg: 'bg-indigo-500/15 dark:bg-indigo-500/25',
			iconText: 'text-indigo-600 dark:text-indigo-400',
			activeRow: 'bg-indigo-500/15 dark:bg-indigo-500/25 text-indigo-700 dark:text-indigo-300'
		},
		green: {
			iconBg: 'bg-emerald-500/15 dark:bg-emerald-500/25',
			iconText: 'text-emerald-600 dark:text-emerald-400',
			activeRow: 'bg-emerald-500/15 dark:bg-emerald-500/25 text-emerald-700 dark:text-emerald-300'
		},
		amber: {
			iconBg: 'bg-amber-500/15 dark:bg-amber-500/25',
			iconText: 'text-amber-600 dark:text-amber-400',
			activeRow: 'bg-amber-500/15 dark:bg-amber-500/25 text-amber-700 dark:text-amber-300'
		}
	};

	function cancelClose() {
		if (closeTimer) {
			clearTimeout(closeTimer);
			closeTimer = null;
		}
	}

	function openDropdown(href: string) {
		cancelClose();
		openDropdownHref = href;
	}

	function scheduleClose(href: string) {
		cancelClose();
		closeTimer = setTimeout(() => {
			if (openDropdownHref === href) {
				openDropdownHref = null;
			}
		}, 140);
	}

	function handleOutsideClick(event: MouseEvent) {
		if (openDropdownHref && navRef && !navRef.contains(event.target as Node)) {
			openDropdownHref = null;
		}
	}

	function handleKeydown(event: KeyboardEvent) {
		if (event.key === 'Escape' && openDropdownHref) {
			openDropdownHref = null;
		}
	}
</script>

<svelte:window onclick={handleOutsideClick} onkeydown={handleKeydown} />

<div bind:this={navRef} class="relative {className}">
	<div class="absolute inset-0 ios-liquid-glass rounded-full pointer-events-none"></div>

	<ul
		class="relative z-10 items-center gap-0.5 p-1 rounded-full flex whitespace-nowrap lg:gap-1 h-full"
	>
		{#each items as entry (entry.href)}
			{@const isActive = entry.match
				? entry.match(currentPath)
				: entry.exact
					? currentPath === (entry.activeHref || entry.href)
					: (entry.activeHref || entry.href) === '/'
						? currentPath === '/'
						: currentPath.startsWith(entry.activeHref || entry.href)}
			{@const hasChildren = Boolean(entry.children && entry.children.length > 0)}
			{@const isOpen = hasChildren && openDropdownHref === entry.href}

			{#if hasChildren}
				<li
					class="relative self-stretch"
					onmouseenter={() => openDropdown(entry.href)}
					onmouseleave={() => scheduleClose(entry.href)}
				>
					<button
						type="button"
						onclick={() => {
							cancelClose();
							openDropdownHref = isOpen ? null : entry.href;
						}}
						aria-expanded={isOpen}
						aria-haspopup="menu"
						class="relative h-full px-3 lg:px-4 py-2 rounded-full text-[11px] font-black uppercase tracking-widest transition-all duration-200 flex items-center justify-center gap-1 active:scale-95 cursor-pointer {isActive
							? 'text-white'
							: isOpen
								? 'text-slate-950 dark:text-white bg-black/[0.06] dark:bg-white/[0.12]'
								: 'text-slate-600 dark:text-zinc-300 hover:text-slate-950 dark:hover:text-white hover:bg-black/[0.05] dark:hover:bg-white/[0.1]'} {entry.disabled
							? 'pointer-events-none opacity-40 cursor-not-allowed'
							: ''}"
					>
						{#if isActive}
							<div
								class="absolute inset-0 {entry.activeClass ||
									'bg-red-600 shadow-red-500/25'} rounded-full shadow-lg ring-1 ring-white/25 z-0 transition-all duration-300"
								in:receive={{ key: 'nav-active-pill' }}
								out:send={{ key: 'nav-active-pill' }}
							></div>
						{/if}
						<span class="relative z-10 flex items-center gap-1">
							{#if itemSnippet}
								{@render itemSnippet({ item: entry, isActive })}
							{:else}
								{entry.label}
							{/if}
							<ChevronDown
								class="w-3 h-3 opacity-80 transition-transform duration-200 {isOpen
									? 'rotate-180'
									: ''}"
								strokeWidth={2.6}
							/>
						</span>
					</button>

					{#if isOpen && entry.children}
						<div
							class="absolute left-1/2 -translate-x-1/2 top-full pt-2.5 z-[60]"
							role="menu"
							tabindex="-1"
							onmouseenter={() => openDropdown(entry.href)}
							onmouseleave={() => scheduleClose(entry.href)}
						>
							<div
								transition:fly={{ y: -8, duration: 180 }}
								class="ios-liquid-popover rounded-[22px] p-1.5 min-w-[216px] flex flex-col gap-0.5"
							>
								{#each entry.children as child (child.href)}
									{@const childStyle = childThemeMap[child.theme || 'red'] || childThemeMap.red}
									<a
										href={child.href}
										role="menuitem"
										onclick={(event) => {
											openDropdownHref = null;
											if (onNavigate?.(child.href, event)) event.preventDefault();
										}}
										class="flex items-center justify-between gap-3 px-2.5 py-2 rounded-2xl text-xs font-bold transition-all active:scale-[0.98] {child.isActive
											? childStyle.activeRow
											: 'text-slate-700 dark:text-zinc-200 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-slate-950 dark:hover:text-white'}"
									>
										<span class="flex items-center gap-2.5 min-w-0">
											{#if child.icon}
												<span
													class="w-7 h-7 rounded-full flex items-center justify-center shrink-0 {childStyle.iconBg} {childStyle.iconText}"
												>
													<child.icon class="w-3.5 h-3.5" strokeWidth={2.2} />
												</span>
											{/if}
											<span class="truncate">{child.label}</span>
										</span>
										{#if child.isActive}
											<Check class="w-3.5 h-3.5 shrink-0" strokeWidth={2.6} />
										{/if}
									</a>
								{/each}
							</div>
						</div>
					{/if}
				</li>
			{:else}
				<li class="self-stretch">
					<a
						href={entry.disabled ? undefined : entry.href}
						onclick={(event) => {
							openDropdownHref = null;
							if (onNavigate?.(entry.href, event)) event.preventDefault();
						}}
						class="relative h-full px-3 lg:px-4 py-2 rounded-full text-[11px] font-black uppercase tracking-widest transition-all duration-200 flex items-center justify-center gap-1.5 active:scale-95 {isActive
							? 'text-white'
							: 'text-slate-600 dark:text-zinc-300 hover:text-slate-950 dark:hover:text-white hover:bg-black/[0.05] dark:hover:bg-white/[0.1]'} {entry.disabled
							? 'pointer-events-none opacity-40 cursor-not-allowed'
							: ''}"
					>
						{#if isActive}
							<div
								class="absolute inset-0 {entry.activeClass ||
									'bg-red-600 shadow-red-500/25'} rounded-full shadow-lg ring-1 ring-white/25 z-0 transition-all duration-300"
								in:receive={{ key: 'nav-active-pill' }}
								out:send={{ key: 'nav-active-pill' }}
							></div>
						{/if}
						<span class="relative z-10 flex items-center gap-1.5">
							{#if itemSnippet}
								{@render itemSnippet({ item: entry, isActive })}
							{:else}
								{entry.label}
							{/if}
						</span>
					</a>
				</li>
			{/if}
		{/each}
	</ul>
</div>
