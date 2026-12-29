<script lang="ts">
	import {
		Palette,
		Sparkles,
		BookOpen,
		BookMarked,
		ReceiptText,
		Crown,
		Check,
		X,
		ChevronLeft,
		LoaderCircle
	} from 'lucide-svelte';
	import { onMount } from 'svelte';
	import { fly } from 'svelte/transition';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import type { PublicProfileStyle } from '$lib/types';

	interface Props {
		activeStyle: PublicProfileStyle;
		isSaving?: boolean;
		onchange: (style: PublicProfileStyle) => void;
	}

	let { activeStyle, isSaving = false, onchange }: Props = $props();

	const { t } = useTranslation();

	let menuRef: HTMLDivElement | undefined = $state();
	let mounted = $state(false);
	let isCollapsed = $state(false);
	let showMenu = $state(false);

	onMount(() => {
		mounted = true;
	});

	let surfaceClass = $derived.by(() => {
		if (activeStyle === 'diary')
			return 'bg-[#bc3a32] dark:bg-[#d85d54] shadow-lg shadow-[#bc3a32]/25';
		if (activeStyle === 'magazine')
			return 'bg-[#161618] dark:bg-[#27272a] shadow-lg shadow-black/25';
		if (activeStyle === 'receipt')
			return 'bg-[#1f1f23] dark:bg-[#2a2a30] shadow-lg shadow-black/25';
		if (activeStyle === 'idol')
			return 'bg-gradient-to-r from-[#b8152f] to-[#d41c38] shadow-lg shadow-[#b8152f]/30';
		return 'idol-gradient shadow-lg shadow-red-500/30';
	});

	function handleSelect(nextStyle: PublicProfileStyle) {
		showMenu = false;
		if (nextStyle === activeStyle || isSaving) return;
		onchange(nextStyle);
	}

	function handleWindowClick(event: MouseEvent) {
		if (showMenu && menuRef && event.target instanceof Node && !menuRef.contains(event.target)) {
			showMenu = false;
		}
	}
</script>

<svelte:window onclick={handleWindowClick} />

{#if mounted}
	<div
		bind:this={menuRef}
		data-screenshot-ignore="true"
		transition:fly={{ x: 24, duration: 300 }}
		class="transition-all duration-300 pointer-events-auto {isCollapsed ? 'mr-0' : 'mr-4 md:mr-6'}"
	>
		{#if isCollapsed}
			<button
				type="button"
				onclick={() => (isCollapsed = false)}
				class="group flex items-center gap-1 pl-2 pr-2 py-2 rounded-l-full text-white border border-r-0 border-white/25 transition-all duration-300 hover:pr-3 hover:brightness-105 cursor-pointer {surfaceClass}"
				aria-label={t('wrapped.style.label')}
				title={t('wrapped.style.label')}
			>
				<ChevronLeft
					class="w-3 h-3 text-white/80 transition-transform group-hover:-translate-x-0.5 flex-shrink-0"
				/>
				<Palette class="w-3.5 h-3.5 flex-shrink-0" />
			</button>
		{:else}
			<div
				class="flex flex-col rounded-[18px] text-white border border-white/20 overflow-hidden transition-transform duration-300 {surfaceClass} {showMenu ||
				isSaving
					? ''
					: 'hover:scale-[1.03]'}"
			>
				<div
					class="grid transition-[grid-template-rows,opacity] duration-200 ease-out {showMenu &&
					!isSaving
						? 'grid-rows-[1fr] opacity-100'
						: 'grid-rows-[0fr] opacity-0 pointer-events-none'}"
					aria-hidden={!showMenu || isSaving}
				>
					<div class="overflow-hidden">
						<div class="p-1.5 border-b border-white/20 bg-black/15 space-y-0.5">
							<button
								type="button"
								tabindex={showMenu && !isSaving ? 0 : -1}
								onclick={() => handleSelect('default')}
								aria-pressed={activeStyle === 'default'}
								class="group w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-xl text-xs font-bold text-white transition-colors cursor-pointer {activeStyle ===
								'default'
									? 'bg-white/20'
									: 'hover:bg-white/15 active:bg-white/20'}"
							>
								<span class="flex items-center gap-2">
									<Sparkles class="w-3.5 h-3.5 text-amber-200 flex-shrink-0" />
									<span class="whitespace-nowrap">{t('wrapped.style.default')}</span>
								</span>
								{#if activeStyle === 'default'}
									<Check class="w-3.5 h-3.5 text-white flex-shrink-0" />
								{/if}
							</button>

							<button
								type="button"
								tabindex={showMenu && !isSaving ? 0 : -1}
								onclick={() => handleSelect('idol')}
								aria-pressed={activeStyle === 'idol'}
								class="group w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-xl text-xs font-bold text-white transition-colors cursor-pointer {activeStyle ===
								'idol'
									? 'bg-white/20'
									: 'hover:bg-white/15 active:bg-white/20'}"
							>
								<span class="flex items-center gap-2">
									<Crown class="w-3.5 h-3.5 text-amber-200 flex-shrink-0" />
									<span class="whitespace-nowrap">{t('wrapped.style.idol')}</span>
								</span>
								{#if activeStyle === 'idol'}
									<Check class="w-3.5 h-3.5 text-white flex-shrink-0" />
								{/if}
							</button>

							<button
								type="button"
								tabindex={showMenu && !isSaving ? 0 : -1}
								onclick={() => handleSelect('diary')}
								aria-pressed={activeStyle === 'diary'}
								class="group w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-xl text-xs font-bold text-white transition-colors cursor-pointer {activeStyle ===
								'diary'
									? 'bg-white/20'
									: 'hover:bg-white/15 active:bg-white/20'}"
							>
								<span class="flex items-center gap-2">
									<BookOpen class="w-3.5 h-3.5 text-amber-100 flex-shrink-0" />
									<span class="whitespace-nowrap">{t('wrapped.style.diary')}</span>
								</span>
								{#if activeStyle === 'diary'}
									<Check class="w-3.5 h-3.5 text-white flex-shrink-0" />
								{/if}
							</button>

							<button
								type="button"
								tabindex={showMenu && !isSaving ? 0 : -1}
								onclick={() => handleSelect('magazine')}
								aria-pressed={activeStyle === 'magazine'}
								class="group w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-xl text-xs font-bold text-white transition-colors cursor-pointer {activeStyle ===
								'magazine'
									? 'bg-white/20'
									: 'hover:bg-white/15 active:bg-white/20'}"
							>
								<span class="flex items-center gap-2">
									<BookMarked class="w-3.5 h-3.5 text-rose-200 flex-shrink-0" />
									<span class="whitespace-nowrap">{t('wrapped.style.magazine')}</span>
								</span>
								{#if activeStyle === 'magazine'}
									<Check class="w-3.5 h-3.5 text-white flex-shrink-0" />
								{/if}
							</button>

							<button
								type="button"
								tabindex={showMenu && !isSaving ? 0 : -1}
								onclick={() => handleSelect('receipt')}
								aria-pressed={activeStyle === 'receipt'}
								class="group w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-xl text-xs font-bold text-white transition-colors cursor-pointer {activeStyle ===
								'receipt'
									? 'bg-white/20'
									: 'hover:bg-white/15 active:bg-white/20'}"
							>
								<span class="flex items-center gap-2">
									<ReceiptText class="w-3.5 h-3.5 text-zinc-200 flex-shrink-0" />
									<span class="whitespace-nowrap">{t('wrapped.style.receipt')}</span>
								</span>
								{#if activeStyle === 'receipt'}
									<Check class="w-3.5 h-3.5 text-white flex-shrink-0" />
								{/if}
							</button>
						</div>
					</div>
				</div>

				<div class="grid">
					<div
						class="col-start-1 row-start-1 flex items-center transition-opacity duration-200 {isSaving
							? 'opacity-0 pointer-events-none'
							: 'opacity-100'}"
					>
						<button
							type="button"
							onclick={() => (showMenu = !showMenu)}
							disabled={isSaving}
							tabindex={isSaving ? -1 : 0}
							class="flex-1 flex items-center gap-1.5 pl-3.5 pr-2.5 py-2 hover:bg-white/10 transition-colors cursor-pointer"
							aria-label={t('wrapped.style.label')}
							aria-expanded={showMenu}
						>
							<Palette class="w-3.5 h-3.5 flex-shrink-0" />
							<span class="text-xs font-bold tracking-tight whitespace-nowrap">
								{t('wrapped.style.label')}
							</span>
						</button>

						<button
							type="button"
							tabindex={isSaving ? -1 : 0}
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
						class="col-start-1 row-start-1 flex items-center justify-center gap-1.5 px-3.5 py-2 transition-opacity duration-200 {isSaving
							? 'opacity-100 cursor-wait'
							: 'opacity-0 pointer-events-none'}"
						aria-hidden={!isSaving}
					>
						<LoaderCircle class="w-3.5 h-3.5 animate-spin flex-shrink-0" />
						<span class="text-xs font-bold tracking-tight whitespace-nowrap">
							{t('wrapped.style.saving')}
						</span>
					</div>
				</div>
			</div>
		{/if}
	</div>
{/if}
