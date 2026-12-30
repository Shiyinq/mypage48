<script lang="ts">
	import { onMount } from 'svelte';
	import { fly } from 'svelte/transition';
	import { Sparkles, X, ArrowUpRight } from 'lucide-svelte';
	import { userProfile } from '$lib/stores';
	import { useTranslation } from '$lib/i18n/useTranslation';

	const { t } = useTranslation();

	let dismissed = $state(false);
	let mounted = $state(false);
	let wrappedYear = $state<number | null>(null);

	/**
	 * Show the floating Wrapped CTA during the final week of each year
	 * (Dec 25–31), and hide it starting Jan 1 of the new year.
	 */
	function getActiveWrappedYear(now: Date = new Date()): number | null {
		const month = now.getMonth(); // 0 = Jan, 11 = Dec
		const day = now.getDate();

		if (month === 11 && day >= 25) {
			return now.getFullYear();
		}
		return null;
	}

	let username = $derived(userProfile.data?.username ?? null);
	let href = $derived(username ? `/u/${encodeURIComponent(username)}` : null);

	onMount(() => {
		wrappedYear = getActiveWrappedYear();
		mounted = true;
	});

	function dismiss(e: MouseEvent) {
		e.preventDefault();
		e.stopPropagation();
		dismissed = true;
	}
</script>

{#if mounted && href && wrappedYear !== null && !dismissed}
	<div
		transition:fly={{ y: 20, duration: 300 }}
		class="fixed z-[40] left-1/2 -translate-x-1/2 bottom-[calc(8.85rem+env(safe-area-inset-bottom))] md:bottom-8 pointer-events-auto"
	>
		<div
			class="group flex items-center rounded-full idol-gradient text-white shadow-lg shadow-red-500/30 border border-white/20 overflow-hidden transition-transform duration-300 hover:scale-[1.03]"
		>
			<a
				{href}
				class="flex items-center gap-2 pl-4 pr-3 py-2.5 hover:brightness-105 transition-all"
				aria-label={t('wrapped.floatingCta', { year: wrappedYear })}
			>
				<Sparkles class="w-4 h-4 text-white fill-white flex-shrink-0" />
				<span class="text-xs sm:text-sm font-bold tracking-tight whitespace-nowrap">
					{t('wrapped.floatingCta', { year: wrappedYear })}
				</span>
				<ArrowUpRight
					class="w-3.5 h-3.5 text-white/85 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5 flex-shrink-0"
				/>
			</a>

			<button
				type="button"
				onclick={dismiss}
				class="pr-3 pl-1.5 py-2.5 border-l border-white/20 text-white/75 hover:text-white hover:bg-black/10 transition-colors cursor-pointer"
				aria-label={t('common.close')}
				title={t('common.close')}
			>
				<X class="w-3.5 h-3.5" />
			</button>
		</div>
	</div>
{/if}
