<script lang="ts">
	import { goto } from '$app/navigation';
	import { ArrowLeft } from 'lucide-svelte';
	import { type ComponentType } from 'svelte';
	import { pageHeaderStore } from '$lib/stores';
	import { onDestroy } from 'svelte';

	/**
	 * Reusable page header component with icon, title, subtitle, and optional back button
	 */
	interface Props {
		icon?: ComponentType;
		avatar?: string | null;
		title: string;
		subtitle?: string;
		badge?: string;
		actionItems?: Array<{
			icon?: ComponentType;
			label?: string;
			onClick: () => void;
			theme?: string;
			loading?: boolean;
			showLabel?: boolean;
			badge?: number | string;
			filterToggle?: boolean;
		}>;
		theme?:
			| 'red'
			| 'blue'
			| 'green'
			| 'purple'
			| 'pink'
			| 'amber'
			| 'yellow'
			| 'orange'
			| 'rose'
			| 'indigo';
		showBackButton?: boolean;
		backUrl?: string;
		loading?: boolean;
		hidden?: boolean;
		mobileActions?: boolean;
		actions?: import('svelte').Snippet;
		onback?: () => void;
	}

	let {
		icon,
		avatar = null,
		title,
		subtitle = '',
		badge,
		actionItems,
		theme = 'red',
		showBackButton = false,
		backUrl,
		loading = false,
		hidden = false,
		mobileActions = false,
		actions,
		onback
	}: Props = $props();

	const themeClasses = {
		red: {
			tint: 'bg-gradient-to-br from-red-500/20 via-red-500/5 to-transparent dark:from-red-500/30 dark:via-red-500/10',
			text: 'text-red-600 dark:text-red-400'
		},
		blue: {
			tint: 'bg-gradient-to-br from-blue-500/20 via-blue-500/5 to-transparent dark:from-blue-500/30 dark:via-blue-500/10',
			text: 'text-blue-600 dark:text-blue-400'
		},
		green: {
			tint: 'bg-gradient-to-br from-emerald-500/20 via-emerald-500/5 to-transparent dark:from-emerald-500/30 dark:via-emerald-500/10',
			text: 'text-emerald-600 dark:text-emerald-400'
		},
		purple: {
			tint: 'bg-gradient-to-br from-purple-500/20 via-purple-500/5 to-transparent dark:from-purple-500/30 dark:via-purple-500/10',
			text: 'text-purple-600 dark:text-purple-400'
		},
		pink: {
			tint: 'bg-gradient-to-br from-pink-500/20 via-pink-500/5 to-transparent dark:from-pink-500/30 dark:via-pink-500/10',
			text: 'text-pink-600 dark:text-pink-400'
		},
		amber: {
			tint: 'bg-gradient-to-br from-amber-500/20 via-amber-500/5 to-transparent dark:from-amber-500/30 dark:via-amber-500/10',
			text: 'text-amber-600 dark:text-amber-400'
		},
		yellow: {
			tint: 'bg-gradient-to-br from-yellow-500/20 via-yellow-500/5 to-transparent dark:from-yellow-500/30 dark:via-yellow-500/10',
			text: 'text-yellow-600 dark:text-yellow-400'
		},
		orange: {
			tint: 'bg-gradient-to-br from-orange-500/20 via-orange-500/5 to-transparent dark:from-orange-500/30 dark:via-orange-500/10',
			text: 'text-orange-600 dark:text-orange-400'
		},
		rose: {
			tint: 'bg-gradient-to-br from-rose-500/20 via-rose-500/5 to-transparent dark:from-rose-500/30 dark:via-rose-500/10',
			text: 'text-rose-600 dark:text-rose-400'
		},
		indigo: {
			tint: 'bg-gradient-to-br from-indigo-500/20 via-indigo-500/5 to-transparent dark:from-indigo-500/30 dark:via-indigo-500/10',
			text: 'text-indigo-600 dark:text-indigo-400'
		}
	};

	let colors = $derived(themeClasses[theme]);

	const handleBack = () => {
		if (backUrl) {
			goto(backUrl);
		} else {
			onback?.();
		}
	};

	$effect(() => {
		if (title && !hidden) {
			pageHeaderStore.set({
				title,
				subtitle,
				badge,
				loading,
				icon,
				avatar,
				theme,
				showBackButton,
				handleBack,
				actions: actionItems
			});
		}
	});

	onDestroy(() => {
		pageHeaderStore.reset();
	});
</script>

{#if !hidden}
	<div
		class="flex flex-row flex-wrap items-center justify-between w-full gap-y-3 gap-x-2 sm:gap-x-4 md:gap-x-6 px-0"
	>
		<div class="hidden sm:flex items-center gap-2 min-w-0 max-w-full">
			{#if showBackButton}
				<button
					onclick={handleBack}
					class="ios-liquid-glass w-10 h-10 rounded-full flex items-center justify-center text-gray-700 dark:text-gray-200 hover:text-red-600 dark:hover:text-red-400 hover:brightness-105 active:scale-95 transition-all cursor-pointer flex-shrink-0"
				>
					<ArrowLeft class="w-4 h-4" />
				</button>
			{/if}

			<div
				class="ios-liquid-glass rounded-full h-10 pl-1.5 pr-4 flex items-center gap-2.5 min-w-0 max-w-full"
			>
				{#if avatar}
					<div
						class="w-7 h-7 rounded-full overflow-hidden ring-1 ring-black/10 dark:ring-white/20 shadow-sm flex-shrink-0"
					>
						<img src={avatar} alt={title} class="w-full h-full object-cover" />
					</div>
				{:else if icon}
					{@const IconComponent = icon}
					<div
						class="relative w-7 h-7 rounded-full overflow-hidden flex items-center justify-center flex-shrink-0 ring-1 ring-black/[0.04] dark:ring-white/[0.08]"
					>
						<div class="absolute inset-0 pointer-events-none {colors.tint}"></div>
						<IconComponent class="relative z-10 w-3.5 h-3.5 {colors.text}" strokeWidth={2.3} />
					</div>
				{/if}

				<div class="min-w-0 {avatar || icon ? '' : 'pl-2'}">
					<h2
						class="text-[13px] sm:text-sm font-extrabold text-slate-900 dark:text-white tracking-tight leading-none truncate max-w-full"
					>
						{title}
					</h2>
					{#if subtitle}
						<p
							class="text-[10px] sm:text-[10.5px] text-slate-500 dark:text-zinc-400 font-medium line-clamp-1 leading-none mt-1"
						>
							{subtitle}
						</p>
					{/if}
				</div>
			</div>
		</div>

		<div
			class="{mobileActions
				? 'flex w-full sm:mt-0'
				: 'hidden sm:flex'} items-center gap-1.5 sm:gap-3 justify-end ml-auto sm:ml-0 py-0 sm:py-2 overflow-visible sm:max-w-full sm:w-auto"
		>
			{#if actions}
				{@render actions()}
			{:else if actionItems && actionItems.length > 0}
				<div class="ios-liquid-glass flex items-center gap-0.5 p-1 rounded-full h-10">
					{#each actionItems as action}
						<button
							onclick={action.onClick}
							disabled={action.loading}
							data-filter-toggle={action.filterToggle ? 'true' : undefined}
							class={`relative flex items-center gap-1.5 px-3 rounded-full font-bold text-[10px] sm:text-xs transition-all cursor-pointer h-8 ${
								action.theme === 'rose'
									? 'bg-rose-500 text-white shadow-sm shadow-rose-500/25 hover:bg-rose-600'
									: action.theme === 'red'
										? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
										: action.theme === 'pink'
											? 'bg-pink-500/15 dark:bg-pink-500/25 text-pink-600 dark:text-pink-400'
											: action.theme === 'purple'
												? 'bg-purple-500/15 dark:bg-purple-500/25 text-purple-600 dark:text-purple-400'
												: action.theme === 'blue'
													? 'bg-blue-500/15 dark:bg-blue-500/25 text-blue-600 dark:text-blue-400'
													: 'text-gray-700 dark:text-gray-200 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-red-600 dark:hover:text-red-400'
							}`}
						>
							{#if action.icon}
								{@const ActionIcon = action.icon}
								<ActionIcon class="w-4 h-4" />
							{/if}
							{#if action.label}
								<span class="hidden md:inline">{action.label}</span>
								{#if action.showLabel !== false}
									<span class="md:hidden">{action.label}</span>
								{/if}
							{/if}
							{#if action.badge}
								<span
									class="ml-0.5 px-1.5 py-0.5 rounded-full bg-black/[0.06] text-slate-600 font-black text-[9px] dark:bg-white/[0.12] dark:text-zinc-300"
								>
									{action.badge}
								</span>
							{/if}
							{#if action.loading}
								<div
									class="absolute inset-0 bg-white/50 dark:bg-zinc-900/50 flex items-center justify-center rounded-full"
								>
									<div
										class="w-4 h-4 border-2 border-red-500/30 border-t-red-500 rounded-full animate-spin"
									></div>
								</div>
							{/if}
						</button>
					{/each}
				</div>
			{/if}
		</div>
	</div>
{/if}
