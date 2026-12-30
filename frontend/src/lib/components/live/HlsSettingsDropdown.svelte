<script lang="ts">
	import { Settings } from 'lucide-svelte';
	import { hlsSettings, HLS_MODES, type HlsLatencyMode } from '$lib/stores/hlsSettings.svelte';
	import { fade, fly } from 'svelte/transition';
	import { onMount } from 'svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';

	interface Props {
		variant?: 'multiview' | 'liveroom';
		showControls?: boolean;
		isOpen?: boolean;
	}

	let { variant = 'multiview', showControls = true, isOpen = $bindable(false) }: Props = $props();

	const { t } = useTranslation();
	let dropdownRef: HTMLDivElement | undefined = $state();
	let buttonRef: HTMLButtonElement | undefined = $state();
	let fixedStyle = $state('');

	// Auto-close dropdown when controls are hidden (single live auto-hide)
	$effect(() => {
		if (!showControls && isOpen) {
			isOpen = false;
		}
	});

	function toggle(event: Event) {
		event.stopPropagation();
		if (!isOpen && buttonRef && variant === 'liveroom') {
			const rect = buttonRef.getBoundingClientRect();
			fixedStyle = `position: fixed; bottom: ${window.innerHeight - rect.top + 12}px; left: ${rect.left + rect.width / 2}px; transform: translateX(-50%); z-index: 999999;`;
		}
		isOpen = !isOpen;
	}

	function portal(node: HTMLElement) {
		if (variant === 'liveroom') {
			document.body.appendChild(node);
			return {
				destroy() {
					if (node.parentNode) {
						node.parentNode.removeChild(node);
					}
				}
			};
		}
	}

	function setMode(mode: string) {
		hlsSettings.setMode(mode as HlsLatencyMode);
		isOpen = false;
	}

	function handleClickOutside(event: MouseEvent) {
		if (isOpen && dropdownRef && !dropdownRef.contains(event.target as Node)) {
			isOpen = false;
		}
	}

	function getModeLabel(key: string): string {
		if (key === 'realtime') return t('theater.live.video_stability.realtime');
		if (key === 'balanced') return t('theater.live.video_stability.balanced');
		if (key === 'stable') return t('theater.live.video_stability.stable');
		return HLS_MODES[key as HlsLatencyMode]?.label ?? key;
	}

	onMount(() => {
		document.addEventListener('click', handleClickOutside);
		return () => {
			document.removeEventListener('click', handleClickOutside);
		};
	});
</script>

<div class="relative inline-block text-left" bind:this={dropdownRef}>
	<button
		bind:this={buttonRef}
		onclick={toggle}
		class={variant === 'multiview'
			? `p-2 rounded-full md:rounded-lg transition-all cursor-pointer flex items-center gap-2 ${
					isOpen
						? 'bg-red-500/15 dark:bg-red-500/25 text-red-600 dark:text-red-400'
						: 'text-slate-600 dark:text-zinc-300 hover:bg-black/[0.06] dark:hover:bg-white/[0.1] md:text-slate-500 md:hover:bg-gray-100 md:dark:text-zinc-400 md:dark:hover:text-white md:dark:hover:bg-zinc-800'
				}`
			: 'relative w-10 h-10 flex items-center justify-center hover:bg-white/10 text-white rounded-full transition-all flex-shrink-0 cursor-pointer'}
		title={t('theater.live.video_stability.title')}
	>
		<Settings class={variant === 'multiview' ? 'w-5 h-5' : 'w-[18px] h-[18px]'} />
	</button>

	{#if isOpen}
		<div
			use:portal
			in:fly={{ y: variant === 'multiview' ? -10 : 10, duration: 200 }}
			out:fade={{ duration: 150 }}
			style={variant === 'liveroom' ? fixedStyle : ''}
			class="{variant === 'multiview'
				? 'ios-liquid-popover-mobile absolute right-0 mt-3.5 md:mt-2 md:bg-white md:dark:bg-zinc-800 md:border md:border-slate-200 md:dark:border-zinc-700/50 rounded-[24px] md:rounded-xl md:shadow-lg z-50'
				: 'bg-zinc-900 border border-white/10 shadow-2xl rounded-xl'} w-52 md:w-48 overflow-hidden"
		>
			<div class={variant === 'multiview' ? 'p-1.5 md:py-1 md:px-0' : 'py-1'}>
				<div
					class="px-3.5 py-2 text-[11px] font-bold uppercase tracking-wider {variant === 'multiview'
						? 'text-slate-500 dark:text-zinc-400 border-b border-black/[0.06] dark:border-white/[0.08] md:border-slate-100 md:dark:border-zinc-700/50 mb-1 md:mb-0'
						: 'text-zinc-400 border-b border-white/10'}"
				>
					{t('theater.live.video_stability.title')}
				</div>
				{#each Object.keys(HLS_MODES) as key}
					<button
						onclick={(e) => {
							e.stopPropagation();
							setMode(key);
						}}
						class="w-full cursor-pointer text-left px-3.5 py-2.5 md:px-4 md:py-3 text-sm flex items-center gap-2.5 transition-colors {variant ===
						'multiview'
							? 'rounded-2xl md:rounded-none'
							: ''} {hlsSettings.mode === key
							? variant === 'multiview'
								? 'bg-red-500/15 text-red-600 dark:bg-red-500/20 dark:text-red-400 md:bg-red-50 md:dark:bg-red-500/10 md:dark:text-red-500 font-bold'
								: 'bg-red-500/10 text-red-500 font-bold'
							: variant === 'multiview'
								? 'text-slate-800 dark:text-zinc-200 hover:bg-black/[0.04] dark:hover:bg-white/[0.06] md:text-slate-700 md:hover:bg-slate-50 md:dark:text-zinc-300 md:dark:hover:bg-zinc-700/50 md:dark:hover:text-white font-medium'
								: 'text-zinc-300 hover:bg-white/5 hover:text-white'}"
					>
						<div
							class="w-2 h-2 rounded-full {hlsSettings.mode === key
								? 'bg-red-500'
								: 'bg-transparent'}"
						></div>
						{getModeLabel(key)}
					</button>
				{/each}
			</div>
		</div>
	{/if}
</div>
