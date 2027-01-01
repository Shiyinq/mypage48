<script lang="ts">
	import { Calendar, History, DollarSign, Armchair } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { formatDate } from '$lib/i18n';
	import type { Ticket } from '$lib/types';

	interface ShowStats {
		first: Ticket;
		last: Ticket;
		avgPrice: number;
		topRow: string;
		totalSpent: number;
	}

	interface Props {
		stats: ShowStats;
	}

	let { stats }: Props = $props();

	const { t } = useTranslation();
</script>

<div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
	<!-- First Seen -->
	<div
		class="ios-liquid-glass p-4 rounded-2xl flex items-center gap-4 border-l-4 border-l-blue-400 dark:border-l-blue-500"
	>
		<div
			class="p-2 bg-gradient-to-br from-blue-400 to-blue-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(59,130,246,0.45)] text-white rounded-lg"
		>
			<Calendar class="w-5 h-5" />
		</div>
		<div>
			<p class="text-[10px] text-gray-400 dark:text-gray-500 font-bold uppercase tracking-wider">
				{t('shows.firstAttended')}
			</p>
			<p class="font-bold text-gray-800 dark:text-gray-200 text-sm">
				{formatDate(stats.first.event.date, {
					day: 'numeric',
					month: 'short',
					year: '2-digit'
				})}
			</p>
		</div>
	</div>

	<!-- Last Seen -->
	<div
		class="ios-liquid-glass p-4 rounded-2xl flex items-center gap-4 border-l-4 border-l-purple-400 dark:border-l-purple-500"
	>
		<div
			class="p-2 bg-gradient-to-br from-purple-400 to-purple-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(168,85,247,0.45)] text-white rounded-lg"
		>
			<History class="w-5 h-5" />
		</div>
		<div>
			<p class="text-[10px] text-gray-400 dark:text-gray-500 font-bold uppercase tracking-wider">
				{t('shows.lastAttended')}
			</p>
			<p class="font-bold text-gray-800 dark:text-gray-200 text-sm">
				{formatDate(stats.last.event.date, {
					day: 'numeric',
					month: 'short',
					year: '2-digit'
				})}
			</p>
		</div>
	</div>

	<!-- Avg Price -->
	<div
		class="ios-liquid-glass p-4 rounded-2xl flex items-center gap-4 border-l-4 border-l-emerald-400 dark:border-l-emerald-500"
	>
		<div
			class="p-2 bg-gradient-to-br from-emerald-400 to-emerald-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(16,185,129,0.45)] text-white rounded-lg"
		>
			<DollarSign class="w-5 h-5" />
		</div>
		<div>
			<p class="text-[10px] text-gray-400 dark:text-gray-500 font-bold uppercase tracking-wider">
				{t('shows.avgPrice')}
			</p>
			<p class="font-bold text-gray-800 dark:text-gray-200 text-sm">
				{new Intl.NumberFormat('id-ID', {
					style: 'currency',
					currency: 'IDR',
					maximumFractionDigits: 0,
					notation: 'compact'
				}).format(stats.avgPrice)}
			</p>
		</div>
	</div>

	<!-- Top Row -->
	<div
		class="ios-liquid-glass p-4 rounded-2xl flex items-center gap-4 border-l-4 border-l-orange-400 dark:border-l-orange-500"
	>
		<div
			class="p-2 bg-gradient-to-br from-orange-400 to-orange-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(249,115,22,0.45)] text-white rounded-lg"
		>
			<Armchair class="w-5 h-5" />
		</div>
		<div>
			<p class="text-[10px] text-gray-400 dark:text-gray-500 font-bold uppercase tracking-wider">
				{t('shows.topRow')}
			</p>
			<p class="font-bold text-gray-800 dark:text-gray-200 text-sm">
				{t('shows.row')}
				{stats.topRow}
			</p>
		</div>
	</div>
</div>
