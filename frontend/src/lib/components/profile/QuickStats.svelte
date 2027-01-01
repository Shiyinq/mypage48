<script lang="ts">
	import { Camera, PlaySquare, Star, Trophy } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';

	interface Props {
		totalShows: number;
		totalAchievements: number;
		totalTwoShots: number;
		totalLiveWatched: number;
		loading?: boolean;
	}

	let {
		totalShows,
		totalAchievements,
		totalTwoShots,
		totalLiveWatched,
		loading = true
	}: Props = $props();

	const { t } = useTranslation();
</script>

<div class="grid grid-cols-2 gap-4">
	<div
		class="ios-liquid-glass p-4 rounded-3xl flex flex-col items-center justify-center text-center"
	>
		<div
			class="w-8 h-8 rounded-lg bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)] flex items-center justify-center mb-2"
		>
			<Trophy class="w-4 h-4 text-white" />
		</div>
		{#if loading}
			<span class="inline-block w-10 h-7 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></span>
		{:else}
			<span class="text-2xl font-black text-themed">{totalShows}</span>
		{/if}
		<span class="text-[10px] font-bold text-gray-400 uppercase"
			>{t('profile.stats.totalShows')}</span
		>
	</div>
	<div
		class="ios-liquid-glass p-4 rounded-3xl flex flex-col items-center justify-center text-center"
	>
		<div
			class="w-8 h-8 rounded-lg bg-gradient-to-br from-amber-400 to-amber-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(245,158,11,0.45)] flex items-center justify-center mb-2"
		>
			<Star class="w-4 h-4 text-white fill-white" />
		</div>
		{#if loading}
			<span class="inline-block w-10 h-7 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></span>
		{:else}
			<span class="text-2xl font-black text-themed">{totalAchievements}</span>
		{/if}
		<span class="text-[10px] font-bold text-gray-400 uppercase"
			>{t('profile.stats.achievements')}</span
		>
	</div>
	<div
		class="ios-liquid-glass p-4 rounded-3xl flex flex-col items-center justify-center text-center"
	>
		<div
			class="w-8 h-8 rounded-lg bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] flex items-center justify-center mb-2"
		>
			<Camera class="w-4 h-4 text-white" />
		</div>
		{#if loading}
			<span class="inline-block w-10 h-7 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></span>
		{:else}
			<span class="text-2xl font-black text-themed">{totalTwoShots}</span>
		{/if}
		<span class="text-[10px] font-bold text-gray-400 uppercase"
			>{t('profile.stats.totalTwoShots')}</span
		>
	</div>
	<div
		class="ios-liquid-glass p-4 rounded-3xl flex flex-col items-center justify-center text-center"
	>
		<div
			class="w-8 h-8 rounded-lg bg-gradient-to-br from-blue-400 to-blue-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(59,130,246,0.45)] flex items-center justify-center mb-2"
		>
			<PlaySquare class="w-4 h-4 text-white" />
		</div>
		{#if loading}
			<span class="inline-block w-10 h-7 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></span>
		{:else}
			<span class="text-2xl font-black text-themed">{totalLiveWatched}</span>
		{/if}
		<span class="text-[10px] font-bold text-gray-400 uppercase"
			>{t('profile.stats.totalLiveWatched')}</span
		>
	</div>
</div>
