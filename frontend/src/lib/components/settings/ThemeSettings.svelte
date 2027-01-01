<script lang="ts">
	import { showToast } from '$lib/stores';
	import { theme, setTheme } from '$lib/stores';
	import type { Theme } from '$lib/stores/theme.svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { Sun, Moon, Monitor, Check } from 'lucide-svelte';

	const { t } = useTranslation();

	const themeOptions: { value: Theme; icon: typeof Sun; bgClass: string; textClass: string }[] = [
		{
			value: 'light',
			icon: Sun,
			bgClass:
				'bg-gradient-to-br from-orange-400 to-orange-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(249,115,22,0.45)]',
			textClass: 'text-white'
		},
		{
			value: 'dark',
			icon: Moon,
			bgClass:
				'bg-gradient-to-br from-indigo-400 to-indigo-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(99,102,241,0.45)]',
			textClass: 'text-white'
		},
		{
			value: 'auto',
			icon: Monitor,
			bgClass:
				'bg-gradient-to-br from-slate-500 to-slate-700 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(100,116,139,0.45)]',
			textClass: 'text-white'
		}
	];

	const handleThemeChange = (newTheme: Theme) => {
		setTheme(newTheme);
		showToast(t('common.success'), 'success');
	};
</script>

<div class="ios-liquid-glass p-6 rounded-3xl relative">
	<div class="flex items-center gap-3 mb-4">
		<div
			class="w-10 h-10 rounded-xl bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] flex items-center justify-center"
		>
			<Sun class="w-5 h-5 text-white" />
		</div>
		<div>
			<h3 class="text-lg font-bold text-gray-900 dark:text-gray-100">
				{t('settings.theme.title')}
			</h3>
			<p class="text-xs text-gray-500 dark:text-gray-400">{t('settings.theme.subtitle')}</p>
		</div>
	</div>

	<div class="grid grid-cols-1 md:grid-cols-3 gap-3">
		{#each themeOptions as option}
			<button
				onclick={() => handleThemeChange(option.value)}
				class="p-4 rounded-2xl border-2 transition-all flex md:flex-col items-center justify-between md:justify-center gap-3 cursor-pointer {theme.value ===
				option.value
					? 'border-red-500 bg-red-50/50 dark:bg-red-900/20 shadow-sm'
					: 'border-gray-100 dark:border-zinc-700 bg-white dark:bg-zinc-900 hover:border-gray-200 dark:hover:border-zinc-600 hover:bg-gray-50 dark:hover:bg-zinc-800'}"
			>
				<div class="flex items-center md:flex-col gap-3 md:gap-2">
					<div
						class="w-10 h-10 rounded-xl {option.bgClass} flex items-center justify-center flex-shrink-0"
					>
						<option.icon class="w-5 h-5 {option.textClass}" />
					</div>
					<div class="text-left md:text-center">
						<p class="font-bold text-sm text-gray-800 dark:text-gray-200">
							{t(`settings.theme.${option.value}`)}
						</p>
						<p
							class="text-[10px] text-gray-500 dark:text-gray-400 leading-tight mt-0.5 max-w-[120px] md:max-w-none"
						>
							{t(`settings.theme.${option.value}Description`)}
						</p>
					</div>
				</div>

				<div class="flex-shrink-0">
					{#if theme.value === option.value}
						<div
							class="w-6 h-6 rounded-full bg-red-500 flex items-center justify-center shadow-sm shadow-red-500/20"
						>
							<Check class="w-3.5 h-3.5 text-white" />
						</div>
					{:else}
						<div
							class="w-6 h-6 rounded-full border-2 border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-zinc-800"
						></div>
					{/if}
				</div>
			</button>
		{/each}
	</div>
</div>
