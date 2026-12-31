<script lang="ts">
	import { LayoutDashboard, Filter } from 'lucide-svelte';
	import PageHeader from '$lib/components/PageHeader.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { MONTHS } from '$lib/constants';
	import type { DashboardFilterState } from '$lib/stores/dashboard.svelte';
	import type { ComponentType } from 'svelte';

	const { t } = useTranslation();

	interface Props {
		/**
		 * Dashboard header component when filter panel is closed
		 */
		filter?: DashboardFilterState;
		filterLabel?: string;
		onOpenFilter: () => void;
		isOpen?: boolean;
		title?: string;
		subtitle?: string;
		icon?: ComponentType;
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
	}

	let {
		filter,
		filterLabel,
		onOpenFilter,
		isOpen = false,
		title = t('dashboard.title'),
		subtitle = t('dashboard.subtitle'),
		icon = LayoutDashboard,
		theme = 'red',
		showBackButton = false,
		backUrl
	}: Props = $props();

	function getFilterLabel(filter: DashboardFilterState, tParams: (key: string) => string) {
		if (filter.isAllData) return tParams('common.allData');

		const startMonthKey = MONTHS[filter.startMonth].substring(0, 3).toLowerCase();
		const endMonthKey = MONTHS[filter.endMonth].substring(0, 3).toLowerCase();

		const startMonthStr = tParams(`time.monthsShort.${startMonthKey}`);
		const endMonthStr = tParams(`time.monthsShort.${endMonthKey}`);

		if (filter.startMonth === 0 && filter.endMonth === 11) {
			return `${filter.selectedYear}`;
		}

		return `${startMonthStr} - ${endMonthStr} ${filter.selectedYear}`;
	}
	let displayLabel = $derived(filterLabel ? filterLabel : filter ? getFilterLabel(filter, t) : '');
</script>

<PageHeader
	{title}
	{subtitle}
	{icon}
	{theme}
	{showBackButton}
	{backUrl}
	actionItems={[
		{
			label: displayLabel,
			onClick: onOpenFilter,
			theme: isOpen ? 'red' : 'gray'
		},
		{
			icon: Filter,
			label: t('common.filters'),
			onClick: onOpenFilter,
			theme: isOpen ? 'red' : 'gray'
		}
	]}
>
	{#snippet actions()}
		<div class="ios-liquid-glass flex items-center gap-0.5 p-1 rounded-full h-10">
			<button
				type="button"
				onclick={onOpenFilter}
				data-filter-toggle="true"
				class={`text-[11px] font-black px-3 rounded-full whitespace-nowrap flex items-center justify-center h-8 transition-all cursor-pointer ${
					isOpen
						? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
						: 'text-gray-700 dark:text-gray-200 hover:bg-black/[0.05] dark:hover:bg-white/[0.08]'
				}`}
			>
				{displayLabel}
			</button>
			<div class="w-px h-4 bg-black/10 dark:bg-white/10 shrink-0"></div>
			<button
				onclick={onOpenFilter}
				data-filter-toggle="true"
				class={`flex items-center gap-1.5 px-3 rounded-full font-bold text-[11px] transition-all cursor-pointer h-8 ${
					isOpen
						? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
						: 'text-gray-700 dark:text-gray-200 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-red-600 dark:hover:text-red-400'
				}`}
			>
				<Filter class="w-3.5 h-3.5" />
				<span class="hidden sm:inline">{t('common.filters')}</span>
			</button>
		</div>
	{/snippet}
</PageHeader>
