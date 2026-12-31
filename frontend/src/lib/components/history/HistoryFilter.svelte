<script lang="ts">
	import { LayoutGrid, List, Calendar, X, ChevronDown, Search, Filter } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { fly } from 'svelte/transition';
	import { onMount } from 'svelte';
	import { ticketsStore } from '$lib/stores';
	import { logger } from '$lib/utils/logger';

	interface Props {
		filters?: import('$lib/types').TicketFilters;
		viewMode?: 'GRID' | 'TABLE';
		showViewToggle?: boolean;
		dropdownPlacement?: 'left' | 'right';
		isSidebar?: boolean;
		showTwoShotToggle?: boolean;
		showFilters?: boolean;
		hideFilterButton?: boolean;
		hideViewToggleOnMobile?: boolean;
		activeFilterCount?: number;
		onfilterChange?: (filters: import('$lib/types').TicketFilters) => void;
		cardOnly?: boolean;
	}

	let {
		filters = {},
		viewMode = $bindable('GRID'),
		showViewToggle = true,
		dropdownPlacement = 'right',
		isSidebar = false,
		showTwoShotToggle = true,
		showFilters = $bindable(false),
		hideViewToggleOnMobile = false,
		activeFilterCount = $bindable(0),
		onfilterChange,
		cardOnly = false
	}: Props = $props();

	const { t } = useTranslation();

	let availableTitles: string[] = $state([]);
	let isLoadingTitles = $state(false);

	// Local state for debouncing
	let title = $state('');
	let hasTwoShot = $state(false);
	let isFavorite = $state(false);
	let startDate = $state('');
	let endDate = $state('');
	let selectedDays: string[] = $state([]);

	// Initialize from filters prop
	$effect.pre(() => {
		title = filters.title || '';
		hasTwoShot = filters.hasTwoShot || false;
		isFavorite = filters.isFavorite || false;
		startDate = filters.startDate || '';
		endDate = filters.endDate || '';
		selectedDays = filters.days || [];
	});

	const daysOfWeek = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

	onMount(async () => {
		try {
			isLoadingTitles = true;
			availableTitles = await ticketsStore.getAvailableTitles();
		} catch (e) {
			logger.error('Failed to load ticket titles', e, { context: 'HistoryFilter' });
		} finally {
			isLoadingTitles = false;
		}
	});

	function updateFilters() {
		const newFilters: import('$lib/types').TicketFilters = {};
		if (title) newFilters.title = title;
		if (hasTwoShot) newFilters.hasTwoShot = true;
		if (isFavorite) newFilters.isFavorite = true;
		if (startDate) newFilters.startDate = startDate;
		if (endDate) newFilters.endDate = endDate;
		if (selectedDays.length > 0) newFilters.days = selectedDays;

		onfilterChange?.(newFilters);
	}

	function toggleDay(day: string) {
		if (selectedDays.includes(day)) {
			selectedDays = selectedDays.filter((d) => d !== day);
		} else {
			selectedDays = [...selectedDays, day];
		}
		updateFilters();
	}

	function clearFilters() {
		title = '';
		hasTwoShot = false;
		isFavorite = false;
		startDate = '';
		endDate = '';
		selectedDays = [];
		updateFilters();
		showFilters = false;
	}

	function clickOutside(node: HTMLElement) {
		const handleClick = (event: MouseEvent) => {
			if (
				node &&
				!node.contains(event.target as Node) &&
				!filterButton?.contains(event.target as Node) &&
				!(event.target as Element).closest('[data-filter-toggle="true"]') &&
				!(event.target as Element).closest('[data-filter-card="true"]')
			) {
				showFilters = false;
			}
		};

		document.addEventListener('click', handleClick, true);

		return {
			destroy() {
				document.removeEventListener('click', handleClick, true);
			}
		};
	}

	let filterButton: HTMLButtonElement | undefined = $state();

	$effect(() => {
		activeFilterCount =
			(hasTwoShot ? 1 : 0) +
			(isFavorite ? 1 : 0) +
			(startDate ? 1 : 0) +
			(endDate ? 1 : 0) +
			selectedDays.length;
	});
</script>

<div class="flex flex-col gap-4 w-full relative">
	{#if !cardOnly}
		<div
			class={isSidebar
				? 'flex items-center gap-2 w-full'
				: 'ios-liquid-glass flex items-center gap-1 p-1 h-11 rounded-full w-full'}
		>
			<!-- Title Dropdown -->
			<div class="relative flex-1 min-w-0 group">
				<div
					class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 dark:text-zinc-400 pointer-events-none"
				>
					{#if isLoadingTitles}
						<div
							class="w-4 h-4 border-2 border-gray-300 border-t-red-500 rounded-full animate-spin"
						></div>
					{:else}
						<Search class="w-4 h-4" />
					{/if}
				</div>

				<select
					id="history-setlist-select"
					name="setlist"
					bind:value={title}
					onchange={updateFilters}
					class={isSidebar
						? 'w-full pl-9 pr-8 py-2 bg-black/[0.04] dark:bg-white/[0.07] border border-black/[0.07] dark:border-white/[0.1] rounded-full text-sm font-medium text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent transition-all appearance-none cursor-pointer'
						: 'w-full h-9 pl-9 pr-9 bg-transparent hover:bg-black/[0.04] dark:hover:bg-white/[0.07] rounded-full text-sm font-semibold text-gray-800 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500/40 transition-all appearance-none cursor-pointer'}
					aria-label={t('common.allSetlists') || 'All Setlists'}
				>
					<option value="">{t('common.allSetlists') || 'All Setlists'}</option>
					{#each availableTitles as t}
						<option value={t}>{t}</option>
					{/each}
				</select>

				<ChevronDown
					class="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none"
				/>
			</div>

			{#if !isSidebar}
				<div class="w-px h-5 bg-black/10 dark:bg-white/10 shrink-0"></div>
			{/if}

			<!-- Filter Toggle Button -->
			<button
				bind:this={filterButton}
				onclick={() => (showFilters = !showFilters)}
				data-filter-toggle="true"
				class={`flex items-center gap-2 px-3.5 h-9 rounded-full transition-all cursor-pointer relative font-bold text-xs shrink-0 ${
					isSidebar
						? showFilters || activeFilterCount > 0
							? 'bg-red-500/15 dark:bg-red-500/25 border border-red-500/25 text-red-600 dark:text-red-400'
							: 'bg-black/[0.04] dark:bg-white/[0.07] border border-black/[0.07] dark:border-white/[0.1] text-gray-600 dark:text-gray-300 hover:text-gray-900 dark:hover:text-white'
						: showFilters || activeFilterCount > 0
							? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
							: 'text-gray-700 dark:text-gray-200 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-red-600 dark:hover:text-red-400'
				}`}
				title="Advanced Filters"
			>
				<Filter class="w-4 h-4" />
				<span>{t('common.filters') || 'Filters'}</span>
				{#if activeFilterCount > 0}
					<span
						class="absolute -top-0.5 -right-0.5 flex h-2.5 w-2.5 items-center justify-center rounded-full bg-red-500"
					>
						<span
							class="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"
						></span>
						<span class="relative inline-flex rounded-full h-2 w-2 bg-red-500"></span>
					</span>
				{/if}
			</button>

			<!-- View Toggle -->
			{#if showViewToggle}
				{#if !isSidebar}
					<div
						class="w-px h-5 bg-black/10 dark:bg-white/10 shrink-0 {hideViewToggleOnMobile
							? 'hidden md:block'
							: ''}"
					></div>
				{/if}
				<div
					class={`flex items-center gap-0.5 shrink-0 ${
						isSidebar
							? 'bg-black/[0.04] dark:bg-white/[0.07] p-0.5 rounded-full border border-black/[0.07] dark:border-white/[0.1]'
							: ''
					} ${hideViewToggleOnMobile ? 'hidden md:flex' : ''}`}
				>
					<button
						onclick={() => (viewMode = 'GRID')}
						class={`w-9 h-9 flex items-center justify-center rounded-full transition-all cursor-pointer ${viewMode === 'GRID' ? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400' : 'text-gray-500 dark:text-zinc-400 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-gray-800 dark:hover:text-gray-200'}`}
						title="Grid View"
					>
						<LayoutGrid class="w-4 h-4" />
					</button>
					<button
						onclick={() => (viewMode = 'TABLE')}
						class={`w-9 h-9 flex items-center justify-center rounded-full transition-all cursor-pointer ${viewMode === 'TABLE' ? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400' : 'text-gray-500 dark:text-zinc-400 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] hover:text-gray-800 dark:hover:text-gray-200'}`}
						title="Table View"
					>
						<List class="w-4 h-4" />
					</button>
				</div>
			{/if}
		</div>
	{/if}

	<!-- Advanced Filters Panel -->
	{#if showFilters}
		<div
			use:clickOutside
			data-filter-card="true"
			transition:fly={{ y: -10, duration: 200 }}
			class={`ios-liquid-popover fixed md:absolute top-[72px] md:top-full left-3.5 right-3.5 md:left-auto md:right-0 mt-0 md:mt-2.5 p-4 rounded-[24px] flex flex-col gap-4 md:gap-5 z-[7000] 
                ${isSidebar ? 'md:left-0 md:right-0 w-auto' : 'md:w-auto md:min-w-[400px]'} 
                ${!isSidebar && dropdownPlacement === 'right' ? 'md:right-0' : 'md:left-0'}`}
		>
			<div
				class={`flex gap-4 ${isSidebar ? 'flex-col' : 'flex-col sm:flex-row sm:flex-wrap sm:items-center items-start'}`}
			>
				{#if cardOnly}
					<!-- Title Dropdown (Mobile Card Only) -->
					<div class="relative flex-1 w-full group">
						<div class="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500 pointer-events-none">
							{#if isLoadingTitles}
								<div
									class="w-4 h-4 border-2 border-gray-300 border-t-red-500 rounded-full animate-spin"
								></div>
							{:else}
								<Search class="w-4 h-4" />
							{/if}
						</div>

						<select
							id="history-mobile-setlist-select"
							name="setlist"
							bind:value={title}
							onchange={updateFilters}
							class="w-full pl-10 pr-10 py-2.5 bg-black/[0.04] dark:bg-white/[0.07] md:bg-gray-50 md:dark:bg-zinc-800/50 border border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 rounded-2xl md:rounded-xl text-sm font-bold text-gray-900 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500 focus:border-transparent transition-all appearance-none cursor-pointer"
							aria-label={t('common.allSetlists') || 'All Setlists'}
						>
							<option value="">{t('common.allSetlists') || 'All Setlists'}</option>
							{#each availableTitles as listTitle}
								<option value={listTitle}>{listTitle}</option>
							{/each}
						</select>

						<ChevronDown
							class="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none"
						/>
					</div>
				{/if}

				<!-- 2-Shot Toggle -->
				{#if showTwoShotToggle}
					<label
						for="filter-has-twoshot"
						class="flex items-center gap-3 cursor-pointer select-none group"
					>
						<div class="relative">
							<input
								id="filter-has-twoshot"
								name="has_two_shot"
								type="checkbox"
								class="sr-only"
								bind:checked={hasTwoShot}
								onchange={updateFilters}
							/>
							<div
								class={`w-10 h-6 rounded-full transition-colors ${hasTwoShot ? (isSidebar ? 'bg-red-500' : 'bg-red-500') : 'bg-gray-200 dark:bg-zinc-700 group-hover:bg-gray-300'}`}
							></div>
							<div
								class={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform shadow-sm ${hasTwoShot ? 'translate-x-4' : 'translate-x-0'}`}
							></div>
						</div>
						<span class="text-sm font-bold text-gray-700 dark:text-gray-300"
							>{t('common.hasTwoShot')}</span
						>
					</label>
				{/if}

				<label
					for="filter-is-favorite"
					class="flex items-center gap-3 cursor-pointer select-none group"
				>
					<div class="relative">
						<input
							id="filter-is-favorite"
							name="is_favorite"
							type="checkbox"
							class="sr-only"
							bind:checked={isFavorite}
							onchange={updateFilters}
						/>
						<div
							class={`w-10 h-6 rounded-full transition-colors ${isFavorite ? (isSidebar ? 'bg-red-500' : 'bg-red-500') : 'bg-gray-200 dark:bg-zinc-700 group-hover:bg-gray-300'}`}
						></div>
						<div
							class={`absolute top-1 left-1 bg-white w-4 h-4 rounded-full transition-transform shadow-sm ${isFavorite ? 'translate-x-4' : 'translate-x-0'}`}
						></div>
					</div>
					<span class="text-sm font-bold text-gray-700 dark:text-gray-300">
						{t('common.favorite') || 'Favorite'}
					</span>
				</label>

				<!-- Date Range -->
				<div class={isSidebar ? 'flex flex-col gap-2 w-full' : 'flex flex-col gap-1 w-full'}>
					{#if isSidebar}
						<div class="text-[10px] uppercase font-black text-gray-400 tracking-wider mb-0.5">
							{t('common.dateRange')}
						</div>
					{/if}
					<div
						class={isSidebar
							? 'flex flex-col items-stretch gap-2'
							: 'flex flex-row items-center gap-2 w-full'}
					>
						<!-- Start Date -->
						<div
							class={`flex items-center bg-black/[0.04] dark:bg-white/[0.07] md:bg-gray-50 md:dark:bg-zinc-800/50 border border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 rounded-2xl md:rounded-lg overflow-hidden flex-1 min-w-0 px-2.5 py-2 sm:px-3 sm:py-2 gap-1.5 sm:gap-2 transition-all focus-within:ring-2 focus-within:border-transparent ${isSidebar ? 'focus-within:ring-red-500' : 'focus-within:ring-red-500'}`}
						>
							<label
								for="filter-start-date"
								class="text-[9px] sm:text-[10px] font-bold text-gray-500 uppercase tracking-wider shrink-0 cursor-pointer"
								>{t('common.fromShort') || 'Dari'}</label
							>
							<div class="relative w-full flex items-center min-w-0">
								<input
									id="filter-start-date"
									name="start_date"
									type="date"
									bind:value={startDate}
									onchange={updateFilters}
									class="w-full min-w-0 pr-4 sm:pr-0 bg-transparent text-[10px] sm:text-xs font-medium text-gray-700 dark:text-gray-300 focus:outline-none cursor-pointer color-scheme-dark z-10"
									aria-label={t('common.fromShort') || 'Dari'}
								/>
								<Calendar
									class="absolute right-0 w-3 h-3 sm:w-3.5 sm:h-3.5 text-gray-400 pointer-events-none"
								/>
							</div>
						</div>

						<!-- End Date -->
						<div
							class={`flex items-center bg-black/[0.04] dark:bg-white/[0.07] md:bg-gray-50 md:dark:bg-zinc-800/50 border border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 rounded-2xl md:rounded-lg overflow-hidden flex-1 min-w-0 px-2.5 py-2 sm:px-3 sm:py-2 gap-1.5 sm:gap-2 transition-all focus-within:ring-2 focus-within:border-transparent ${isSidebar ? 'focus-within:ring-red-500' : 'focus-within:ring-red-500'}`}
						>
							<label
								for="filter-end-date"
								class="text-[9px] sm:text-[10px] font-bold text-gray-500 uppercase tracking-wider shrink-0 cursor-pointer"
								>{t('common.toShort') || 'Ke'}</label
							>
							<div class="relative w-full flex items-center min-w-0">
								<input
									id="filter-end-date"
									name="end_date"
									type="date"
									bind:value={endDate}
									onchange={updateFilters}
									class="w-full min-w-0 pr-4 sm:pr-0 bg-transparent text-[10px] sm:text-xs font-medium text-gray-700 dark:text-gray-300 focus:outline-none cursor-pointer color-scheme-dark z-10"
									aria-label={t('common.toShort') || 'Ke'}
								/>
								<Calendar
									class="absolute right-0 w-3 h-3 sm:w-3.5 sm:h-3.5 text-gray-400 pointer-events-none"
								/>
							</div>
						</div>
					</div>
				</div>
			</div>

			<!-- Days Selector -->
			<div class={isSidebar ? 'flex flex-col gap-2' : 'flex flex-col gap-1.5'}>
				{#if isSidebar}
					<div class="text-[10px] uppercase font-black text-gray-400 tracking-wider">
						{t('common.days')}
					</div>
				{/if}
				<div class={isSidebar ? 'grid grid-cols-4 gap-1.5' : 'flex flex-wrap gap-1.5'}>
					{#each daysOfWeek as day}
						<button
							onclick={() => toggleDay(day)}
							class={`transition-all cursor-pointer text-center font-bold px-3 py-1.5 border ${
								isSidebar ? 'rounded-lg text-[10px]' : 'rounded-full text-xs'
							} ${
								selectedDays.includes(day)
									? isSidebar
										? 'bg-red-500/15 dark:bg-red-500/20 border-red-500/30 text-red-600 dark:text-red-400'
										: 'bg-red-500/15 dark:bg-red-500/20 border-red-500/30 text-red-600 dark:text-red-400'
									: 'bg-black/[0.03] dark:bg-white/[0.05] md:bg-transparent border-black/[0.07] dark:border-white/[0.08] md:border-gray-100 md:dark:border-zinc-800 text-gray-600 dark:text-gray-300 hover:border-gray-200 hover:text-gray-800 dark:hover:text-gray-100'
							}`}
						>
							{isSidebar
								? t(`time.days.${day.toLowerCase()}`).substring(0, 3)
								: t(`time.days.${day.toLowerCase()}`)}
						</button>
					{/each}
				</div>
			</div>

			<!-- Clear Filters -->
			<div
				class={`flex justify-end pt-2.5 border-t border-black/[0.06] dark:border-white/[0.08] md:border-gray-50 md:dark:border-white/5 ${isSidebar ? '' : 'mt-1'}`}
			>
				<button
					onclick={clearFilters}
					class={`text-[10px] font-bold flex items-center gap-1 transition-colors uppercase tracking-wider cursor-pointer ${isSidebar ? 'text-gray-400 hover:text-red-500' : 'text-red-500 hover:text-red-600'}`}
				>
					<X class="w-3 h-3" />
					{t('common.clearFilters')}
				</button>
			</div>
		</div>
	{/if}
</div>

<style>
	input[type='date'].color-scheme-dark {
		color-scheme: light dark;
	}

	input[type='date']::-webkit-calendar-picker-indicator {
		cursor: pointer;
		opacity: 0;
		width: 100%;
		height: 100%;
		position: absolute;
		right: 0;
		top: 0;
		margin: 0;
		padding: 0;
	}
</style>
