<script lang="ts">
	import { onMount, onDestroy } from 'svelte';
	import { Equal, RotateCcw, ArrowLeft, Heart, Flame, Sparkles, Zap, Crown } from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import type { Member } from '$lib/apis/members';
	import { fade, scale } from 'svelte/transition';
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
	const isComplete = $derived(displayProgress >= 100);
	const deckLayers = $derived(displayProgress < 45 ? 2 : displayProgress < 85 ? 1 : 0);

	const progressStage = $derived.by(() => {
		if (displayProgress >= 85) {
			return {
				tier: 4,
				label: t('theater.sorter.stages.finalStretch') || 'Final Stretch!',
				icon: Crown,
				fillIcon: true,
				iconAnim: 'animate-bounce-subtle',
				showSheen: true,
				badgeClass:
					'bg-gradient-to-r from-red-600 via-amber-500 to-yellow-400 text-white border-amber-200/60 shadow-lg shadow-amber-500/40'
			};
		}
		if (displayProgress >= 55) {
			return {
				tier: 3,
				label: t('theater.sorter.stages.toughChoices') || 'Tough Choices!',
				icon: Flame,
				fillIcon: true,
				iconAnim: 'stage-flame',
				showSheen: true,
				badgeClass:
					'bg-gradient-to-r from-rose-600 via-red-500 to-orange-500 text-white border-white/25 shadow-md shadow-rose-500/35'
			};
		}
		if (displayProgress >= 25) {
			return {
				tier: 2,
				label: t('theater.sorter.stages.heatingUp') || 'Heating Up',
				icon: Zap,
				fillIcon: true,
				iconAnim: '',
				showSheen: false,
				badgeClass:
					'bg-gradient-to-r from-red-600 to-rose-500 text-white border-white/20 shadow-md shadow-red-500/25'
			};
		}
		return {
			tier: 1,
			label: t('theater.sorter.stages.warmup') || 'Warm Up',
			icon: Sparkles,
			fillIcon: false,
			iconAnim: '',
			showSheen: false,
			badgeClass:
				'bg-white/90 dark:bg-zinc-900/90 text-slate-700 dark:text-zinc-200 border-black/10 dark:border-white/10 shadow-sm'
		};
	});

	const MILESTONES = [25, 50, 75];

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
		{ x: 66, y: -48, rot: 26, delay: 10, size: 15 },
		{ x: -74, y: 12, rot: -18, delay: 20, size: 14 },
		{ x: 74, y: 14, rot: 22, delay: 5, size: 16 },
		{ x: -46, y: 62, rot: -35, delay: 15, size: 13 },
		{ x: 50, y: 58, rot: 32, delay: 25, size: 14 }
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
		class="pointer-events-none fixed inset-0 overflow-hidden z-0 transition-opacity duration-300"
	>
		<div
			class="absolute top-[6%] left-1/2 -translate-x-1/2 md:top-1/2 md:-translate-y-1/2 md:left-[-12rem] md:translate-x-0 w-[30rem] h-[24rem] md:w-[44rem] md:h-[44rem] rounded-full transition-opacity duration-300"
			style="background: radial-gradient(circle, {leftGlowColor} 0%, transparent 68%); opacity: {getAmbientGlowOpacity(
				leftMember?.member_type,
				'left'
			)};"
		></div>
		<div
			class="absolute bottom-[4%] left-1/2 -translate-x-1/2 md:bottom-auto md:top-1/2 md:-translate-y-1/2 md:left-auto md:right-[-12rem] md:translate-x-0 w-[30rem] h-[24rem] md:w-[44rem] md:h-[44rem] rounded-full transition-opacity duration-300"
			style="background: radial-gradient(circle, {rightGlowColor} 0%, transparent 68%); opacity: {getAmbientGlowOpacity(
				rightMember?.member_type,
				'right'
			)};"
		></div>
	</div>

	<!-- Top Stage Progress Gauge -->
	<div class="w-full max-w-md md:max-w-3xl z-10 shrink-0 space-y-2">
		<div class="flex items-center justify-between gap-2 px-0.5">
			<div class="flex items-center gap-2 min-w-0">
				{#key progressStage.tier}
					<span
						class={`stage-badge stage-pop relative overflow-hidden inline-flex items-center gap-1.5 pl-2 pr-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border backdrop-blur-md transition-all duration-300 ${progressStage.badgeClass}`}
					>
						{#if progressStage.showSheen}
							<span aria-hidden="true" class="stage-sheen absolute inset-0 pointer-events-none"
							></span>
						{/if}
						<span
							class={`relative z-10 inline-flex items-center justify-center w-4 h-4 rounded-full ${
								progressStage.tier === 1
									? 'bg-red-500/10 text-red-600 dark:text-red-400'
									: 'bg-white/20 text-white'
							}`}
						>
							<progressStage.icon
								class={`w-2.5 h-2.5 shrink-0 ${progressStage.iconAnim}`}
								fill={progressStage.fillIcon ? 'currentColor' : 'none'}
							/>
						</span>
						<span class="relative z-10 truncate drop-shadow-sm">{progressStage.label}</span>
					</span>
				{/key}
			</div>

			<div class="flex items-center gap-1.5 shrink-0">
				<span
					class={`px-2 py-0.5 rounded-full text-xs font-black tabular-nums tracking-wider transition-all duration-300 ${
						isFinalStretch
							? 'bg-amber-500/15 text-amber-600 dark:text-amber-400 ring-1 ring-amber-500/30'
							: 'bg-white/80 dark:bg-zinc-900/80 text-red-600 dark:text-red-400 ring-1 ring-black/5 dark:ring-white/10'
					} ${isAnimating ? 'scale-110' : 'scale-100'}`}
				>
					{displayProgress}%
				</span>
			</div>
		</div>

		<div class="flex items-center gap-2">
			<div
				class="relative flex-1 h-3.5 bg-white/85 dark:bg-zinc-900/90 rounded-full p-[3px] shadow-inner ring-1 ring-black/10 dark:ring-white/10 backdrop-blur-md"
			>
				<!-- Milestone Nodes (25%, 50%, 75%) -->
				{#each MILESTONES as mark}
					{@const reached = displayProgress >= mark}
					<div
						aria-hidden="true"
						class={`absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-1.5 h-1.5 rounded-full z-20 transition-all duration-300 pointer-events-none ${
							reached
								? 'bg-white shadow-[0_0_6px_rgba(255,255,255,0.95)] scale-110'
								: 'bg-slate-300/80 dark:bg-zinc-700'
						}`}
						style="left: {mark}%;"
					></div>
				{/each}

				<!-- Team-Fusion Gradient Fill with Moving Energy Stripes -->
				<div class="relative w-full h-full rounded-full overflow-hidden">
					<div
						class="h-full rounded-full transition-all duration-500 ease-out relative overflow-hidden"
						style={isFinalStretch
							? `width: ${Math.max(displayProgress, 4)}%; background: linear-gradient(90deg, #dc2626 0%, #f59e0b 55%, #fde047 100%); box-shadow: 0 0 14px rgba(245, 158, 11, 0.7);`
							: `width: ${Math.max(displayProgress, 4)}%; background: linear-gradient(90deg, ${leftGlowColor} 0%, ${rightGlowColor} 100%); box-shadow: 0 0 12px color-mix(in srgb, ${rightGlowColor} 55%, transparent);`}
					>
						<div class="progress-stripes absolute inset-0 opacity-30"></div>
						<div class="progress-shimmer absolute inset-0"></div>
					</div>
				</div>

				<!-- Traveling Radiant Orb at Progress Tip -->
				<div
					aria-hidden="true"
					class={`absolute top-1/2 -translate-y-1/2 -translate-x-1/2 z-30 pointer-events-none transition-all duration-500 ease-out flex items-center justify-center ${
						isAnimating ? 'scale-125' : 'scale-100'
					}`}
					style="left: clamp(8px, {displayProgress}%, calc(100% - 6px));"
				>
					<span
						class="absolute w-5 h-5 rounded-full animate-ping opacity-40"
						style="background-color: {isFinalStretch ? '#f59e0b' : rightGlowColor};"
					></span>
					<span
						class="relative w-3.5 h-3.5 rounded-full bg-white border-2 shadow-md"
						style="border-color: {isFinalStretch
							? '#f59e0b'
							: rightGlowColor}; box-shadow: 0 0 10px {isFinalStretch
							? 'rgba(245, 158, 11, 0.8)'
							: rightGlowColor};"
					></span>
				</div>
			</div>

			<!-- Finish-Line Crown Trophy -->
			<div
				aria-hidden="true"
				class={`w-7 h-7 rounded-full shrink-0 flex items-center justify-center border transition-all duration-500 ${
					isFinalStretch
						? 'bg-gradient-to-br from-amber-400 to-yellow-500 text-amber-950 border-amber-200 shadow-lg shadow-amber-500/40 scale-110'
						: displayProgress >= 55
							? 'bg-rose-50 dark:bg-rose-950/40 text-rose-500 dark:text-rose-400 border-rose-200 dark:border-rose-900/50'
							: 'bg-white/80 dark:bg-zinc-900/80 text-slate-300 dark:text-zinc-600 border-black/10 dark:border-white/10'
				}`}
			>
				<Crown class="w-3.5 h-3.5" fill={isFinalStretch ? 'currentColor' : 'none'} />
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
			class={`group/deck relative z-10 w-full flex-1 md:flex-none min-h-0 max-h-[240px] md:max-h-none md:aspect-[3/4] transition-opacity duration-200 ${
				hoveredSide === 'right' && !isAnimating ? 'md:opacity-70' : ''
			}`}
		>
			<!-- Photocard Stack Backing Layers (thin out as progress approaches 100%) -->
			{#if deckLayers >= 2}
				<div
					aria-hidden="true"
					out:fade={{ duration: 200 }}
					class="deck-card-back-2 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-200 -translate-y-5 scale-x-[0.88] rotate-[1deg] md:translate-y-3 md:-translate-x-3 md:scale-x-100 md:-rotate-3 md:group-hover/deck:-rotate-4 md:group-hover/deck:-translate-x-4 bg-slate-50/95 dark:bg-zinc-900/85 shadow-md"
				></div>
			{/if}
			{#if deckLayers >= 1}
				<div
					aria-hidden="true"
					out:fade={{ duration: 200 }}
					class={`deck-card-back-1 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-200 bg-white dark:bg-zinc-800 shadow-lg ${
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
				class={`duel-card duel-card-top group relative z-10 w-full h-full rounded-2xl md:rounded-3xl overflow-hidden border-0 transition-shadow duration-200 cursor-pointer touch-manipulation bg-white dark:bg-zinc-900 md:bg-zinc-900 text-left ${
					lastSelectedSide === 'left' || lastSelectedSide === 'tie'
						? 'win-animation duel-card-active'
						: lastSelectedSide === 'right'
							? 'lose-animation lose-left'
							: 'duel-card-idle'
				}`}
			>
				{#key leftMember?.id}
					<div
						in:fade={{ duration: 110 }}
						out:fade={{ duration: 80 }}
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
								class="w-full h-full object-cover object-top md:transition-transform md:duration-500 md:group-hover:scale-105"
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
			class="relative z-40 flex items-center justify-center w-full md:w-auto -my-3 md:my-0 pointer-events-none shrink-0"
		>
			<div
				class="md:hidden absolute inset-x-6 h-px bg-gradient-to-r from-transparent via-red-500/35 to-transparent"
			></div>
			<div
				class={`relative w-11 h-11 md:w-14 md:h-14 rounded-full flex items-center justify-center font-black italic text-xs md:text-base tracking-tighter shadow-xl border-[3px] md:border-4 transition-colors duration-300 ${
					isFinalStretch
						? 'bg-gradient-to-br from-amber-500 to-red-600 text-white border-amber-200 dark:border-amber-400/80 shadow-amber-500/40'
						: 'bg-white dark:bg-zinc-900 text-red-600 dark:text-red-500 border-red-600 shadow-red-600/25'
				}`}
			>
				VS
			</div>
		</div>

		<!-- BOTTOM (Mobile) / RIGHT (Desktop) PHOTOCARD DECK -->
		<div
			style="--team-accent: {rightColors.badgeBg};"
			class={`group/deck relative z-10 w-full flex-1 md:flex-none min-h-0 max-h-[240px] md:max-h-none md:aspect-[3/4] transition-opacity duration-200 ${
				hoveredSide === 'left' && !isAnimating ? 'md:opacity-70' : ''
			}`}
		>
			<!-- Photocard Stack Backing Layers (thin out as progress approaches 100%) -->
			{#if deckLayers >= 2}
				<div
					aria-hidden="true"
					out:fade={{ duration: 200 }}
					class="deck-card-back-2 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-200 translate-y-5 scale-x-[0.88] -rotate-[1deg] md:translate-y-3 md:translate-x-3 md:scale-x-100 md:rotate-3 md:group-hover/deck:rotate-4 md:group-hover/deck:translate-x-4 bg-slate-50/95 dark:bg-zinc-900/85 shadow-md"
				></div>
			{/if}
			{#if deckLayers >= 1}
				<div
					aria-hidden="true"
					out:fade={{ duration: 200 }}
					class={`deck-card-back-1 absolute inset-0 rounded-2xl md:rounded-3xl pointer-events-none transition-transform duration-200 bg-white dark:bg-zinc-800 shadow-lg ${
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
				class={`duel-card duel-card-bottom group relative z-10 w-full h-full rounded-2xl md:rounded-3xl overflow-hidden border-0 transition-shadow duration-200 cursor-pointer touch-manipulation bg-white dark:bg-zinc-900 md:bg-zinc-900 text-right md:text-left ${
					lastSelectedSide === 'right' || lastSelectedSide === 'tie'
						? 'win-animation duel-card-active'
						: lastSelectedSide === 'left'
							? 'lose-animation lose-right'
							: 'duel-card-idle'
				}`}
			>
				{#key rightMember?.id}
					<div
						in:fade={{ duration: 110 }}
						out:fade={{ duration: 80 }}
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
								class="w-full h-full object-cover object-top md:transition-transform md:duration-500 md:group-hover:scale-105"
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

	<!-- Bottom Action Dock (iOS Liquid Glass Nav Capsule on Mobile, Centered Pill on Desktop) -->
	<div
		class="w-full max-w-[340px] md:max-w-3xl flex flex-col items-center gap-2 z-10 shrink-0 pb-[max(0.25rem,env(safe-area-inset-bottom))] md:pb-safe"
	>
		<div
			class="ios-liquid-glass w-full md:w-fit h-[58px] md:h-auto grid grid-cols-3 md:flex items-center gap-0.5 md:gap-2 p-1 md:p-1.5 rounded-full"
		>
			<button
				type="button"
				onclick={restart}
				class="h-full md:h-11 px-2 md:px-6 font-bold md:font-black rounded-full transition-all duration-200 cursor-pointer whitespace-nowrap flex flex-col md:flex-row items-center justify-center gap-[3px] md:gap-1.5 text-red-600 dark:text-red-400 hover:bg-black/[0.04] dark:hover:bg-white/[0.06] md:hover:bg-red-50 md:dark:hover:bg-red-950/30 active:scale-90 md:active:scale-95"
			>
				<ArrowLeft class="w-[19px] h-[19px] md:w-4 md:h-4" strokeWidth={2.2} />
				<span class="text-[9.5px] leading-none tracking-tight md:text-sm md:leading-normal">
					{t('theater.sorter.exit')}
				</span>
			</button>
			<button
				type="button"
				onclick={undo}
				disabled={!hasHistory || isAnimating}
				class="h-full md:h-11 px-2 md:px-6 md:bg-amber-50 md:dark:bg-amber-950/30 hover:bg-black/[0.04] dark:hover:bg-white/[0.06] md:hover:bg-amber-100/80 md:dark:hover:bg-amber-950/50 text-amber-600 dark:text-amber-400 font-bold md:font-black rounded-full transition-all duration-200 cursor-pointer disabled:opacity-35 disabled:cursor-not-allowed whitespace-nowrap flex flex-col md:flex-row items-center justify-center gap-[3px] md:gap-1.5 md:shadow-sm md:border md:border-amber-200/60 md:dark:border-amber-900/30 active:scale-90 md:active:scale-95"
			>
				<RotateCcw class="w-[19px] h-[19px] md:w-4 md:h-4" strokeWidth={2.2} />
				<span class="text-[9.5px] leading-none tracking-tight md:text-sm md:leading-normal">
					{t('theater.sorter.undo')}
				</span>
				<kbd
					class="hidden md:inline-flex items-center px-1.5 py-0.5 text-[10px] font-bold rounded bg-amber-500/10 text-amber-700 dark:text-amber-300"
					>Z</kbd
				>
			</button>
			<button
				type="button"
				onclick={() => handleSelect(0)}
				disabled={isAnimating}
				class="ios-liquid-glass-pill-active md:bg-none h-full md:h-11 px-2 md:px-6 md:bg-slate-900 md:dark:bg-white md:hover:bg-slate-800 md:dark:hover:bg-zinc-100 text-zinc-900 dark:text-white md:text-white md:dark:text-slate-900 font-bold md:font-black rounded-full transition-all duration-200 cursor-pointer whitespace-nowrap flex flex-col md:flex-row items-center justify-center gap-[3px] md:gap-1.5 md:shadow-md md:border-transparent active:scale-90 md:active:scale-95"
			>
				<Equal class="w-[19px] h-[19px] md:w-4 md:h-4" strokeWidth={2.3} />
				<span class="text-[9.5px] leading-none tracking-tight md:text-sm md:leading-normal">
					{t('theater.sorter.tie')}
				</span>
				<kbd
					class="hidden md:inline-flex items-center px-1.5 py-0.5 text-[10px] font-bold rounded bg-white/15 dark:bg-black/10 text-white/80 dark:text-slate-700"
					>Space</kbd
				>
			</button>
		</div>
	</div>

	<!-- 100% Complete Climax Transition Overlay -->
	{#if isComplete}
		<div
			in:fade={{ duration: 240 }}
			class="fixed inset-0 z-50 flex flex-col items-center justify-center px-6 bg-white/75 dark:bg-zinc-950/80 backdrop-blur-xl"
		>
			<div
				in:scale={{ start: 0.82, duration: 420 }}
				class="relative flex flex-col items-center text-center gap-5 max-w-sm"
			>
				<!-- Spinning Golden Radial Burst -->
				<div class="relative flex items-center justify-center w-28 h-28">
					<div
						aria-hidden="true"
						class="finale-rays absolute -inset-8 rounded-full opacity-55 dark:opacity-45 pointer-events-none"
					></div>
					<div
						aria-hidden="true"
						class="absolute inset-0 rounded-full bg-amber-400/25 animate-ping"
					></div>
					<div
						class="relative w-24 h-24 rounded-full bg-gradient-to-br from-amber-300 via-amber-500 to-red-600 flex items-center justify-center text-white shadow-2xl shadow-amber-500/50 border-4 border-white/80 dark:border-amber-200/40 finale-crown-pop"
					>
						<Crown class="w-11 h-11 drop-shadow-md" fill="currentColor" />
					</div>
				</div>

				<div class="space-y-1.5">
					<div
						class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-gradient-to-r from-red-600 via-amber-500 to-yellow-400 text-white text-[11px] font-black uppercase tracking-[0.2em] shadow-lg shadow-amber-500/30"
					>
						<Sparkles class="w-3.5 h-3.5" />
						{t('theater.sorter.completeTitle') || '100% Selesai!'}
					</div>
					<p class="text-base sm:text-lg font-black text-slate-900 dark:text-white tracking-tight">
						{t('theater.sorter.revealingResults') || 'Menyusun peringkat oshi terbaikmu...'}
					</p>
				</div>

				<!-- Mini Shuffling Cards Preview -->
				<div class="flex items-center justify-center gap-2 pt-1" aria-hidden="true">
					<span
						class="finale-card finale-card-1 w-6 h-8 rounded-md bg-gradient-to-br from-amber-600 to-amber-800 border border-amber-300/60 shadow-md"
					></span>
					<span
						class="finale-card finale-card-2 w-7 h-9 rounded-md bg-gradient-to-br from-yellow-400 to-amber-500 border border-yellow-100 shadow-lg shadow-amber-500/40"
					></span>
					<span
						class="finale-card finale-card-3 w-6 h-8 rounded-md bg-gradient-to-br from-slate-300 to-slate-500 border border-white/70 shadow-md"
					></span>
				</div>
			</div>
		</div>
	{/if}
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
	.duel-card-top.duel-card-idle:active,
	.duel-card-top.duel-card-idle:focus-visible,
	.duel-card-top.duel-card-active {
		box-shadow: 0 -14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
	}

	.duel-card-bottom.duel-card-idle:active,
	.duel-card-bottom.duel-card-idle:focus-visible,
	.duel-card-bottom.duel-card-active {
		box-shadow: 0 14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
	}

	@media (hover: hover) and (pointer: fine) {
		.duel-card-top.duel-card-idle:hover {
			box-shadow: 0 -14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
		}

		.duel-card-bottom.duel-card-idle:hover {
			box-shadow: 0 14px 36px -6px color-mix(in srgb, var(--team-glow) 55%, transparent);
		}

		.duel-card-idle:hover::after {
			box-shadow: inset 0 0 0 4px var(--team-accent);
		}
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

	.duel-card-idle:active::after,
	.duel-card-idle:focus-visible::after,
	.duel-card-active::after {
		box-shadow: inset 0 0 0 4px var(--team-accent);
	}

	.lose-animation::after {
		box-shadow: inset 0 0 0 0 transparent;
	}

	.stage-pop {
		animation: stage-pop 0.4s cubic-bezier(0.34, 1.56, 0.64, 1);
	}

	@keyframes stage-pop {
		0% {
			transform: scale(0.86);
			opacity: 0.5;
		}
		60% {
			transform: scale(1.06);
			opacity: 1;
		}
		100% {
			transform: scale(1);
			opacity: 1;
		}
	}

	.stage-sheen {
		background: linear-gradient(
			110deg,
			transparent 25%,
			rgba(255, 255, 255, 0.4) 50%,
			transparent 75%
		);
		animation: stage-sheen 2.6s ease-in-out infinite;
	}

	@keyframes stage-sheen {
		0% {
			transform: translateX(-140%);
		}
		45%,
		100% {
			transform: translateX(140%);
		}
	}

	.stage-flame {
		animation: stage-flame 1.2s ease-in-out infinite;
	}

	@keyframes stage-flame {
		0%,
		100% {
			transform: scale(1) rotate(-4deg);
		}
		50% {
			transform: scale(1.18) rotate(5deg);
		}
	}

	.animate-bounce-subtle {
		animation: bounce-subtle 1.4s ease-in-out infinite;
	}

	@keyframes bounce-subtle {
		0%,
		100% {
			transform: translateY(0);
		}
		50% {
			transform: translateY(-1.5px);
		}
	}

	.progress-stripes {
		background-image: repeating-linear-gradient(
			-55deg,
			rgba(255, 255, 255, 0.5) 0px,
			rgba(255, 255, 255, 0.5) 6px,
			transparent 6px,
			transparent 14px
		);
		background-size: 28px 28px;
		animation: progress-stripes 1.1s linear infinite;
	}

	@keyframes progress-stripes {
		0% {
			background-position: 0 0;
		}
		100% {
			background-position: 28px 0;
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

	/* Selection Animations (GPU-composited transform & opacity only for crisp mobile feel) */
	.win-animation {
		animation: win 0.24s cubic-bezier(0.22, 1, 0.36, 1) forwards;
		will-change: transform;
		box-shadow: 0 0 28px color-mix(in srgb, var(--team-accent) 45%, transparent);
	}

	.lose-left {
		animation: lose-left 0.24s cubic-bezier(0.4, 0, 1, 1) forwards;
		will-change: transform, opacity;
	}

	.lose-right {
		animation: lose-right 0.24s cubic-bezier(0.4, 0, 1, 1) forwards;
		will-change: transform, opacity;
	}

	@keyframes win {
		0% {
			transform: scale(1);
		}
		45% {
			transform: scale(1.018);
		}
		100% {
			transform: scale(1);
		}
	}

	@keyframes lose-left {
		0% {
			opacity: 1;
			transform: translate3d(0, 0, 0) rotate(0deg);
		}
		100% {
			opacity: 0.16;
			transform: translate3d(-28px, 0, 0) rotate(-3deg);
		}
	}

	@keyframes lose-right {
		0% {
			opacity: 1;
			transform: translate3d(0, 0, 0) rotate(0deg);
		}
		100% {
			opacity: 0.16;
			transform: translate3d(28px, 0, 0) rotate(3deg);
		}
	}

	.card-draw-left {
		animation: card-draw-left 0.16s cubic-bezier(0.22, 1, 0.36, 1);
	}

	.card-draw-right {
		animation: card-draw-right 0.16s cubic-bezier(0.22, 1, 0.36, 1);
	}

	@keyframes card-draw-left {
		0% {
			transform: scale(0.975);
		}
		100% {
			transform: scale(1);
		}
	}

	@keyframes card-draw-right {
		0% {
			transform: scale(0.975);
		}
		100% {
			transform: scale(1);
		}
	}

	.win-sheen {
		background: linear-gradient(
			115deg,
			transparent 20%,
			rgba(255, 255, 255, 0.45) 50%,
			transparent 80%
		);
		animation: win-sheen 0.24s ease-out forwards;
	}

	@keyframes win-sheen {
		0% {
			transform: translate3d(-120%, 0, 0);
		}
		100% {
			transform: translate3d(120%, 0, 0);
		}
	}

	.particle-burst {
		opacity: 0;
		animation: particle-burst 0.26s cubic-bezier(0.16, 1, 0.3, 1) forwards;
	}

	@keyframes particle-burst {
		0% {
			transform: translate3d(0, 0, 0) scale(0.2) rotate(0deg);
			opacity: 0;
		}
		25% {
			opacity: 1;
		}
		100% {
			transform: translate3d(var(--tx), var(--ty), 0) scale(1.05) rotate(var(--rot));
			opacity: 0;
		}
	}

	.heart-float {
		animation: heart-float 0.26s cubic-bezier(0.22, 1, 0.36, 1) forwards;
	}

	@keyframes heart-float {
		0% {
			transform: scale(0.4) translate3d(0, 12px, 0);
			opacity: 0;
		}
		40% {
			transform: scale(1.12) translate3d(0, -10px, 0);
			opacity: 1;
		}
		100% {
			transform: scale(0.95) translate3d(0, -32px, 0);
			opacity: 0;
		}
	}

	.heart-break {
		animation: heart-break 0.24s ease-in forwards;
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

	.finale-rays {
		background: repeating-conic-gradient(
			from 0deg,
			rgba(251, 191, 36, 0.35) 0deg 15deg,
			transparent 15deg 30deg
		);
		mask-image: radial-gradient(circle, black 30%, transparent 72%);
		-webkit-mask-image: radial-gradient(circle, black 30%, transparent 72%);
		animation: finale-spin 8s linear infinite;
	}

	@keyframes finale-spin {
		from {
			transform: rotate(0deg);
		}
		to {
			transform: rotate(360deg);
		}
	}

	.finale-crown-pop {
		animation: finale-crown-pop 0.55s cubic-bezier(0.34, 1.56, 0.64, 1);
	}

	@keyframes finale-crown-pop {
		0% {
			transform: scale(0.5) rotate(-14deg);
		}
		65% {
			transform: scale(1.1) rotate(5deg);
		}
		100% {
			transform: scale(1) rotate(0deg);
		}
	}

	.finale-card {
		animation: finale-card-bob 0.8s ease-in-out infinite;
	}

	.finale-card-1 {
		animation-delay: 0ms;
	}

	.finale-card-2 {
		animation-delay: 140ms;
	}

	.finale-card-3 {
		animation-delay: 280ms;
	}

	@keyframes finale-card-bob {
		0%,
		100% {
			transform: translateY(0) scale(1);
		}
		50% {
			transform: translateY(-6px) scale(1.08);
		}
	}
</style>
