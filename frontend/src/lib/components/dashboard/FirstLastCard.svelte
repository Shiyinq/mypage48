<script lang="ts">
	import { Calendar, Maximize2, Star, Camera } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { OptimizedImage } from '$lib/components/common';

	const { t } = useTranslation();

	interface Props {
		title: string;
		type: 'theater' | 'twoShot';
		loading?: boolean;
		onExpand: () => void;
		first: {
			image?: string | null;
			image_medium?: string | null;
			image_small?: string | null;
			blurHash?: string | null;
			title: string;
			subtitle?: string | null;
			date: string;
			detail?: string;
		} | null;
		last: {
			image?: string | null;
			image_medium?: string | null;
			image_small?: string | null;
			blurHash?: string | null;
			title: string;
			subtitle?: string | null;
			date: string;
			detail?: string;
		} | null;
	}

	let { title, type, loading = false, onExpand, first, last }: Props = $props();

	let theme = $derived(type === 'theater' ? 'accent' : 'pink');
	let PlaceholderIcon = $derived(type === 'theater' ? Star : Camera);

	let themeClasses = $derived(
		theme === 'accent'
			? {
					bg: 'bg-gradient-to-br from-red-100/80 via-red-50/50 to-red-100/40 dark:from-red-500/15 dark:via-red-500/5 dark:to-red-600/10',
					border: 'border-red-200/70 dark:border-red-400/25',
					glow: 'shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(239,68,68,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(239,68,68,0.4)]',
					iconBg:
						'bg-gradient-to-br from-red-400 to-red-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)]',
					text: 'text-red-500',
					textLight: 'text-red-400',
					hoverText: 'hover:text-red-600 dark:hover:text-red-300',
					hoverBg: 'hover:bg-red-100 dark:hover:bg-red-800/30',
					date: 'text-red-600 dark:text-red-400',
					divider: 'bg-red-200 dark:bg-red-800/30',
					placeholderText: 'text-red-300',
					placeholderBg: 'bg-white/60 dark:bg-white/5',
					placeholderEmptyBg: 'bg-white/40 dark:bg-white/5',
					placeholderEmptyText: 'text-red-200 dark:text-red-800/30',
					label: 'text-gray-400'
				}
			: {
					bg: 'bg-gradient-to-br from-pink-100/80 via-pink-50/50 to-pink-100/40 dark:from-pink-500/15 dark:via-pink-500/5 dark:to-pink-600/10',
					border: 'border-pink-200/70 dark:border-pink-400/25',
					glow: 'shadow-[inset_0_1px_0_rgba(255,255,255,0.7),0_10px_25px_-12px_rgba(236,72,153,0.35)] dark:shadow-[inset_0_1px_0_rgba(255,255,255,0.1),0_10px_25px_-12px_rgba(236,72,153,0.4)]',
					iconBg:
						'bg-gradient-to-br from-pink-400 to-pink-600 text-white border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)]',
					text: 'text-pink-400', // Note: 2shot uses pink-400 in code
					textLight: 'text-pink-300',
					hoverText: 'hover:text-pink-500 dark:hover:text-pink-300',
					hoverBg: 'hover:bg-pink-50 dark:hover:bg-pink-800/30',
					date: 'text-pink-400',
					divider: 'bg-pink-200 dark:bg-pink-800/30',
					placeholderText: 'text-pink-300',
					placeholderBg: 'bg-white/60 dark:bg-white/5',
					placeholderEmptyBg: 'bg-white/40 dark:bg-white/5',
					placeholderEmptyText: 'text-pink-200 dark:text-pink-800/30',
					label: 'text-gray-400'
				}
	);

	let labels = $derived(
		type === 'theater'
			? { first: t('dashboard.theater.first'), last: t('dashboard.theater.last') }
			: { first: t('dashboard.twoShot.first'), last: t('dashboard.twoShot.last') }
	);
</script>

<div
	class={`rounded-3xl p-5 relative overflow-hidden group hover:shadow-lg transition-all duration-300 sm:col-span-2 border backdrop-blur-xl ${themeClasses.bg} ${themeClasses.border} ${themeClasses.glow}`}
>
	<div class="flex justify-between items-start mb-4">
		<div class={`flex items-center gap-2 ${themeClasses.text}`}>
			<div class={`p-1.5 rounded-lg ${themeClasses.iconBg}`}>
				<Calendar class="w-4 h-4" />
			</div>
			<span class="font-bold text-xs tracking-wider text-gray-800 dark:text-gray-100">
				{title}
			</span>
		</div>
		<button
			onclick={onExpand}
			class={`p-2 -mr-2 -mt-2 ${themeClasses.textLight} ${themeClasses.hoverText} ${themeClasses.hoverBg} rounded-full transition-colors cursor-pointer`}
			title="View Fullscreen"
		>
			<Maximize2 class="w-4 h-4" />
		</button>
	</div>

	{#if loading}
		<div class="grid grid-cols-2 gap-4">
			{#each Array(2)}
				<div class="space-y-2">
					<div class="h-3 w-12 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
					<div class="h-5 w-24 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
					<div class="h-3 w-20 bg-gray-200 dark:bg-zinc-700 rounded animate-pulse"></div>
				</div>
			{/each}
		</div>
	{:else}
		<div class="grid grid-cols-1 sm:grid-cols-2 gap-4 relative">
			<div
				class={`hidden sm:block absolute left-1/2 top-0 bottom-0 w-px ${themeClasses.divider}`}
			></div>

			<div class="flex items-start gap-3">
				{#if first}
					<div
						class={`w-12 h-16 rounded-lg overflow-hidden flex-shrink-0 shadow-sm border ${themeClasses.border} ${themeClasses.placeholderBg}`}
					>
						{#if first.image}
							<OptimizedImage
								src={first.image}
								srcMedium={first.image_medium}
								srcSmall={first.image_small}
								blurHash={first.blurHash}
								alt={first.title}
								class="w-full h-full"
								sizes="48px"
							/>
						{:else}
							<div
								class={`w-full h-full flex items-center justify-center ${themeClasses.placeholderText}`}
							>
								<PlaceholderIcon class="w-4 h-4" />
							</div>
						{/if}
					</div>
					<div class="min-w-0 flex-1">
						<p
							class={`text-[10px] font-bold uppercase tracking-wider mb-0.5 ${themeClasses.label}`}
						>
							{labels.first}
						</p>
						<p class="font-bold text-themed text-sm leading-tight truncate">
							{first.title}
						</p>
						<p class={`text-xs font-bold ${themeClasses.date}`}>
							{first.date}
						</p>
						<p class="text-[10px] text-gray-500 mt-0.5">{first.detail || '-'}</p>
					</div>
				{:else}
					<div
						class={`w-12 h-16 rounded-lg overflow-hidden flex-shrink-0 shadow-sm border ${themeClasses.border} ${themeClasses.placeholderEmptyBg}`}
					>
						<div
							class={`w-full h-full flex items-center justify-center ${themeClasses.placeholderEmptyText}`}
						>
							<PlaceholderIcon class="w-4 h-4" />
						</div>
					</div>
					<div class="min-w-0 flex-1">
						<p
							class={`text-[10px] font-bold uppercase tracking-wider mb-0.5 ${themeClasses.label}`}
						>
							{labels.first}
						</p>
						<p class="font-bold text-themed text-sm leading-tight truncate">-</p>
						<p class={`text-xs font-bold ${themeClasses.date}`}>-</p>
						<p class="text-[10px] text-gray-500 mt-0.5">-</p>
					</div>
				{/if}
			</div>

			<div class="flex items-start gap-3 relative sm:pl-2 sm:justify-self-end">
				{#if last}
					<div
						class={`w-12 h-16 rounded-lg overflow-hidden flex-shrink-0 shadow-sm border ${themeClasses.border} ${themeClasses.placeholderBg}`}
					>
						{#if last.image}
							<OptimizedImage
								src={last.image}
								srcMedium={last.image_medium}
								srcSmall={last.image_small}
								blurHash={last.blurHash}
								alt={last.title}
								class="w-full h-full"
								sizes="48px"
							/>
						{:else}
							<div
								class={`w-full h-full flex items-center justify-center ${themeClasses.placeholderText}`}
							>
								<PlaceholderIcon class="w-4 h-4" />
							</div>
						{/if}
					</div>
					<div class="min-w-0 flex-1">
						<p
							class={`text-[10px] font-bold uppercase tracking-wider mb-0.5 ${themeClasses.label}`}
						>
							{labels.last}
						</p>
						<p class="font-bold text-themed text-sm leading-tight truncate">
							{last.title}
						</p>
						<p class={`text-xs font-bold ${themeClasses.date}`}>
							{last.date}
						</p>
						<p class="text-[10px] text-gray-500 mt-0.5">{last.detail || '-'}</p>
					</div>
				{:else}
					<div
						class={`w-12 h-16 rounded-lg overflow-hidden flex-shrink-0 shadow-sm border ${themeClasses.border} ${themeClasses.placeholderEmptyBg}`}
					>
						<div
							class={`w-full h-full flex items-center justify-center ${themeClasses.placeholderEmptyText}`}
						>
							<PlaceholderIcon class="w-4 h-4" />
						</div>
					</div>
					<div class="min-w-0 flex-1">
						<p
							class={`text-[10px] font-bold uppercase tracking-wider mb-0.5 ${themeClasses.label}`}
						>
							{labels.last}
						</p>
						<p class="font-bold text-themed text-sm leading-tight truncate">-</p>
						<p class={`text-xs font-bold ${themeClasses.date}`}>-</p>
						<p class="text-[10px] text-gray-500 mt-0.5">-</p>
					</div>
				{/if}
			</div>
		</div>
	{/if}
</div>
