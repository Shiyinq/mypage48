<script lang="ts">
	import { Calendar, ChevronDown } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { MONTHS } from '$lib/constants/time';

	const { t } = useTranslation();

	interface Props {
		isAllData: boolean;
		selectedYear: number;
		startMonth: number;
		endMonth: number;
		availableYears: number[];
	}

	let {
		isAllData = $bindable(),
		selectedYear = $bindable(),
		startMonth = $bindable(),
		endMonth = $bindable(),
		availableYears
	}: Props = $props();
</script>

<div
	class="ios-liquid-popover-mobile p-4 md:bg-white md:dark:bg-zinc-900 md:border md:border-gray-200 md:dark:border-zinc-700 rounded-[24px] md:rounded-xl md:shadow-lg flex flex-col gap-3.5 md:gap-4"
>
	<!-- All Data Toggle -->
	<label
		class="flex items-center justify-between sm:justify-start gap-3 cursor-pointer select-none"
	>
		<span class="text-sm font-bold text-gray-800 dark:text-gray-100 sm:order-2">
			{t('common.allData')}
		</span>
		<div class="relative sm:order-1">
			<input type="checkbox" class="sr-only" bind:checked={isAllData} />
			<div
				class={`w-11 h-6 rounded-full transition-colors ${isAllData ? 'bg-red-500' : 'bg-black/[0.12] dark:bg-white/[0.16]'}`}
			></div>
			<div
				class={`absolute top-0.5 left-0.5 bg-white w-5 h-5 rounded-full shadow-sm transition-transform ${isAllData ? 'translate-x-5' : 'translate-x-0'}`}
			></div>
		</div>
	</label>

	<!-- Date Selection -->
	<div
		class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 sm:gap-2 {isAllData
			? 'opacity-50 pointer-events-none'
			: ''}"
	>
		<!-- Year Select -->
		<div class="relative group w-full sm:w-1/3 sm:min-w-[100px]">
			<select
				bind:value={selectedYear}
				disabled={isAllData}
				class="w-full appearance-none bg-black/[0.04] dark:bg-white/[0.07] md:bg-white md:dark:bg-zinc-800 border border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 pl-9 pr-8 py-2.5 sm:py-2 rounded-2xl md:rounded-lg text-sm font-semibold text-gray-800 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500 cursor-pointer transition-colors disabled:cursor-not-allowed"
			>
				{#each availableYears as y}
					<option value={y}>{y}</option>
				{/each}
			</select>
			<Calendar
				class="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 group-hover:text-red-500 transition-colors pointer-events-none"
			/>
			<ChevronDown
				class="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400 pointer-events-none group-hover:text-red-500 transition-colors"
			/>
		</div>

		<!-- Months Range -->
		<div
			class="flex items-center bg-black/[0.04] dark:bg-white/[0.07] md:bg-white md:dark:bg-zinc-800 border border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 rounded-2xl md:rounded-lg md:shadow-sm w-full sm:w-2/3 overflow-hidden"
		>
			<div
				class="relative group flex-1 border-r border-black/[0.07] dark:border-white/[0.1] md:border-gray-200 md:dark:border-zinc-700 hover:bg-black/[0.03] dark:hover:bg-white/[0.06] transition-colors flex items-center"
			>
				<span
					class="absolute left-3 text-[10px] font-bold text-gray-400 uppercase tracking-wider pointer-events-none group-hover:text-red-500 transition-colors"
					>{t('common.fromShort')}</span
				>
				<select
					bind:value={startMonth}
					disabled={isAllData}
					class="w-full appearance-none bg-transparent pl-12 pr-7 py-2.5 sm:py-2 text-sm font-semibold text-gray-800 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500 cursor-pointer disabled:cursor-not-allowed transition-colors"
				>
					{#each MONTHS as m, i}
						<option value={i}>{t(`time.monthsShort.${m.substring(0, 3).toLowerCase()}`)}</option>
					{/each}
				</select>
				<ChevronDown
					class="absolute right-2.5 w-4 h-4 text-gray-400 pointer-events-none group-hover:text-red-500 transition-colors"
				/>
			</div>
			<div
				class="relative group flex-1 hover:bg-black/[0.03] dark:hover:bg-white/[0.06] transition-colors flex items-center"
			>
				<span
					class="absolute left-3 text-[10px] font-bold text-gray-400 uppercase tracking-wider pointer-events-none group-hover:text-red-500 transition-colors"
					>{t('common.toShort')}</span
				>
				<select
					bind:value={endMonth}
					disabled={isAllData}
					class="w-full appearance-none bg-transparent pl-10 pr-7 py-2.5 sm:py-2 text-sm font-semibold text-gray-800 dark:text-gray-100 focus:outline-none focus:ring-2 focus:ring-red-500 cursor-pointer disabled:cursor-not-allowed transition-colors"
				>
					{#each MONTHS as m, i}
						<option value={i}>{t(`time.monthsShort.${m.substring(0, 3).toLowerCase()}`)}</option>
					{/each}
				</select>
				<ChevronDown
					class="absolute right-2.5 w-4 h-4 text-gray-400 pointer-events-none group-hover:text-red-500 transition-colors"
				/>
			</div>
		</div>
	</div>
</div>
