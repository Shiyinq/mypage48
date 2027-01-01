<script lang="ts">
	import { Info, Sparkles } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';

	interface Level {
		current: string;
		xp: number;
		nextLevelXp: number;
		nextRankTitle: string;
	}

	interface Props {
		level: Level;
		progressPercent: number;
		loading?: boolean;
	}

	let { level, progressPercent, loading = true }: Props = $props();

	const { t } = useTranslation();

	const rankTitleToId: Record<string, string> = {
		'First Step': 'first_show',
		'Regular Visitor': 'regular_visitor',
		'Dedicated Fan': 'dedicated_fan_50',
		'Century Club': 'century_club_100',
		'Theater Icon': 'theater_icon_150',
		'Legendary Wota': 'legendary_wota_200',
		'Theater Kami': 'theater_kami_300',
		'Absolute Legend': 'absolute_legend_500',
		'Super Fan': 'super_fan',
		'Mega Fan': 'mega_fan',
		'Ultra Fan': 'ultra_fan',
		'Theater Enthusiast': 'theater_enthusiast',
		'Theater Veteran': 'theater_veteran',
		'Theater Legend': 'theater_legend',
		'Elite Seat': 'elite_row',
		'Back Row Warrior': 'back_row_warrior',
		'Seat Explorer': 'seat_explorer',
		'Top Supporter': 'supporter'
	};

	function translateRank(title: string): string {
		const id = rankTitleToId[title];
		if (id) {
			const key = `achievements.items.${id}.title`;
			const translated = t(key);
			return translated !== key ? translated : title;
		}
		return title;
	}
</script>

<div class="ios-liquid-glass p-4 sm:p-6 rounded-3xl relative">
	<div class="flex justify-between items-end gap-2 mb-2">
		<div class="min-w-0">
			<div class="flex items-center gap-1.5 mb-0.5">
				<p
					class="text-[10px] sm:text-xs font-bold text-gray-400 dark:text-gray-500 uppercase truncate"
				>
					{t('profile.level.currentRank')}
				</p>
				<button
					type="button"
					class="relative group flex-shrink-0 focus:outline-none"
					aria-label="Information"
				>
					<Info
						class="w-3 h-3 sm:w-3.5 sm:h-3.5 text-gray-300 cursor-help group-hover:text-red-400 group-focus:text-red-400 transition-colors"
					/>
					<div
						class="absolute left-1/2 -translate-x-1/2 bottom-full mb-2 px-2.5 py-1 bg-gray-800 text-white text-[10px] font-medium rounded-md shadow-lg opacity-0 group-hover:opacity-100 group-focus:opacity-100 transition-all pointer-events-none whitespace-nowrap z-20"
					>
						1 XP = 1 Show
						<div
							class="absolute left-1/2 -translate-x-1/2 top-full w-0 h-0 border-4 border-transparent border-t-gray-800"
						></div>
					</div>
				</button>
			</div>
			{#if loading}
				<div
					class="h-6 sm:h-8 w-24 sm:w-32 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse mt-1"
				></div>
			{:else}
				<h3 class="text-xl sm:text-2xl font-black idol-text-gradient truncate">
					{translateRank(level.current)}
				</h3>
			{/if}
		</div>
		<div class="text-right flex-shrink min-w-0">
			{#if loading}
				<div
					class="h-3 w-12 sm:w-16 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse ml-auto"
				></div>
			{:else}
				<p class="text-[10px] sm:text-xs font-bold text-gray-500 dark:text-gray-400">
					<span class="text-red-600">{level.xp}</span> / {level.nextLevelXp} XP
				</p>
			{/if}
		</div>
	</div>

	{#if loading}
		<div
			class="h-2.5 sm:h-3 w-full bg-gray-200 dark:bg-zinc-700 rounded-full animate-pulse mb-4"
		></div>
		<div class="h-9 w-full bg-gray-200 dark:bg-zinc-700 rounded-lg animate-pulse"></div>
	{:else}
		<!-- Progress Bar -->
		<div
			class="h-3 w-full bg-gray-100 dark:bg-zinc-800 rounded-full overflow-hidden shadow-inner mb-4"
		>
			<div class="h-full idol-gradient rounded-full relative" style="width: {progressPercent}%">
				<div
					class="absolute inset-0 bg-[linear-gradient(45deg,rgba(255,255,255,0.2)_25%,transparent_25%,transparent_50%,rgba(255,255,255,0.2)_50%,rgba(255,255,255,0.2)_75%,transparent_75%,transparent)] bg-[length:1rem_1rem] animate-[pulse_1s_linear_infinite]"
				></div>
			</div>
		</div>

		<div
			class="flex items-center gap-2 text-xs text-gray-500 dark:text-gray-400 font-medium bg-gray-50 dark:bg-zinc-800 p-2 rounded-lg border border-gray-100 dark:border-zinc-700"
		>
			<Sparkles class="w-3.5 h-3.5 text-yellow-500" />
			<span>
				<span class="font-bold text-gray-700 dark:text-gray-200"
					>{level.nextLevelXp - level.xp} XP</span
				>
				{t('profile.level.needed')}
				{t('profile.level.for')}
				<span class="font-bold text-gray-700 dark:text-gray-200"
					>{translateRank(level.nextRankTitle)}</span
				>
			</span>
		</div>
	{/if}
</div>
