<script lang="ts">
	import { safeCrossfade } from '$lib/utils/transitions';
	import { cubicInOut } from 'svelte/easing';
	import type { Snippet } from 'svelte';

	const [send, receive] = safeCrossfade({
		duration: 300,
		easing: cubicInOut
	});

	interface NavItem {
		label: string;
		href: string;
		id?: string;
		activeHref?: string;
		exact?: boolean;
		match?: (currentPath: string) => boolean;
		activeClass?: string;
		disabled?: boolean;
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
</script>

<ul
	class="ios-liquid-glass items-center gap-0.5 p-1 rounded-full overflow-x-auto md:overflow-visible flex whitespace-nowrap lg:gap-1 {className}"
>
	{#each items as entry (entry.href)}
		{@const isActive = entry.match
			? entry.match(currentPath)
			: entry.exact
				? currentPath === (entry.activeHref || entry.href)
				: (entry.activeHref || entry.href) === '/'
					? currentPath === '/'
					: currentPath.startsWith(entry.activeHref || entry.href)}
		<li>
			<a
				href={entry.disabled ? undefined : entry.href}
				onclick={(event) => {
					if (onNavigate?.(entry.href, event)) event.preventDefault();
				}}
				class="relative px-3 lg:px-4 py-2 rounded-full text-[11px] font-black uppercase tracking-widest transition-all duration-200 flex items-center justify-center gap-1.5 active:scale-95 {isActive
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
	{/each}
</ul>
