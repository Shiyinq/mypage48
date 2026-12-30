<script lang="ts">
	import { Filter } from 'lucide-svelte';
	import type { ComponentType } from 'svelte';
	import { slide } from 'svelte/transition';
	import HistoryDateFilter from './HistoryDateFilter.svelte';
	import { liveHistoryFilterStore } from '$lib/stores/liveHistoryFilter.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';

	const { t } = useTranslation();

	interface Props {
		title: string;
		subtitle?: string;
		icon: ComponentType;
		iconColor?: string;
		showDateFilter?: boolean;
		onBack?: () => void;
	}

	let {
		title: _title,
		subtitle: _subtitle = '',
		icon: _Icon,
		iconColor: _iconColor = 'text-red-500',
		showDateFilter = false,
		onBack: _onBack
	}: Props = $props();

	let isFilterOpen = $state(false);

	let displayLabel = $derived.by(() => {
		const type = liveHistoryFilterStore.filterType;
		if (type === 'today') return t('liveHistory.today');
		if (type === 'this_week') return t('liveHistory.thisWeek');
		if (type === 'this_month') return t('liveHistory.thisMonth');
		if (type === 'this_year') return t('liveHistory.thisYear');
		if (type === 'all_time') return t('liveHistory.allTime');
		if (type === 'custom') {
			const start = liveHistoryFilterStore.customRange.start;
			const end = liveHistoryFilterStore.customRange.end;
			if (start && end) return `${start} / ${end}`;
			return t('liveHistory.customRange');
		}
		return '';
	});

	function clickOutside(node: HTMLElement) {
		const handleClick = (event: MouseEvent) => {
			const target = event.target as Element;
			if (node && !node.contains(target) && !target.closest('[data-filter-toggle="true"]')) {
				isFilterOpen = false;
			}
		};
		document.addEventListener('click', handleClick, true);
		return {
			destroy() {
				document.removeEventListener('click', handleClick, true);
			}
		};
	}

	import { liveNavbarStore } from '$lib/stores/liveNavbar.svelte';

	$effect(() => {
		if (showDateFilter) {
			liveNavbarStore.rightSnippet = rightActions;
		}
		return () => {
			if (liveNavbarStore.rightSnippet === rightActions) {
				liveNavbarStore.rightSnippet = undefined;
			}
		};
	});
</script>

{#snippet rightActions()}
	<div class="flex items-center gap-2 relative">
		<span
			class="hidden md:flex text-[10px] sm:text-xs font-black text-gray-700 dark:text-gray-200 bg-white dark:bg-zinc-800 px-3 py-1.5 rounded-full border border-gray-100 dark:border-white/5 shadow-sm whitespace-nowrap items-center justify-center h-8 sm:h-9"
		>
			{displayLabel}
		</span>
		<button
			onclick={() => (isFilterOpen = !isFilterOpen)}
			data-filter-toggle="true"
			class={`flex items-center justify-center rounded-full font-bold transition-all cursor-pointer md:border
				${
					isFilterOpen
						? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400 md:bg-red-50 md:dark:bg-red-900/20 md:border-red-200 md:dark:border-red-800'
						: 'text-gray-600 dark:text-gray-300 hover:bg-black/[0.06] dark:hover:bg-white/[0.1] md:bg-white md:dark:bg-zinc-900 md:text-gray-600 md:dark:text-gray-300 md:border-gray-200 md:dark:border-zinc-700 hover:border-red-200 dark:hover:border-red-500/50 hover:text-red-600 dark:hover:text-red-400'
				}
				w-9 h-9 shadow-none md:w-auto md:h-9 md:px-4 md:py-2 md:gap-2 md:text-xs md:shadow-sm`}
		>
			<Filter class="w-4 h-4 shrink-0" />
			<span class="hidden md:inline">{t('common.filters')}</span>
		</button>

		{#if isFilterOpen}
			<div
				use:clickOutside
				transition:slide={{ duration: 200 }}
				class="fixed md:absolute top-[72px] left-3.5 right-3.5 md:top-full md:left-auto md:right-0 mt-0 md:mt-2 z-[7000] md:min-w-[260px]"
			>
				<HistoryDateFilter />
			</div>
		{/if}
	</div>
{/snippet}
