<script lang="ts">
	import { ImageDown, LoaderCircle, X, ChevronLeft, Sun, Moon, Download } from 'lucide-svelte';
	import { fly } from 'svelte/transition';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { showToast } from '$lib/stores';
	import { logger } from '$lib/utils/logger';
	import {
		capturePublicProfileScreenshot,
		type ScreenshotTheme
	} from '$lib/utils/profileScreenshot';
	import type { PublicProfileStyle } from '$lib/types';

	interface Props {
		targetEl: HTMLElement | undefined;
		username: string;
		publicYear?: number | null;
		wrappedStyle?: PublicProfileStyle;
		standalone?: boolean;
	}

	let {
		targetEl,
		username,
		publicYear = null,
		wrappedStyle = 'default',
		standalone = true
	}: Props = $props();

	let surfaceClass = $derived.by(() => {
		if (wrappedStyle === 'diary')
			return 'bg-[#bc3a32] dark:bg-[#d85d54] shadow-lg shadow-[#bc3a32]/25';
		if (wrappedStyle === 'magazine')
			return 'bg-[#161618] dark:bg-[#27272a] shadow-lg shadow-black/25';
		if (wrappedStyle === 'receipt')
			return 'bg-[#1f1f23] dark:bg-[#2a2a30] shadow-lg shadow-black/25';
		if (wrappedStyle === 'idol')
			return 'bg-gradient-to-r from-[#b8152f] to-[#d41c38] shadow-lg shadow-[#b8152f]/30';
		return 'idol-gradient shadow-lg shadow-red-500/30';
	});

	const { t } = useTranslation();

	let menuRef: HTMLDivElement | undefined = $state();
	let isCapturing = $state(false);
	let isCollapsed = $state(false);
	let showMenu = $state(false);

	async function handleCapture(theme: ScreenshotTheme) {
		if (!targetEl || isCapturing) return;
		showMenu = false;
		isCapturing = true;
		try {
			// Let the dropdown close & label cross-fade finish smoothly at 60fps before heavy DOM cloning
			await new Promise((resolve) => setTimeout(resolve, 220));
			const yearSuffix = publicYear ? `${publicYear}` : 'all-time';
			const styleSuffix = wrappedStyle === 'default' ? '' : `-${wrappedStyle}`;
			const safeUsername = username.replace(/[^a-zA-Z0-9_-]/g, '');
			await capturePublicProfileScreenshot(
				targetEl,
				`mypage48-${safeUsername}-${yearSuffix}${styleSuffix}-${theme}.png`,
				theme
			);
			showToast(t('wrapped.screenshot.success'), 'success');
		} catch (error) {
			logger.error('Failed to capture public profile screenshot', error, {
				context: 'PublicProfileDownloadButton'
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

<div
	bind:this={menuRef}
	data-screenshot-ignore="true"
	transition:fly={{ x: 24, duration: 300 }}
	class="transition-all duration-300 pointer-events-auto {standalone
		? `fixed z-[40] bottom-24 md:bottom-6 ${isCollapsed ? 'right-0' : 'right-4 md:right-6'}`
		: isCollapsed
			? 'mr-0'
			: 'mr-4 md:mr-6'}"
>
	{#if isCollapsed}
		<button
			type="button"
			onclick={() => (isCollapsed = false)}
			class="group flex items-center gap-1 pl-2 pr-2 py-2 rounded-l-full text-white border border-r-0 border-white/25 transition-all duration-300 hover:pr-3 hover:brightness-105 cursor-pointer {surfaceClass}"
			aria-label={t('wrapped.screenshot.label')}
			title={t('wrapped.screenshot.label')}
		>
			<ChevronLeft
				class="w-3 h-3 text-white/80 transition-transform group-hover:-translate-x-0.5 flex-shrink-0"
			/>
			<ImageDown class="w-3.5 h-3.5 flex-shrink-0" />
		</button>
	{:else}
		<div
			class="flex flex-col rounded-[18px] text-white border border-white/20 overflow-hidden transition-transform duration-300 {surfaceClass} {showMenu ||
			isCapturing
				? ''
				: 'hover:scale-[1.03]'}"
		>
			<div
				class="grid transition-[grid-template-rows,opacity] duration-200 ease-out {showMenu &&
				!isCapturing
					? 'grid-rows-[1fr] opacity-100'
					: 'grid-rows-[0fr] opacity-0 pointer-events-none'}"
				aria-hidden={!showMenu || isCapturing}
			>
				<div class="overflow-hidden">
					<div class="p-1.5 border-b border-white/20 bg-black/10 space-y-0.5">
						<button
							type="button"
							tabindex={showMenu && !isCapturing ? 0 : -1}
							onclick={() => handleCapture('light')}
							class="group w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-xs font-bold text-white hover:bg-white/15 active:bg-white/20 transition-colors cursor-pointer"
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
							tabindex={showMenu && !isCapturing ? 0 : -1}
							onclick={() => handleCapture('dark')}
							class="group w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-xl text-xs font-bold text-white hover:bg-white/15 active:bg-white/20 transition-colors cursor-pointer"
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
				</div>
			</div>

			<div class="grid">
				<div
					class="col-start-1 row-start-1 flex items-center transition-opacity duration-200 {isCapturing
						? 'opacity-0 pointer-events-none'
						: 'opacity-100'}"
				>
					<button
						type="button"
						onclick={() => (showMenu = !showMenu)}
						disabled={isCapturing}
						tabindex={isCapturing ? -1 : 0}
						class="flex-1 flex items-center gap-1.5 pl-3.5 pr-2.5 py-2 hover:bg-white/10 transition-colors cursor-pointer"
						aria-label={t('wrapped.screenshot.label')}
						aria-expanded={showMenu}
					>
						<ImageDown class="w-3.5 h-3.5 flex-shrink-0" />
						<span class="text-xs font-bold tracking-tight whitespace-nowrap">
							{t('wrapped.screenshot.label')}
						</span>
					</button>

					<button
						type="button"
						tabindex={isCapturing ? -1 : 0}
						onclick={() => {
							showMenu = false;
							isCollapsed = true;
						}}
						class="pr-2.5 pl-1.5 py-2 border-l border-white/20 text-white/75 hover:text-white hover:bg-black/10 transition-colors cursor-pointer"
						aria-label={t('common.close')}
						title={t('common.close')}
					>
						<X class="w-3.5 h-3.5" />
					</button>
				</div>

				<div
					class="col-start-1 row-start-1 flex items-center justify-center gap-1.5 px-3.5 py-2 transition-opacity duration-200 {isCapturing
						? 'opacity-100 cursor-wait'
						: 'opacity-0 pointer-events-none'}"
					aria-hidden={!isCapturing}
				>
					<LoaderCircle class="w-3.5 h-3.5 animate-spin flex-shrink-0" />
					<span class="text-xs font-bold tracking-tight whitespace-nowrap">
						{t('wrapped.screenshot.capturing')}
					</span>
				</div>
			</div>
		</div>
	{/if}
</div>
