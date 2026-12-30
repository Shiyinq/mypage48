<script lang="ts">
	import { ChevronLeft, LoaderCircle } from 'lucide-svelte';
	import NavLogo from '$lib/components/navigation/NavLogo.svelte';
	import { pageHeaderStore, isImmersive } from '$lib/stores';

	let headerInfo = $derived(pageHeaderStore.value);
	let scrollY = $state(0);
	let isScrolled = $derived(scrollY > 12);

	const themeClasses = {
		red: 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400',
		blue: 'bg-blue-500/15 dark:bg-blue-500/25 text-blue-600 dark:text-blue-400',
		green: 'bg-emerald-500/15 dark:bg-emerald-500/25 text-emerald-600 dark:text-emerald-400',
		purple: 'bg-purple-500/15 dark:bg-purple-500/25 text-purple-600 dark:text-purple-400',
		pink: 'bg-pink-500/15 dark:bg-pink-500/25 text-pink-600 dark:text-pink-400',
		amber: 'bg-amber-500/15 dark:bg-amber-500/25 text-amber-600 dark:text-amber-400',
		yellow: 'bg-yellow-500/15 dark:bg-yellow-500/25 text-yellow-600 dark:text-yellow-400',
		orange: 'bg-orange-500/15 dark:bg-orange-500/25 text-orange-600 dark:text-orange-400',
		rose: 'bg-rose-500/15 dark:bg-rose-500/25 text-rose-600 dark:text-rose-400',
		indigo: 'bg-indigo-500/15 dark:bg-indigo-500/25 text-indigo-600 dark:text-indigo-400'
	};
</script>

<svelte:window bind:scrollY />

{#if !isImmersive.value}
	<div class="h-[4.25rem] pt-safe md:hidden"></div>

	<!-- Soft iOS top edge fade so scrolling content dissolves gently behind floating glass pills -->
	<div
		class="md:hidden fixed top-0 left-0 right-0 h-20 ios-edge-fade-top pointer-events-none z-[49] transition-opacity duration-300 {isScrolled
			? 'opacity-100'
			: 'opacity-60'}"
	></div>

	<header
		class="md:hidden fixed top-0 left-0 right-0 z-[50] pt-[max(0.625rem,env(safe-area-inset-top))] px-3.5 pb-1.5 pointer-events-none"
	>
		<div class="h-11 flex items-center justify-between gap-2">
			<!-- Left Floating Liquid Glass Title / Back Capsule -->
			<div class="flex items-center min-w-0 flex-1">
				{#if headerInfo}
					{@const activeTheme =
						themeClasses[(headerInfo.theme as keyof typeof themeClasses) || 'red']}
					<div
						class="ios-liquid-glass pointer-events-auto rounded-full h-11 flex items-center min-w-0 max-w-full transition-all duration-300"
					>
						{#if headerInfo.showBackButton}
							<!-- Unified Back Button & Title Pill -->
							<button
								onclick={headerInfo.handleBack}
								class="flex items-center gap-1.5 pl-2.5 pr-3.5 h-full min-w-0 active:scale-[0.97] transition-transform group cursor-pointer"
								title={headerInfo.title}
							>
								<ChevronLeft
									class="w-5 h-5 flex-shrink-0 text-zinc-900 dark:text-white group-hover:-translate-x-0.5 transition-transform"
									strokeWidth={2.4}
								/>
								<h1
									class="font-bold text-[15px] tracking-tight text-zinc-950 dark:text-white truncate leading-none"
								>
									{headerInfo.title}
								</h1>
								{#if headerInfo.badge}
									<span
										class="ml-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-black/[0.06] dark:bg-white/[0.12] text-zinc-600 dark:text-zinc-300 leading-none whitespace-nowrap shrink-0 flex items-center gap-1"
									>
										{#if headerInfo.loading}
											<span
												class="w-2 h-2 border-2 border-red-500/30 border-t-red-500 rounded-full animate-spin"
											></span>
										{/if}
										{headerInfo.badge}
									</span>
								{/if}
							</button>
						{:else}
							<!-- Icon + Title Pill -->
							<div class="flex items-center gap-2 pl-2 pr-3.5 h-full min-w-0">
								{#if headerInfo.icon}
									<div
										class="w-7 h-7 rounded-full {activeTheme} flex items-center justify-center flex-shrink-0"
									>
										<headerInfo.icon class="w-3.5 h-3.5" />
									</div>
								{/if}
								<h1
									class="font-bold text-[15px] tracking-tight text-zinc-950 dark:text-white truncate leading-none"
								>
									{headerInfo.title}
								</h1>
								{#if headerInfo.badge}
									<span
										class="ml-0.5 px-2 py-0.5 rounded-full text-[10px] font-bold bg-black/[0.06] dark:bg-white/[0.12] text-zinc-600 dark:text-zinc-300 leading-none whitespace-nowrap shrink-0 flex items-center gap-1"
									>
										{#if headerInfo.loading}
											<span
												class="w-2 h-2 border-2 border-red-500/30 border-t-red-500 rounded-full animate-spin"
											></span>
										{/if}
										{headerInfo.badge}
									</span>
								{/if}
							</div>
						{/if}
					</div>
				{:else}
					<a
						href="/"
						class="ios-liquid-glass pointer-events-auto rounded-full h-11 pl-1.5 pr-3.5 flex items-center cursor-pointer active:scale-[0.97] transition-transform"
					>
						<div class="scale-[0.82] origin-left">
							<NavLogo />
						</div>
					</a>
				{/if}
			</div>

			<!-- Right Floating Liquid Glass Action Cluster -->
			{#if headerInfo?.actions && headerInfo.actions.length > 0}
				<div
					class="ios-liquid-glass pointer-events-auto rounded-full h-11 p-1 flex items-center gap-0.5 flex-shrink-0 transition-all duration-300"
				>
					{#each headerInfo.actions as action}
						<button
							onclick={action.onClick}
							disabled={action.loading}
							data-filter-toggle="true"
							class={`h-9 rounded-full transition-all duration-200 active:scale-90 cursor-pointer flex items-center justify-center ${
								action.theme === 'rose'
									? 'bg-rose-500 text-white shadow-sm shadow-rose-500/30'
									: action.theme === 'red'
										? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
										: action.theme === 'pink'
											? 'bg-pink-500/15 dark:bg-pink-500/25 text-pink-600 dark:text-pink-400'
											: action.theme === 'purple'
												? 'bg-purple-500/15 dark:bg-purple-500/25 text-purple-600 dark:text-purple-400'
												: action.theme === 'blue'
													? 'bg-blue-500/15 dark:bg-blue-500/25 text-blue-600 dark:text-blue-400'
													: action.theme === 'green'
														? 'bg-emerald-500/15 dark:bg-emerald-500/25 text-emerald-600 dark:text-emerald-400'
														: action.theme === 'amber'
															? 'bg-amber-500/15 dark:bg-amber-500/25 text-amber-600 dark:text-amber-400'
															: action.theme === 'indigo'
																? 'bg-indigo-500/15 dark:bg-indigo-500/25 text-indigo-600 dark:text-indigo-400'
																: 'text-zinc-700 dark:text-zinc-200 hover:bg-black/[0.06] dark:hover:bg-white/[0.1]'
							} ${action.icon && !action.showLabel ? 'w-9' : 'px-3'} ${action.loading ? 'opacity-50 cursor-not-allowed' : ''}`}
							title={action.label}
						>
							{#if action.loading}
								<LoaderCircle
									class="w-4 h-4 animate-spin {action.showLabel && action.label ? 'mr-1.5' : ''}"
								/>
							{:else if action.icon}
								<action.icon
									class="w-[17px] h-[17px] {action.showLabel && action.label ? 'mr-1.5' : ''}"
									strokeWidth={2.1}
								/>
							{/if}
							{#if !action.icon || action.showLabel}
								{#if action.label}
									<span class="text-[11px] font-bold tracking-tight whitespace-nowrap"
										>{action.label}</span
									>
								{/if}
							{/if}
						</button>
					{/each}
				</div>
			{/if}
		</div>
	</header>
{/if}
