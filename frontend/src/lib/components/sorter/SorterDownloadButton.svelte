<script lang="ts">
	import { ImageDown, LoaderCircle, Sun, Moon, Download } from 'lucide-svelte';
	import { fly } from 'svelte/transition';
	import { tick } from 'svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { showToast } from '$lib/stores';
	import { logger } from '$lib/utils/logger';
	import {
		buildSorterScreenshotFilename,
		captureSorterScreenshot,
		type ScreenshotTheme,
		type SorterLayoutMode
	} from '$lib/utils/sorterScreenshot';

	interface Props {
		targetEl: HTMLElement | undefined;
		title: string;
		layoutMode?: SorterLayoutMode;
		onBeforeCapture?: () => void | Promise<void>;
	}

	let { targetEl, title, layoutMode = 'card', onBeforeCapture }: Props = $props();

	const { t } = useTranslation();

	let menuRef: HTMLDivElement | undefined = $state();
	let isCapturing = $state(false);
	let showMenu = $state(false);

	async function handleCapture(theme: ScreenshotTheme) {
		if (!targetEl || isCapturing) return;
		showMenu = false;
		isCapturing = true;
		try {
			// Close any open inline edit inputs before capture (preserving current card flip states)
			await onBeforeCapture?.();
			await tick();
			// Let the dropdown close & DOM updates settle before cloning
			await new Promise((resolve) => setTimeout(resolve, 220));

			const filename = buildSorterScreenshotFilename(title, layoutMode, theme);
			await captureSorterScreenshot(targetEl, filename, { theme, layoutMode });
			showToast(t('wrapped.screenshot.success'), 'success');
		} catch (error) {
			logger.error('Failed to capture sorter screenshot', error, {
				context: 'SorterDownloadButton'
			});
			showToast(t('wrapped.screenshot.error'), 'error');
		} finally {
			isCapturing = false;
		}
	}

	function handleWindowClick(event: MouseEvent) {
		if (showMenu && menuRef && event.target instanceof Node && !menuRef.contains(event.target)) {
			showMenu = false;
		}
	}
</script>

<svelte:window onclick={handleWindowClick} />

<div bind:this={menuRef} data-screenshot-ignore="true" class="relative shrink-0">
	<button
		type="button"
		onclick={() => (showMenu = !showMenu)}
		disabled={isCapturing}
		class="w-9 h-9 rounded-full flex items-center justify-center transition-all cursor-pointer text-white ios-liquid-btn-info disabled:opacity-50 hover:brightness-110 active:scale-95 {showMenu
			? 'brightness-110'
			: ''}"
		aria-label={t('wrapped.screenshot.label')}
		title={t('wrapped.screenshot.label')}
		aria-expanded={showMenu}
		aria-haspopup="menu"
	>
		{#if isCapturing}
			<LoaderCircle class="w-4 h-4 animate-spin" />
		{:else}
			<ImageDown class="w-4 h-4" />
		{/if}
	</button>

	{#if showMenu && !isCapturing}
		<div
			in:fly={{ y: -8, duration: 180 }}
			class="absolute top-full right-0 mt-2 min-w-[190px] rounded-[20px] text-white ios-liquid-btn-info p-1.5 space-y-0.5 z-[60]"
			role="menu"
		>
			<button
				type="button"
				onclick={() => handleCapture('light')}
				class="group w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-xs font-bold text-white hover:bg-white/15 active:bg-white/20 transition-colors cursor-pointer"
				role="menuitem"
			>
				<span class="flex items-center gap-2">
					<Sun class="w-3.5 h-3.5 text-amber-200 flex-shrink-0" />
					<span class="whitespace-nowrap">{t('wrapped.screenshot.lightMode')}</span>
				</span>
				<Download
					class="w-3.5 h-3.5 text-white/75 group-hover:text-white transition-colors flex-shrink-0"
				/>
			</button>
			<button
				type="button"
				onclick={() => handleCapture('dark')}
				class="group w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-xs font-bold text-white hover:bg-white/15 active:bg-white/20 transition-colors cursor-pointer"
				role="menuitem"
			>
				<span class="flex items-center gap-2">
					<Moon class="w-3.5 h-3.5 text-indigo-100 flex-shrink-0" />
					<span class="whitespace-nowrap">{t('wrapped.screenshot.darkMode')}</span>
				</span>
				<Download
					class="w-3.5 h-3.5 text-white/75 group-hover:text-white transition-colors flex-shrink-0"
				/>
			</button>
		</div>
	{/if}
</div>
