<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { Equal, RotateCcw, ArrowLeft, Heart, Flame, Sparkles } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import type { Member } from '$lib/apis/members';
	import { fade } from 'svelte/transition';
	import { getMemberFrame } from '$lib/constants';
	import { getTeamColors, getTeamIcon } from '$lib/constants/teamColors';
	import { OptimizedImage } from '$lib/components/common';

	const { t } = useTranslation();

	interface Props {
		numQuestion: number;
		displayProgress: number;
		leftMember?: Member | null;
		rightMember?: Member | null;
		isAnimating?: boolean;
		lastSelectedSide?: 'left' | 'right' | 'tie' | null;
		hasHistory?: boolean;
		variant?: 'public' | 'theater';
		onselect?: (flag: number) => void;
		onundo?: () => void;
		onexit?: () => void;
	}

	let {
		displayProgress,
		leftMember = null,
		rightMember = null,
		isAnimating = false,
		lastSelectedSide = null,
		hasHistory = false,
		onselect,
		onundo,
		onexit
	}: Props = $props();

	let hoveredSide = $state<'left' | 'right' | null>(null);
	let streakMemberId = $state<string | number | null>(null);
	let streakCount = $state(0);

	const leftColors = $derived(getTeamColors(leftMember?.member_type || 'JKT48'));
	const rightColors = $derived(getTeamColors(rightMember?.member_type || 'JKT48'));
	const LeftTeamIcon = $derived(getTeamIcon(leftMember?.member_type || ''));
	const RightTeamIcon = $derived(getTeamIcon(rightMember?.member_type || ''));
	const isFinalStretch = $derived(displayProgress >= 85);
	const deckLayers = $derived(displayProgress < 45 ? 2 : displayProgress < 85 ? 1 : 0);

	function getAmbientGlowColor(memberType?: string, fallback?: string): string {
		// TRAINEE's muted rose (#c08081) blends into light pink backgrounds at low opacity;
		// boost saturation slightly so its glow reads as clearly as Love/Dream/Passion.
		if (memberType?.toUpperCase() === 'TRAINEE') return '#d4686a';
		return fallback || '#dc2626';
	}

	function getAmbientGlowOpacity(memberType: string | undefined, side: 'left' | 'right'): number {
		const isTrainee = memberType?.toUpperCase() === 'TRAINEE';
		if (hoveredSide === side) return isTrainee ? 0.44 : 0.32;
		if (hoveredSide && hoveredSide !== side) return isTrainee ? 0.12 : 0.08;
		return isTrainee ? 0.32 : 0.22;
	}

	const leftGlowColor = $derived(getAmbientGlowColor(leftMember?.member_type, leftColors.glow));
	const rightGlowColor = $derived(getAmbientGlowColor(rightMember?.member_type, rightColors.glow));

	const BURST_PARTICLES = [
		{ x: -64, y: -52, rot: -28, delay: 0, size: 16 },
		{ x: 66, y: -48, rot: 26, delay: 30, size: 15 },
		{ x: -74, y: 12, rot: -18, delay: 50, size: 14 },
		{ x: 74, y: 14, rot: 22, delay: 20, size: 16 },
		{ x: -46, y: 62, rot: -35, delay: 40, size: 13 },
		{ x: 50, y: 58, rot: 32, delay: 60, size: 14 }
	];

	const leftStreak = $derived(
		leftMember && streakMemberId === leftMember.id && streakCount >= 2 ? streakCount : 0
	);
	const rightStreak = $derived(
		rightMember && streakMemberId === rightMember.id && streakCount >= 2 ? streakCount : 0
	);

	function formatTeamLabel(memberType?: string): string | null {
		if (!memberType) return null;
		const upper = memberType.toUpperCase();
		if (upper === 'JKT48' || upper === 'JKT48_VIRTUAL') return null;
		return upper.charAt(0) + upper.slice(1).toLowerCase();
	}

	function triggerHaptic(ms = 10) {
		if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') {
			navigator.vibrate(ms);
		}
	}

	function handleSelect(flag: number) {
		if (isAnimating) return;
		triggerHaptic(flag === 0 ? 15 : 10);

		const chosen = flag === 1 ? leftMember : flag === -1 ? rightMember : null;
		if (chosen) {
			if (streakMemberId === chosen.id) {
				streakCount += 1;
			} else {
				streakMemberId = chosen.id;
				streakCount = 1;
			}
		} else {
			streakMemberId = null;
			streakCount = 0;
		}

		hoveredSide = null;
		onselect?.(flag);
	}

	function undo() {
		if (!hasHistory || isAnimating) return;
		triggerHaptic(8);
		streakMemberId = null;
		streakCount = 0;
		hoveredSide = null;
		onundo?.();
	}

	function restart() {
		streakMemberId = null;
		streakCount = 0;
		onexit?.();
	}

	function handleKeydown(event: KeyboardEvent) {
		if (isAnimating) return;
		const target = event.target as HTMLElement | null;
		if (
			target &&
			(target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.isContentEditable)
		) {
			return;
		}

		if (event.key === 'ArrowLeft' || event.key === 'a' || event.key === 'A') {
			event.preventDefault();
			handleSelect(1);
		} else if (event.key === 'ArrowRight' || event.key === 'd' || event.key === 'D') {
			event.preventDefault();
			handleSelect(-1);
		} else if (event.key === ' ' || event.key === 'ArrowDown') {
			event.preventDefault();
			handleSelect(0);
		} else if (
			(event.key === 'z' || event.key === 'Z' || event.key === 'Backspace') &&
			hasHistory
		) {
			event.preventDefault();
			undo();
		}
	}

	onMount(() => {
		if (typeof window !== 'undefined') {
			document.body.style.overflow = 'hidden';
		}
	});

	onDestroy(() => {
		if (typeof window !== 'undefined') {
			document.body.style.overflow = '';
		}
	});
</script>

<svelte:window onkeydown={handleKeydown} />

<div
	class="w-full h-[calc(100svh-64px)] flex flex-col items-center justify-between px-3 sm:px-6 py-3 md:py-6 overflow-hidden relative select-none"
	in:fade={{ duration: 250 }}
>
	<!-- Dynamic Split Ambient Glows (Top/Bottom on Mobile, Left/Right on Desktop) -->
	<div
		aria-hidden="true"
		class="pointer-events-none fixed inset-0 overflow-hidden z-0 transition-opacity duration-500"
	>
		<div
			class="absolute top-[18%] left-1/2 -translate-x-1/2 md:top-1/2 md:-translate-y-1/2 md:left-[-6rem] md:translate-x-0 w-80 h-64 md:w-[460px] md:h-[460px] rounded-full blur-[80px] md:blur-[115px] transition-all duration-500"
			style="background-color: {leftGlowColor}; opacity: {getAmbientGlowOpacity(
				leftMember?.member_type,
				'left'
			)};"
		></div>
		<div
			class="absolute bottom-[14%] left-1/2 -translate-x-1/2 md:bottom-auto md:top-1/2 md:-translate-y-1/2 md:left-auto md:right-[-6rem] md:translate-x-0 w-80 h-64 md:w-[460px] md:h-[460px] rounded-full blur-[80px] md:blur-[115px] transition-all duration-500"
			style="background-color: {rightGlowColor}; opacity: {getAmbientGlowOpacity(
				rightMember?.member_type,
				'right'
			)};"
		></div>
	</div>

	<!-- Top Progress Bar -->
	<div class="w-full max-w-md md:max-w-3xl z-10 shrink-0 space-y-1.5">
		<div class="flex items-center justify-between px-1">
			<div class="flex items-center gap-2">
				<span
					class="text-[11px] font-black uppercase tracking-widest text-slate-500 dark:text-zinc-400"
				>
					{t('theater.sorter.sorting')}
				</span>
				{#if isFinalStretch}
					<span
						in:fade={{ duration: 200 }}
						class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-500/15 text-amber-600 dark:text-amber-400 text-[9px] font-black uppercase tracking-wider border border-amber-500/25"
					>
						<Sparkles class="w-2.5 h-2.5" />
						Final
					</span>
				{/if}
			</div>
			<span
				class={`text-xs font-black tabular-nums tracking-wider ${
					isFinalStretch ? 'text-amber-600 dark:text-amber-400' : 'text-red-600 dark:text-red-400'
				}`}
			>
				{displayProgress}%
			</span>
		</div>
		<div
			class="h-2.5 w-full bg-white/80 dark:bg-zinc-900/80 rounded-full overflow-hidden p-0.5 shadow-inner ring-1 ring-black/5 dark:ring-white/10 backdrop-blur-sm"
		>
			<div
				class={`h-full rounded-full transition-all duration-500 ease-out relative overflow-hidden ${
					isFinalStretch
						? 'bg-gradient-to-r from-red-600 via-amber-500 to-yellow-400 shadow-[0_0_12px_rgba(245,158,11,0.6)]'
						: 'bg-gradient-to-r from-red-600 to-rose-500 shadow-[0_0_10px_rgba(220,38,38,0.45)]'
				}`}
				style="width: {Math.max(displayProgress, 3)}%"
			>
				<div class="progress-shimmer absolute inset-0"></div>
			</div>
		</div>
	</div>

	<!-- Split Duel Arena: Stacked Top-vs-Bottom on Mobile, Side-by-Side Left-vs-Right on Desktop -->
	<div
		class="w-full max-w-md md:max-w-3xl flex-1 min-h-0 flex flex-col md:grid md:grid-cols-[1fr_auto_1fr] items-center justify-center gap-0 md:gap-8 py-7 md:py-5 z-10 relative"
	>
		<!-- TOP (Mobile) / LEFT (Desktop) PHOTOCARD DECK -->
		<div
			style="--team-accent: {leftColors.badgeBg};"
			class={`group/deck relative w-full flex-1 md:flex-none min-h-0 max-h-[240px] md:max-h-none md:aspect-[3/4] transition-opacity duration-300 ${
				hoveredSide === 'right' && !isAnimating ? 'md:opacity-70' : ''
			}`}
		>
			<!-- Photocard Stack Backing Layers (thin out as progress approaches 100%) -->
			{#if deckLayers >= 2}
				<div
					aria-hidden="true"
					out:fade={{ duration: 250 }}
					class="deck-card-back-2 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-300 -translate-y-5 scale-x-[0.88] rotate-[1deg] md:translate-y-3 md:-translate-x-3 md:scale-x-100 md:-rotate-3 md:group-hover/deck:-rotate-4 md:group-hover/deck:-translate-x-4 bg-slate-50/95 dark:bg-zinc-900/85 shadow-md"
				></div>
			{/if}
			{#if deckLayers >= 1}
				<div
					aria-hidden="true"
					out:fade={{ duration: 250 }}
					class={`deck-card-back-1 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-all duration-300 bg-white dark:bg-zinc-800 shadow-lg ${
						lastSelectedSide === 'right'
							? 'translate-y-0 translate-x-0 scale-x-100 rotate-0 opacity-100'
							: '-translate-y-2.5 scale-x-[0.94] -rotate-[1deg] md:translate-y-1.5 md:-translate-x-1.5 md:scale-x-100 md:-rotate-[1.5deg] md:group-hover/deck:-rotate-2 md:group-hover/deck:-translate-x-2'
					}`}
				></div>
			{/if}

			<button
				type="button"
				onclick={() => handleSelect(1)}
				onmouseenter={() => (hoveredSide = 'left')}
				onmouseleave={() => (hoveredSide = null)}
				disabled={isAnimating}
				style="--team-accent: {leftColors.badgeBg}; --team-glow: {leftGlowColor};"
				class={`duel-card duel-card-top group relative z-10 w-full h-full rounded-2xl md:rounded-3xl overflow-hidden border-0 transition-all duration-300 cursor-pointer active:scale-[0.98] bg-white/90 dark:bg-zinc-900/90 md:bg-zinc-900 backdrop-blur-md text-left ${
					lastSelectedSide === 'left' || lastSelectedSide === 'tie'
						? 'win-animation duel-card-active'
						: lastSelectedSide === 'right'
							? 'lose-animation lose-left'
							: 'duel-card-idle'
				}`}
			>
				{#key leftMember?.id}
					<div
						in:fade={{ duration: 160 }}
						out:fade={{ duration: 120 }}
						class="card-draw-left absolute inset-0 w-full h-full flex flex-row md:block"
					>
						<!-- Mobile Team Gradient Wash -->
						<div
							aria-hidden="true"
							class="md:hidden absolute inset-0 opacity-[0.1] dark:opacity-[0.18] pointer-events-none"
							style="background: linear-gradient(120deg, {leftColors.badgeBg} 0%, transparent 72%);"
						></div>

						<!-- Portrait Photo (Left side on mobile, Full bleed on desktop) -->
						<div
							class="relative h-full aspect-[3/4] shrink-0 md:w-full md:h-full md:aspect-auto overflow-hidden bg-slate-100 dark:bg-zinc-800"
						>
							<OptimizedImage
								src={getExternalMediaUrl(leftMember?.img_medium) || ''}
								blurHash={leftMember?.blurHash || ''}
								alt={leftMember?.name || ''}
								loading="eager"
								class="w-full h-full object-cover object-top transition-transform duration-700 md:group-hover:scale-105"
								sizes="(max-width: 768px) 45vw, 40vw"
							/>
							<img
								src={getMemberFrame(leftMember?.member_type) || ''}
								alt="member frame"
								class="absolute inset-0 w-full h-full object-fill pointer-events-none z-10"
							/>
							<!-- Desktop bottom gradient overlay -->
							<div
								class="hidden md:block absolute inset-0 bg-gradient-to-t from-black/95 via-black/30 to-transparent z-20"
							></div>
						</div>

						<!-- Mobile Editorial Info Panel (Right side of banner) -->
						<div
							class="md:hidden relative flex-1 min-w-0 h-full px-3.5 py-3 flex flex-col justify-center gap-1.5 z-20 overflow-hidden"
						>
							{#if LeftTeamIcon}
								<div
									aria-hidden="true"
									class="absolute -right-3 -bottom-3 opacity-[0.08] dark:opacity-[0.12] pointer-events-none"
									style="color: {leftColors.badgeBg};"
								>
									<LeftTeamIcon size={84} fill="currentColor" />
								</div>
							{/if}

							<div class="flex flex-wrap items-center gap-1.5">
								{#if formatTeamLabel(leftMember?.member_type)}
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider text-white shadow-sm"
										style="background-color: {leftColors.badgeBg};"
									>
										{#if LeftTeamIcon}
											<LeftTeamIcon size={9} fill="currentColor" />
										{/if}
										{formatTeamLabel(leftMember?.member_type)}
									</span>
								{/if}
								<span
									class="px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider bg-slate-100 dark:bg-zinc-800 text-slate-600 dark:text-zinc-300 border border-slate-200/70 dark:border-zinc-700"
								>
									{t('theater.sorter.genLabel', { gen: leftMember?.generation ?? '' })}
								</span>
							</div>

							<div class="space-y-0.5">
								<h3
									class="text-base sm:text-lg font-black leading-tight text-slate-900 dark:text-white line-clamp-2 tracking-tight"
								>
									{leftMember?.name}
								</h3>
								{#if leftMember?.nickname && leftMember.nickname !== leftMember.name}
									<p
										class="text-[11px] font-bold uppercase tracking-wider opacity-75"
										style="color: {leftColors.badgeText};"
									>
										{leftMember.nickname}
									</p>
								{/if}
							</div>
						</div>

						<!-- Desktop Info Overlay -->
						<div class="hidden md:flex flex-col gap-1.5 absolute bottom-4 left-4 right-4 z-30">
							<div class="flex flex-wrap items-center gap-1.5">
								{#if formatTeamLabel(leftMember?.member_type)}
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-black uppercase tracking-wider text-white shadow-sm"
										style="background-color: {leftColors.badgeBg};"
									>
										{#if LeftTeamIcon}
											<LeftTeamIcon size={10} fill="currentColor" />
										{/if}
										{formatTeamLabel(leftMember?.member_type)}
									</span>
								{/if}
								<span
									class="px-2 py-0.5 rounded-md text-[10px] font-black uppercase tracking-widest bg-white/15 backdrop-blur-md text-white border border-white/20"
								>
									{t('theater.sorter.genLabel', { gen: leftMember?.generation ?? '' })}
								</span>
							</div>
							<h3 class="text-white text-xl font-black leading-tight drop-shadow-md line-clamp-2">
								{leftMember?.name}
							</h3>
						</div>

						<!-- Win Streak Badge -->
						{#if leftStreak > 0}
							<div
								in:fade={{ duration: 200 }}
								class="absolute top-2.5 right-2.5 md:top-3.5 md:left-3.5 md:right-auto z-30 inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-500 text-white text-[10px] font-black uppercase tracking-wider shadow-lg shadow-amber-500/30"
							>
								<Flame size={11} fill="currentColor" />
								{leftStreak}x
							</div>
						{/if}

						<!-- Desktop Keyboard Hint -->
						<div
							class="hidden md:flex absolute top-3.5 right-3.5 z-30 w-7 h-7 rounded-lg bg-black/45 backdrop-blur-md border border-white/20 text-white/85 text-xs font-black items-center justify-center group-hover:bg-white group-hover:text-slate-900 transition-colors"
						>
							&larr;
						</div>
					</div>
				{/key}

				<!-- Win / Lose Feedback Overlay -->
				{#if lastSelectedSide === 'left' || lastSelectedSide === 'tie'}
					<div
						class="absolute inset-0 flex items-center justify-center z-50 pointer-events-none bg-black/10 overflow-hidden"
					>
						<div class="win-sheen absolute inset-0"></div>
						{#each BURST_PARTICLES as p}
							{@const BurstIcon = LeftTeamIcon ?? Heart}
							<span
								class="particle-burst absolute"
								style="--tx: {p.x}px; --ty: {p.y}px; --rot: {p.rot}deg; animation-delay: {p.delay}ms; color: {leftColors.badgeBg};"
							>
								<BurstIcon size={p.size} fill="currentColor" class="drop-shadow-md" />
							</span>
						{/each}
						<Heart
							class="fill-current w-16 h-16 md:w-20 md:h-20 heart-float drop-shadow-xl"
							style="color: {leftColors.badgeBg};"
						/>
					</div>
				{:else if lastSelectedSide === 'right'}
					<div class="absolute inset-0 flex items-center justify-center z-50 pointer-events-none">
						<div class="w-16 h-16 md:w-20 md:h-20 heart-break flex items-center justify-center">
							<svg viewBox="0 0 24 24" class="w-full h-full drop-shadow-lg">
								<path
									d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
									fill="#94a3b8"
								/>
								<path
									d="M12 5l-2 3 4 3-3 4 3 3-2 3"
									stroke="white"
									stroke-width="2"
									fill="none"
									stroke-linecap="round"
									stroke-linejoin="round"
								/>
							</svg>
						</div>
					</div>
				{/if}
			</button>
		</div>

		<!-- CENTER VS DIVIDER (Horizontal overlap on mobile, Floating emblem on desktop) -->
		<div
			class="relative z-30 flex items-center justify-center w-full md:w-auto -my-3 md:my-0 pointer-events-none shrink-0"
		>
			<div
				class="md:hidden absolute inset-x-6 h-px bg-gradient-to-r from-transparent via-red-500/35 to-transparent"
			></div>
			<div
				class={`relative w-11 h-11 md:w-14 md:h-14 rounded-full flex items-center justify-center font-black italic text-xs md:text-base tracking-tighter shadow-2xl border-[3px] md:border-4 transition-all duration-300 ${
					isFinalStretch
						? 'bg-gradient-to-br from-amber-500 to-red-600 text-white border-amber-200 dark:border-amber-400/80 shadow-amber-500/40'
						: 'bg-white dark:bg-zinc-900 text-red-600 dark:text-red-500 border-red-600 shadow-red-600/25'
				} ${isAnimating ? 'vs-pulse' : 'animate-vs-idle'}`}
			>
				VS
			</div>
		</div>

		<!-- BOTTOM (Mobile) / RIGHT (Desktop) PHOTOCARD DECK -->
		<div
			style="--team-accent: {rightColors.badgeBg};"
			class={`group/deck relative w-full flex-1 md:flex-none min-h-0 max-h-[240px] md:max-h-none md:aspect-[3/4] transition-opacity duration-300 ${
				hoveredSide === 'left' && !isAnimating ? 'md:opacity-70' : ''
			}`}
		>
			<!-- Photocard Stack Backing Layers (thin out as progress approaches 100%) -->
			{#if deckLayers >= 2}
				<div
					aria-hidden="true"
					out:fade={{ duration: 250 }}
					class="deck-card-back-2 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-300 translate-y-5 scale-x-[0.88] -rotate-[1deg] md:translate-y-3 md:translate-x-3 md:scale-x-100 md:rotate-3 md:group-hover/deck:rotate-4 md:group-hover/deck:translate-x-4 bg-slate-50/95 dark:bg-zinc-900/85 shadow-md"
				></div>
			{/if}
			{#if deckLayers >= 1}
				<div
					aria-hidden="true"
					out:fade={{ duration: 250 }}
					class={`deck-card-back-1 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-all duration-300 bg-white dark:bg-zinc-800 shadow-lg ${
						lastSelectedSide === 'left'
							? 'translate-y-0 translate-x-0 scale-x-100 rotate-0 opacity-100'
							: 'translate-y-2.5 scale-x-[0.94] rotate-[1deg] md:translate-y-1.5 md:translate-x-1.5 md:scale-x-100 md:rotate-[1.5deg] md:group-hover/deck:rotate-2 md:group-hover/deck:translate-x-2'
					}`}
				></div>
			{/if}

			<button
				type="button"
				onclick={() => handleSelect(-1)}
				onmouseenter={() => (hoveredSide = 'right')}
				onmouseleave={() => (hoveredSide = null)}
				disabled={isAnimating}
				style="--team-accent: {rightColors.badgeBg}; --team-glow: {rightGlowColor};"
				class={`duel-card duel-card-bottom group relative z-10 w-full h-full rounded-2xl md:rounded-3xl overflow-hidden border-0 transition-all duration-300 cursor-pointer active:scale-[0.98] bg-white/90 dark:bg-zinc-900/90 md:bg-zinc-900 backdrop-blur-md text-right md:text-left ${
					lastSelectedSide === 'right' || lastSelectedSide === 'tie'
						? 'win-animation duel-card-active'
						: lastSelectedSide === 'left'
							? 'lose-animation lose-right'
							: 'duel-card-idle'
				}`}
			>
				{#key rightMember?.id}
					<div
						in:fade={{ duration: 160 }}
						out:fade={{ duration: 120 }}
						class="card-draw-right absolute inset-0 w-full h-full flex flex-row-reverse md:block"
					>
						<!-- Mobile Team Gradient Wash (Mirrored) -->
						<div
							aria-hidden="true"
							class="md:hidden absolute inset-0 opacity-[0.1] dark:opacity-[0.18] pointer-events-none"
							style="background: linear-gradient(240deg, {rightColors.badgeBg} 0%, transparent 72%);"
						></div>

						<!-- Portrait Photo (Right side on mobile, Full bleed on desktop) -->
						<div
							class="relative h-full aspect-[3/4] shrink-0 md:w-full md:h-full md:aspect-auto overflow-hidden bg-slate-100 dark:bg-zinc-800"
						>
							<OptimizedImage
								src={getExternalMediaUrl(rightMember?.img_medium) || ''}
								blurHash={rightMember?.blurHash || ''}
								alt={rightMember?.name || ''}
								loading="eager"
								class="w-full h-full object-cover object-top transition-transform duration-700 md:group-hover:scale-105"
								sizes="(max-width: 768px) 45vw, 40vw"
							/>
							<img
								src={getMemberFrame(rightMember?.member_type) || ''}
								alt="member frame"
								class="absolute inset-0 w-full h-full object-fill pointer-events-none z-10"
							/>
							<!-- Desktop bottom gradient overlay -->
							<div
								class="hidden md:block absolute inset-0 bg-gradient-to-t from-black/95 via-black/30 to-transparent z-20"
							></div>
						</div>

						<!-- Mobile Editorial Info Panel (Left side of mirrored banner) -->
						<div
							class="md:hidden relative flex-1 min-w-0 h-full px-3.5 py-3 flex flex-col justify-center items-end gap-1.5 z-20 overflow-hidden"
						>
							{#if RightTeamIcon}
								<div
									aria-hidden="true"
									class="absolute -left-3 -bottom-3 opacity-[0.08] dark:opacity-[0.12] pointer-events-none"
									style="color: {rightColors.badgeBg};"
								>
									<RightTeamIcon size={84} fill="currentColor" />
								</div>
							{/if}

							<div class="flex flex-wrap items-center justify-end gap-1.5">
								<span
									class="px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider bg-slate-100 dark:bg-zinc-800 text-slate-600 dark:text-zinc-300 border border-slate-200/70 dark:border-zinc-700"
								>
									{t('theater.sorter.genLabel', { gen: rightMember?.generation ?? '' })}
								</span>
								{#if formatTeamLabel(rightMember?.member_type)}
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider text-white shadow-sm"
										style="background-color: {rightColors.badgeBg};"
									>
										{#if RightTeamIcon}
											<RightTeamIcon size={9} fill="currentColor" />
										{/if}
										{formatTeamLabel(rightMember?.member_type)}
									</span>
								{/if}
							</div>

							<div class="space-y-0.5">
								<h3
									class="text-base sm:text-lg font-black leading-tight text-slate-900 dark:text-white line-clamp-2 tracking-tight"
								>
									{rightMember?.name}
								</h3>
								{#if rightMember?.nickname && rightMember.nickname !== rightMember.name}
									<p
										class="text-[11px] font-bold uppercase tracking-wider opacity-75"
										style="color: {rightColors.badgeText};"
									>
										{rightMember.nickname}
									</p>
								{/if}
							</div>
						</div>

						<!-- Desktop Info Overlay -->
						<div class="hidden md:flex flex-col gap-1.5 absolute bottom-4 left-4 right-4 z-30">
							<div class="flex flex-wrap items-center gap-1.5">
								{#if formatTeamLabel(rightMember?.member_type)}
									<span
										class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-black uppercase tracking-wider text-white shadow-sm"
										style="background-color: {rightColors.badgeBg};"
									>
										{#if RightTeamIcon}
											<RightTeamIcon size={10} fill="currentColor" />
										{/if}
										{formatTeamLabel(rightMember?.member_type)}
									</span>
								{/if}
								<span
									class="px-2 py-0.5 rounded-md text-[10px] font-black uppercase tracking-widest bg-white/15 backdrop-blur-md text-white border border-white/20"
								>
									{t('theater.sorter.genLabel', { gen: rightMember?.generation ?? '' })}
								</span>
							</div>
							<h3 class="text-white text-xl font-black leading-tight drop-shadow-md line-clamp-2">
								{rightMember?.name}
							</h3>
						</div>

						<!-- Win Streak Badge -->
						{#if rightStreak > 0}
							<div
								in:fade={{ duration: 200 }}
								class="absolute top-2.5 left-2.5 md:top-3.5 md:left-3.5 z-30 inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-500 text-white text-[10px] font-black uppercase tracking-wider shadow-lg shadow-amber-500/30"
							>
								<Flame size={11} fill="currentColor" />
								{rightStreak}x
							</div>
						{/if}

						<!-- Desktop Keyboard Hint -->
						<div
							class="hidden md:flex absolute top-3.5 right-3.5 z-30 w-7 h-7 rounded-lg bg-black/45 backdrop-blur-md border border-white/20 text-white/85 text-xs font-black items-center justify-center group-hover:bg-white group-hover:text-slate-900 transition-colors"
						>
							&rarr;
						</div>
					</div>
				{/key}

				<!-- Win / Lose Feedback Overlay -->
				{#if lastSelectedSide === 'right' || lastSelectedSide === 'tie'}
					<div
						class="absolute inset-0 flex items-center justify-center z-50 pointer-events-none bg-black/10 overflow-hidden"
					>
						<div class="win-sheen absolute inset-0"></div>
						{#each BURST_PARTICLES as p}
							{@const BurstIcon = RightTeamIcon ?? Heart}
							<span
								class="particle-burst absolute"
								style="--tx: {p.x}px; --ty: {p.y}px; --rot: {p.rot}deg; animation-delay: {p.delay}ms; color: {rightColors.badgeBg};"
							>
								<BurstIcon size={p.size} fill="currentColor" class="drop-shadow-md" />
							</span>
						{/each}
						<Heart
							class="fill-current w-16 h-16 md:w-20 md:h-20 heart-float drop-shadow-xl"
							style="color: {rightColors.badgeBg};"
						/>
					</div>
				{:else if lastSelectedSide === 'left'}
					<div class="absolute inset-0 flex items-center justify-center z-50 pointer-events-none">
						<div class="w-16 h-16 md:w-20 md:h-20 heart-break flex items-center justify-center">
							<svg viewBox="0 0 24 24" class="w-full h-full drop-shadow-lg">
								<path
									d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"
									fill="#94a3b8"
								/>
								<path
									d="M12 5l-2 3 4 3-3 4 3 3-2 3"
									stroke="white"
									stroke-width="2"
									fill="none"
									stroke-linecap="round"
									stroke-linejoin="round"
								/>
							</svg>
						</div>
					</div>
				{/if}
			</button>
		</div>
	</div>

	<!-- Bottom Action Dock (Thumb-Zone on Mobile, Centered Pill on Desktop) -->
	<div class="w-full max-w-md md:max-w-3xl flex flex-col items-center gap-2 z-10 shrink-0 pb-safe">
		<div
			class="w-full md:w-fit grid grid-cols-3 md:flex items-center gap-1.5 md:gap-2 p-1.5 bg-white/80 dark:bg-zinc-900/75 backdrop-blur-xl rounded-full shadow-lg border border-black/5 dark:border-white/10"
		>
			<button
				type="button"
				onclick={restart}
				class="h-11 px-4 md:px-6 font-black rounded-full transition-all text-xs md:text-sm cursor-pointer whitespace-nowrap flex items-center justify-center gap-1.5 text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-950/30 active:scale-95"
			>
				<ArrowLeft size={16} />
				{t('theater.sorter.exit')}
			</button>
			<button
				type="button"
				onclick={undo}
				disabled={!hasHistory || isAnimating}
				class="h-11 px-4 md:px-6 bg-amber-50 dark:bg-amber-950/30 hover:bg-amber-100/80 dark:hover:bg-amber-950/50 text-amber-600 dark:text-amber-400 font-black rounded-full transition-all text-xs md:text-sm cursor-pointer disabled:opacity-35 disabled:cursor-not-allowed whitespace-nowrap flex items-center justify-center gap-1.5 shadow-sm border border-amber-200/60 dark:border-amber-900/30 active:scale-95"
			>
				<RotateCcw size={16} />
				{t('theater.sorter.undo')}
				<kbd
					class="hidden md:inline-flex items-center px-1.5 py-0.5 text-[10px] font-bold rounded bg-amber-500/10 text-amber-700 dark:text-amber-300"
					>Z</kbd
				>
			</button>
			<button
				type="button"
				onclick={() => handleSelect(0)}
				disabled={isAnimating}
				class="h-11 px-4 md:px-6 bg-slate-900 dark:bg-white hover:bg-slate-800 dark:hover:bg-zinc-100 text-white dark:text-slate-900 font-black rounded-full transition-all text-xs md:text-sm cursor-pointer whitespace-nowrap flex items-center justify-center gap-1.5 shadow-md active:scale-95"
			>
				<Equal size={16} />
				{t('theater.sorter.tie')}
				<kbd
					class="hidden md:inline-flex items-center px-1.5 py-0.5 text-[10px] font-bold rounded bg-white/15 dark:bg-black/10 text-white/80 dark:text-slate-700"
					>Space</kbd
				>
			</button>
		</div>
	</div>
</div>

<style>
	.deck-card-back-1 {
		border: 1.5px solid color-mix(in srgb, var(--team-accent) 38%, rgba(148, 163, 184, 0.45));
	}

	.deck-card-back-2 {
		border: 1.5px solid color-mix(in srgb, var(--team-accent) 24%, rgba(148, 163, 184, 0.35));
	}

	.duel-card::after {
		content: '';
		position: absolute;
		inset: 0;
		border-radius: inherit;
		pointer-events: none;
		z-index: 40;
		box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--team-accent) 60%, transparent);
		transition: box-shadow 0.25s ease;
	}

	.duel-card-idle {
		box-shadow: 0 12px 28px -10px rgba(0, 0, 0, 0.14);
	}

	/* Mobile: Top card glows UPWARD, Bottom card glows DOWNWARD */
	.duel-card-top.duel-card-idle:hover,
	.duel-card-top.duel-card-idle:active,
	.duel-card-top.duel-card-idle:focus-visible,
	.duel-card-top.duel-card-active {
		box-shadow: 0 -14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
	}

	.duel-card-bottom.duel-card-idle:hover,
	.duel-card-bottom.duel-card-idle:active,
	.duel-card-bottom.duel-card-idle:focus-visible,
	.duel-card-bottom.duel-card-active {
		box-shadow: 0 14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
	}

	/* Desktop: Left card glows LEFT, Right card glows RIGHT */
	@media (min-width: 768px) {
		.duel-card-top.duel-card-idle:hover,
		.duel-card-top.duel-card-idle:active,
		.duel-card-top.duel-card-idle:focus-visible,
		.duel-card-top.duel-card-active {
			box-shadow: -12px 14px 40px -8px color-mix(in srgb, var(--team-glow) 55%, transparent);
		}

		.duel-card-bottom.duel-card-idle:hover,
		.duel-card-bottom.duel-card-idle:active,
		.duel-card-bottom.duel-card-idle:focus-visible,
		.duel-card-bottom.duel-card-active {
			box-shadow: 12px 14px 40px -8px color-mix(in srgb, var(--team-glow) 55%, transparent);
		}
	}

	.duel-card-idle:hover::after,
	.duel-card-idle:active::after,
	.duel-card-idle:focus-visible::after,
	.duel-card-active::after {
		box-shadow: inset 0 0 0 4px var(--team-accent);
	}

	.lose-animation::after {
		box-shadow: inset 0 0 0 0 transparent;
	}

	.animate-vs-idle {
		animation: vs-idle 2.8s ease-in-out infinite;
	}

	@keyframes vs-idle {
		0%,
		100% {
			transform: scale(1);
		}
		50% {
			transform: scale(1.06);
		}
	}

	.progress-shimmer {
		background: linear-gradient(
			90deg,
			transparent 0%,
			rgba(255, 255, 255, 0.35) 50%,
			transparent 100%
		);
		animation: shimmer 2.2s infinite;
	}

	@keyframes shimmer {
		0% {
			transform: translateX(-100%);
		}
		100% {
			transform: translateX(100%);
		}
	}

	/* Selection Animations */
	.win-animation {
		animation: win 0.45s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
		z-index: 40;
		box-shadow: 0 0 36px color-mix(in srgb, var(--team-accent) 50%, transparent);
	}

	.lose-animation {
		filter: grayscale(0.85);
	}

	.lose-left {
		animation: lose-left 0.45s cubic-bezier(0.32, 0, 0.67, 0) forwards;
	}

	.lose-right {
		animation: lose-right 0.45s cubic-bezier(0.32, 0, 0.67, 0) forwards;
	}

	@keyframes win {
		0% {
			transform: scale(1);
		}
		42% {
			transform: scale(1.045);
		}
		100% {
			transform: scale(1);
		}
	}

	@keyframes lose-left {
		0% {
			opacity: 1;
			transform: translateX(0) rotate(0deg);
		}
		100% {
			opacity: 0.08;
			transform: translateX(-44px) rotate(-6deg);
		}
	}

	@keyframes lose-right {
		0% {
			opacity: 1;
			transform: translateX(0) rotate(0deg);
		}
		100% {
			opacity: 0.08;
			transform: translateX(44px) rotate(6deg);
		}
	}

	.card-draw-left {
		animation: card-draw-left 0.28s cubic-bezier(0.22, 1, 0.36, 1);
	}

	.card-draw-right {
		animation: card-draw-right 0.28s cubic-bezier(0.22, 1, 0.36, 1);
	}

	@keyframes card-draw-left {
		0% {
			transform: scale(0.95) rotate(-1.5deg);
		}
		100% {
			transform: scale(1) rotate(0deg);
		}
	}

	@keyframes card-draw-right {
		0% {
			transform: scale(0.95) rotate(1.5deg);
		}
		100% {
			transform: scale(1) rotate(0deg);
		}
	}

	.win-sheen {
		background: linear-gradient(
			115deg,
			transparent 20%,
			rgba(255, 255, 255, 0.45) 50%,
			transparent 80%
		);
		animation: win-sheen 0.42s ease-out forwards;
	}

	@keyframes win-sheen {
		0% {
			transform: translateX(-120%);
		}
		100% {
			transform: translateX(120%);
		}
	}

	.particle-burst {
		opacity: 0;
		animation: particle-burst 0.45s cubic-bezier(0.16, 1, 0.3, 1) forwards;
	}

	@keyframes particle-burst {
		0% {
			transform: translate(0, 0) scale(0.2) rotate(0deg);
			opacity: 0;
		}
		25% {
			opacity: 1;
		}
		100% {
			transform: translate(var(--tx), var(--ty)) scale(1.1) rotate(var(--rot));
			opacity: 0;
		}
	}

	.vs-pulse {
		animation: vs-pulse 0.45s ease-in-out;
	}

	@keyframes vs-pulse {
		0% {
			transform: scale(1);
		}
		50% {
			transform: scale(1.45) rotate(10deg);
		}
		100% {
			transform: scale(1);
		}
	}

	.heart-float {
		animation: heart-float 0.45s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
	}

	@keyframes heart-float {
		0% {
			transform: scale(0) translateY(16px);
			opacity: 0;
		}
		40% {
			transform: scale(1.2) translateY(-16px);
			opacity: 1;
		}
		100% {
			transform: scale(1) translateY(-48px);
			opacity: 0;
		}
	}

	.heart-break {
		animation: heart-break 0.45s ease-in forwards;
	}

	@keyframes heart-break {
		0% {
			transform: scale(1);
			opacity: 1;
		}
		100% {
			transform: scale(0.5);
			opacity: 0;
		}
	}
</style>
