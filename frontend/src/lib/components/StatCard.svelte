<script lang="ts">
	import type { ComponentType } from 'svelte';
	import { Eye, EyeOff, Crown } from 'lucide-svelte';
	import { OptimizedImage } from '$lib/components/common';

	interface Props {
		title: string;
		value: string | number;
		sub?: string;
		icon?: ComponentType | null;
		theme?: 'red' | 'emerald' | 'amber' | 'purple' | 'pink' | 'blue' | 'gray';
		image?: string | undefined;
		loading?: boolean;
		hideable?: boolean;
		showCrown?: boolean;
		detail?: string | undefined;
	}

	let {
		title,
		value,
		sub = '',
		icon = null,
		theme = 'gray',
		image = undefined,
		loading = false,
		hideable = false,
		showCrown = false,
		detail = undefined
	}: Props = $props();

	// Map themes to liquid glass classes
	const themes = {
		red: {
			card: 'bg-gradient-to-br from-red-100/80 via-red-50/50 to-red-100/40 dark:from-red-500/15 dark:via-red-500/5 dark:to-red-600/10 border-red-200/70 dark:border-red-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(239,68,68,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(239,68,68,0.4)]',
			icon: 'bg-gradient-to-br from-red-400 to-red-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]',
			text: 'text-red-500'
		},
		emerald: {
			card: 'bg-gradient-to-br from-emerald-100/80 via-emerald-50/50 to-emerald-100/40 dark:from-emerald-500/15 dark:via-emerald-500/5 dark:to-emerald-600/10 border-emerald-200/70 dark:border-emerald-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(16,185,129,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(16,185,129,0.4)]',
			icon: 'bg-gradient-to-br from-emerald-400 to-emerald-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(16,185,129,0.45)]',
			text: 'text-emerald-500'
		},
		amber: {
			card: 'bg-gradient-to-br from-amber-100/80 via-amber-50/50 to-amber-100/40 dark:from-amber-500/15 dark:via-amber-500/5 dark:to-amber-600/10 border-amber-200/70 dark:border-amber-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(217,119,6,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(217,119,6,0.4)]',
			icon: 'bg-gradient-to-br from-amber-400 to-amber-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(217,119,6,0.45)]',
			text: 'text-amber-500'
		},
		purple: {
			card: 'bg-gradient-to-br from-purple-100/80 via-purple-50/50 to-purple-100/40 dark:from-purple-500/15 dark:via-purple-500/5 dark:to-purple-600/10 border-purple-200/70 dark:border-purple-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(168,85,247,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(168,85,247,0.4)]',
			icon: 'bg-gradient-to-br from-purple-400 to-purple-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(168,85,247,0.45)]',
			text: 'text-purple-500'
		},
		pink: {
			card: 'bg-gradient-to-br from-pink-100/80 via-pink-50/50 to-pink-100/40 dark:from-pink-500/15 dark:via-pink-500/5 dark:to-pink-600/10 border-pink-200/70 dark:border-pink-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(236,72,153,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(236,72,153,0.4)]',
			icon: 'bg-gradient-to-br from-pink-400 to-pink-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)]',
			text: 'text-pink-500'
		},
		blue: {
			card: 'bg-gradient-to-br from-blue-100/80 via-blue-50/50 to-blue-100/40 dark:from-blue-500/15 dark:via-blue-500/5 dark:to-blue-600/10 border-blue-200/70 dark:border-blue-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(59,130,246,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(59,130,246,0.4)]',
			icon: 'bg-gradient-to-br from-blue-400 to-blue-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(59,130,246,0.45)]',
			text: 'text-blue-500'
		},
		gray: {
			card: 'bg-white/70 dark:bg-zinc-900/50 border-gray-200/60 dark:border-zinc-700/40 shadow-[inset_0_1px_0_rgba(255,255,255,0.6),0_8px_20px_-12px_rgba(0,0,0,0.15)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.08),0_8px_20px_-12px_rgba(0,0,0,0.5)]',
			icon: 'bg-gradient-to-br from-gray-400 to-gray-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(0,0,0,0.3)]',
			text: 'text-gray-500'
		}
	};
	let selectedTheme = $derived(themes[theme] || themes.gray);

	// When hideable is true, start with value hidden
	let isHidden = $state(false);
	$effect(() => {
		isHidden = hideable;
	});

	const toggleVisibility = () => {
		isHidden = !isHidden;
	};

	let valueStr = $derived(String(value));
	let isSuperLong = $derived(valueStr.length > 12);
	let isVeryLong = $derived(valueStr.length > 8 && valueStr.length <= 12);
	let isMediumLong = $derived(valueStr.length > 4 && valueStr.length <= 8);
</script>

<div
	class={`p-6 rounded-3xl relative overflow-hidden group hover:shadow-lg transition-all duration-300 flex flex-col justify-between h-full border backdrop-blur-xl ${selectedTheme.card}`}
>
	<div class="relative z-10 flex flex-col h-full">
		<div class="flex items-center gap-3 mb-3">
			{#if image}
				<div
					class="w-10 h-10 -ml-1 rounded-full overflow-hidden border-2 border-white dark:border-gray-700 shadow-md flex-shrink-0 bg-gray-100 dark:bg-gray-800"
				>
					<OptimizedImage src={image} alt={title} class="w-full h-full object-cover" />
				</div>
			{:else if icon}
				{@const SvelteComponent = icon}
				<div class={`p-2 rounded-xl ${selectedTheme.icon}`}>
					<SvelteComponent class="w-5 h-5" />
				</div>
			{/if}
			<p
				class={`text-xs font-bold uppercase tracking-wider flex-1 ${selectedTheme.text || 'text-themed-secondary'}`}
			>
				{title}
			</p>
			{#if showCrown}
				<Crown class="w-5 h-5 text-yellow-400 fill-current" />
			{/if}
			{#if hideable}
				<button
					onclick={toggleVisibility}
					class="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-zinc-800 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 transition-colors cursor-pointer"
					title={isHidden ? 'Show value' : 'Hide value'}
				>
					{#if isHidden}
						<EyeOff class="w-4 h-4" />
					{:else}
						<Eye class="w-4 h-4" />
					{/if}
				</button>
			{/if}
		</div>

		{#if loading}
			<!-- Skeleton Loading State for Value & Sub -->
			<div class="flex-1 flex flex-col justify-center">
				<div class="h-8 w-24 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
			</div>
			<div class="h-3 w-32 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse mt-1.5"></div>
		{:else if isSuperLong}
			<!-- Vertical layout for super long values (like very long currency) -->
			<div class="flex-1 flex flex-col justify-center mt-2">
				<h3
					class={`font-black text-themed leading-none text-3xl tracking-tighter ${hideable && isHidden ? 'blur-md select-none' : ''}`}
					title={valueStr}
				>
					{value}
				</h3>
				{#if sub}
					<p
						class="text-xs font-bold text-gray-400 mt-1.5 uppercase tracking-wider"
						title={typeof sub === 'string' ? sub : ''}
					>
						{sub}
					</p>
				{/if}
			</div>
		{:else if isVeryLong}
			<!-- Vertical layout for very long values (like currency) -->
			<div class="flex-1 flex flex-col justify-center mt-2">
				<h3
					class={`font-black text-themed leading-none text-3xl sm:text-4xl ${hideable && isHidden ? 'blur-md select-none' : ''}`}
					title={valueStr}
				>
					{value}
				</h3>
				{#if sub}
					<p
						class="text-xs font-bold text-gray-400 mt-1.5 uppercase tracking-wider"
						title={typeof sub === 'string' ? sub : ''}
					>
						{sub}
					</p>
				{/if}
			</div>
		{:else}
			<!-- Horizontal layout for short values -->
			<div class="flex-1 flex items-center gap-4 mt-2">
				<!-- Left: Value (Big Char like 'B') -->
				<h3
					class={`font-black text-themed leading-none ${isMediumLong ? 'text-2xl' : 'text-5xl'} ${hideable && isHidden ? 'blur-md select-none' : ''}`}
					title={valueStr}
				>
					{value}
				</h3>

				<!-- Right: Sub & Detail -->
				<div class="flex flex-col justify-center min-w-0 flex-1">
					{#if sub}
						<p
							class="text-[10px] sm:text-xs font-bold text-gray-400 uppercase tracking-wider mb-0.5 truncate"
							title={typeof sub === 'string' ? sub : ''}
						>
							{sub}
						</p>
					{/if}
					{#if detail}
						<p
							class={`text-sm sm:text-base font-bold leading-tight ${selectedTheme.text || 'text-themed-secondary'}`}
						>
							{detail}
						</p>
					{/if}
				</div>
			</div>
		{/if}
	</div>
</div>
