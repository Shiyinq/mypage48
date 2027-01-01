<script lang="ts">
	import { Star, Crown, ChevronRight } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { OptimizedImage } from '$lib/components/common';

	const { t } = useTranslation();

	interface Props {
		/**
		 * Top Show Card component for dashboard
		 */
		title: string;
		count: number;
		setlist_id?: string | null;
		image: string | null;
		image_medium?: string | null;
		image_small?: string | null;
		blurHash?: string | null;
		loading?: boolean;
	}

	let {
		title,
		count,
		setlist_id,
		image,
		image_medium,
		image_small,
		blurHash,
		loading = false
	}: Props = $props();
</script>

<div
	class="rounded-3xl relative overflow-hidden group hover:shadow-lg transition-all duration-300 flex flex-col h-full border backdrop-blur-xl bg-gradient-to-br from-red-100/80 via-red-50/50 to-red-100/40 dark:from-red-500/15 dark:via-red-500/5 dark:to-red-600/10 border-red-200/70 dark:border-red-400/25 shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(239,68,68,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(239,68,68,0.4)]"
>
	<div class="p-5 pb-0 flex justify-between items-start">
		<div class="flex items-center gap-2 text-red-500">
			<div
				class="p-1.5 bg-gradient-to-br from-red-400 to-red-600 rounded-lg border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]"
			>
				<Star class="w-4 h-4 text-white fill-white" />
			</div>
			<span class="font-bold text-xs tracking-wider text-red-500 dark:text-red-400 uppercase"
				>{t('dashboard.theater.topShow')}</span
			>
		</div>
		<Crown class="w-5 h-5 text-yellow-400 fill-current" />
	</div>
	<div class="p-5 flex items-center gap-4">
		{#if loading}
			<!-- Skeleton Loading -->
			<div
				class="w-14 h-14 rounded-full bg-gray-200 dark:bg-zinc-700 animate-pulse flex-shrink-0"
			></div>
			<div class="min-w-0 flex-1">
				<div class="h-2 w-16 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse mb-2"></div>
				<div class="h-5 w-28 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse mb-1"></div>
				<div class="h-3 w-12 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
			</div>
		{:else}
			<div
				class="w-14 h-14 rounded-full p-0.5 bg-gradient-to-tr from-rose-400 via-pink-500 to-red-500 flex-shrink-0"
			>
				<div
					class={`w-full h-full rounded-full border-2 overflow-hidden flex items-center justify-center ${image ? 'border-white dark:border-gray-800 bg-white dark:bg-gray-800' : 'border-white/40 bg-gradient-to-br from-red-400 to-red-600 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5)]'}`}
				>
					{#if image}
						<OptimizedImage
							src={image}
							srcMedium={image_medium}
							srcSmall={image_small}
							{blurHash}
							alt={title}
							class="w-full h-full"
							sizes="56px"
						/>
					{:else}
						<Star class="w-6 h-6 text-white" />
					{/if}
				</div>
			</div>
			<div class="min-w-0">
				<p class="text-[10px] font-bold text-gray-400 uppercase tracking-wider">
					{t('dashboard.theater.mostWatched')}
				</p>
				<h3
					class={`font-black text-themed leading-none mb-0.5 truncate ${title.length > 15 ? 'text-sm' : 'text-lg'}`}
					{title}
				>
					{title}
				</h3>
				<p class="text-sm font-bold text-red-500">
					{count}
					{t('shows.unit')}
				</p>
			</div>
		{/if}
	</div>
	{#if loading}
		<div
			class="mt-auto border-t border-red-100 dark:border-red-800/30 p-3 w-full flex justify-center"
		>
			<div class="h-4 w-24 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
		</div>
	{:else}
		<a
			href={setlist_id ? `/theater/${setlist_id}` : '/theater'}
			class="mt-auto border-t border-red-100 dark:border-red-800/30 p-3 w-full text-center text-xs font-bold text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/30 transition-colors flex items-center justify-center gap-1 relative z-20 cursor-pointer"
		>
			{t('common.viewDetails')}
			<ChevronRight class="w-3 h-3" />
		</a>
	{/if}
</div>
