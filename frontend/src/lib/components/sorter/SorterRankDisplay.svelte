<script lang="ts">
	import { onMount } from 'svelte';
	import { fade, fly } from 'svelte/transition';
	import { quintOut } from 'svelte/easing';
	import { confetti } from '@neoconfetti/svelte';
	import { Crown, Eye } from 'lucide-svelte';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import { getMemberFrame } from '$lib/constants';
	import { getTeamColors } from '$lib/constants/teamColors';
	import { OptimizedImage } from '$lib/components/common';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import SorterCardBack from './SorterCardBack.svelte';

	const { t } = useTranslation();

	interface ResultMember {
		id: string | number;
		name: string;
		nickname?: string;
		img?: string;
		img_medium?: string;
		blurHash?: string;
		member_type?: string;
		generation?: string;
		rank?: number;
	}

	interface Props {
		results: ResultMember[];
		layoutMode: 'card' | 'list';
		isPublic?: boolean;
		celebrate?: boolean;
	}

	let { results, layoutMode, isPublic = false, celebrate = false }: Props = $props();

	let flippedCards: Record<number, boolean> = $state({});
	let justRevealed: Record<number, boolean> = $state({});
	let autoRevealStarted = false;
	let isAutoRevealing = $state(false);
	let showConfetti = $state(false);
	let confettiFired = false;

	const top1Accent = $derived(getTeamColors(results[0]?.member_type || 'JKT48').badgeBg);
	const confettiColors = $derived([top1Accent, '#facc15', '#f59e0b', '#fb7185', '#ffffff']);
	const allCardsClosed = $derived(
		results.length > 0 && results.every((_, idx) => Boolean(flippedCards[idx]))
	);
	const showRevealAllButton = $derived(isAutoRevealing || allCardsClosed);

	let autoRevealTimers: number[] = [];

	function triggerKamiOshiCelebration() {
		if (!celebrate || confettiFired) return;
		confettiFired = true;
		showConfetti = true;
		if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') {
			navigator.vibrate([20, 40, 30]);
		}
	}

	function markJustRevealed(index: number) {
		justRevealed = { ...justRevealed, [index]: true };
		const timerId = window.setTimeout(() => {
			justRevealed = { ...justRevealed, [index]: false };
		}, 900);
		autoRevealTimers.push(timerId);
	}

	function toggleFlip(index: number) {
		const willOpen = Boolean(flippedCards[index]);
		flippedCards = { ...flippedCards, [index]: !flippedCards[index] };
		if (willOpen && index <= 2) {
			markJustRevealed(index);
			if (index === 0) triggerKamiOshiCelebration();
		}
	}

	function revealAllNow() {
		autoRevealTimers.forEach((timerId) => window.clearTimeout(timerId));
		autoRevealTimers = [];
		const next: Record<number, boolean> = {};
		for (let i = 0; i < results.length; i++) {
			next[i] = false;
		}
		flippedCards = next;
		isAutoRevealing = false;
		if (results.length > 0) {
			markJustRevealed(0);
			triggerKamiOshiCelebration();
		}
	}

	$effect.pre(() => {
		if (results.length > 0 && !autoRevealStarted) {
			autoRevealStarted = true;
			isAutoRevealing = true;

			const initial: Record<number, boolean> = {};
			for (let i = 0; i < results.length; i++) {
				initial[i] = true;
			}
			flippedCards = initial;
		}
	});

	onMount(() => {
		if (results.length > 0 && autoRevealStarted) {
			const lastIdx = results.length - 1;

			// Top 3 dramatic countdown: Rank 3 -> Rank 2 -> Rank 1 (Kami Oshi + Confetti!)
			const top3Schedule = [
				{ idx: 2, delay: 650 },
				{ idx: 1, delay: 1450 },
				{ idx: 0, delay: 2350 }
			];

			let currentTime = 650;
			for (const step of top3Schedule) {
				if (step.idx < results.length) {
					currentTime = step.delay;
					autoRevealTimers.push(
						window.setTimeout(() => {
							flippedCards = { ...flippedCards, [step.idx]: false };
							markJustRevealed(step.idx);
							if (step.idx === 0) {
								triggerKamiOshiCelebration();
							}
						}, step.delay)
					);
				}
			}

			// Domino wave from rank 4 to last, gradually accelerating
			currentTime += 550;
			const startGap = 240;
			const minGap = 65;
			for (let i = 3; i < results.length; i++) {
				const progress = (i - 3) / Math.max(1, lastIdx - 3);
				const gap = Math.max(minGap, startGap - progress * (startGap - minGap));

				const idx = i;
				autoRevealTimers.push(
					window.setTimeout(() => {
						flippedCards = { ...flippedCards, [idx]: false };
					}, currentTime)
				);
				currentTime += gap;
			}

			autoRevealTimers.push(
				window.setTimeout(() => {
					isAutoRevealing = false;
				}, currentTime + 200)
			);
		}

		return () => {
			autoRevealTimers.forEach((timerId) => window.clearTimeout(timerId));
		};
	});

	// Podium order for List View: 2 - 1 - 3 when >= 3 members, otherwise 1 - 2
	const podiumSlots = $derived.by(() => {
		if (results.length >= 3) {
			return [
				{ idx: 1, member: results[1], tier: 'silver' as const },
				{ idx: 0, member: results[0], tier: 'gold' as const },
				{ idx: 2, member: results[2], tier: 'bronze' as const }
			];
		}
		return results.slice(0, 2).map((member, idx) => ({
			idx,
			member,
			tier: idx === 0 ? ('gold' as const) : ('silver' as const)
		}));
	});
</script>

<div class="w-full relative">
	<!-- Kami Oshi Confetti Burst -->
	{#if showConfetti}
		<div
			data-screenshot-ignore="true"
			aria-hidden="true"
			class="fixed top-20 left-1/2 -translate-x-1/2 z-[60] pointer-events-none"
			use:confetti={{
				particleCount: 110,
				particleSize: 10,
				duration: 3200,
				force: 0.72,
				stageHeight: 900,
				stageWidth: 1400,
				colors: confettiColors
			}}
		></div>
	{/if}

	<!-- Floating Quick Reveal All pill while auto-reveal is running or when all cards are closed (zero layout shift) -->
	{#if showRevealAllButton}
		<div
			data-screenshot-ignore="true"
			in:fly={{ y: 16, duration: 220 }}
			out:fade={{ duration: 200 }}
			class="fixed bottom-6 left-1/2 -translate-x-1/2 z-[45] pointer-events-auto"
		>
			<button
				type="button"
				onclick={revealAllNow}
				class="inline-flex items-center gap-1.5 px-4 py-2 rounded-full text-xs font-black uppercase tracking-wider bg-white/95 dark:bg-zinc-900/95 hover:bg-red-50 dark:hover:bg-red-950/60 text-red-600 dark:text-red-400 border border-red-200/80 dark:border-red-900/50 shadow-xl shadow-black/10 backdrop-blur-md transition-all cursor-pointer active:scale-95 whitespace-nowrap"
			>
				<Eye class="w-3.5 h-3.5" />
				{t('theater.sorter.revealAll') || 'Buka Semua'}
			</button>
		</div>
	{/if}

	{#key layoutMode}
		<div in:fade={{ duration: 350 }}>
			{#if layoutMode === 'card'}
				<div class="grid grid-cols-3 sm:grid-cols-4 lg:grid-cols-6 gap-2 sm:gap-4 pt-2">
					{#each results as member, i (member.id)}
						<div
							in:fly={{ y: 20, delay: Math.min(i * 18, 450), duration: 480, easing: quintOut }}
							class={`relative group cursor-pointer flip-perspective ${justRevealed[i] ? (i === 0 ? 'reveal-pop-gold' : 'reveal-pop') : ''}`}
							onclick={() => toggleFlip(i)}
							onkeydown={(e) => e.key === 'Enter' && toggleFlip(i)}
							role="button"
							tabindex="0"
						>
							<!-- Floating Golden Crown for Revealed Rank #1 -->
							{#if i === 0 && !flippedCards[0]}
								<div
									in:fly={{ y: 8, duration: 380, easing: quintOut }}
									class="absolute -top-3 left-1/2 -translate-x-1/2 z-40 pointer-events-none"
								>
									<div
										class="w-7 h-7 sm:w-8 sm:h-8 rounded-full bg-gradient-to-br from-yellow-300 via-amber-400 to-amber-500 text-amber-950 flex items-center justify-center shadow-lg shadow-amber-500/45 border-2 border-yellow-100"
									>
										<Crown class="w-3.5 h-3.5 sm:w-4 sm:h-4" fill="currentColor" />
									</div>
								</div>
							{/if}

							<div
								class={`flip-card-inner aspect-[3/4] rounded-xl relative ${flippedCards[i] ? 'is-flipped' : 'group-hover:scale-[1.04]'}`}
							>
								<!-- FRONT FACE (Member Photo) -->
								<div
									data-card-face="front"
									data-card-visible={!flippedCards[i] ? 'true' : 'false'}
									class={`flip-card-face flip-card-front rounded-xl overflow-hidden border-2 transition-shadow ${
										i === 0
											? 'border-yellow-400 shadow-xl shadow-yellow-400/30 group-hover:shadow-yellow-400/50'
											: i === 1
												? 'border-slate-300 shadow-xl shadow-slate-300/25'
												: i === 2
													? 'border-amber-600 shadow-xl shadow-amber-700/20'
													: isPublic
														? 'border-slate-100 dark:border-zinc-800 shadow-lg'
														: 'border-zinc-100 dark:border-zinc-800 shadow-lg'
									}`}
									class:shiny-card={i <= 2}
								>
									<OptimizedImage
										src={getExternalMediaUrl(member.img_medium || '') || ''}
										blurHash={member.blurHash || ''}
										alt={member.name}
										loading="eager"
										class="w-full h-full object-cover transition-transform duration-500 ease-out group-hover:scale-108"
										sizes="(max-width: 640px) 33vw, 20vw"
									/>

									<img
										src={getMemberFrame(member.member_type || '') || ''}
										alt="member frame"
										class="absolute inset-0 w-full h-full object-fill pointer-events-none z-10"
									/>

									<div
										class="absolute inset-0 bg-gradient-to-t from-black/95 via-black/20 to-transparent z-20"
									></div>

									<div
										class={`absolute top-1.5 left-1.5 sm:top-3 sm:left-3 w-6 h-6 sm:w-8 sm:h-8 rounded-full flex items-center justify-center font-black text-[10px] sm:text-sm z-30 shadow-lg ${
											i === 0
												? 'bg-yellow-400 text-yellow-900 border-2 border-yellow-200'
												: i === 1
													? 'bg-slate-300 text-slate-800 border-2 border-slate-100'
													: i === 2
														? 'bg-amber-700 text-white border-2 border-amber-500'
														: isPublic
															? 'bg-white dark:bg-zinc-900 text-slate-900 dark:text-white border-2 border-slate-50 dark:border-zinc-800'
															: 'bg-white dark:bg-zinc-900 text-themed border-2 border-zinc-50 dark:border-zinc-800'
										}`}
									>
										{member.rank || i + 1}
									</div>

									<div
										class="absolute bottom-2 left-2 right-2 sm:bottom-4 sm:left-4 sm:right-4 z-30 text-left"
									>
										<h4
											class="font-black text-white text-[11px] leading-tight line-clamp-2 drop-shadow-md"
										>
											<span class="sm:hidden">{member.nickname || member.name}</span>
											<span class="hidden sm:inline">{member.name}</span>
										</h4>
										<span
											class="text-[7px] sm:text-[8px] font-black text-white/70 uppercase tracking-widest block -mt-0.5 whitespace-nowrap"
											>{t('theater.sorter.genLabel', { gen: member.generation || '' }) ||
												member.generation}</span
										>
									</div>
								</div>

								<!-- BACK FACE (Mystery Card Back) -->
								<div
									data-card-face="back"
									data-card-visible={flippedCards[i] ? 'true' : 'false'}
									class={`flip-card-face flip-card-back rounded-xl overflow-hidden border-2 ${
										i === 0
											? 'border-yellow-400 shadow-xl shadow-yellow-400/30 card-back-anticipation'
											: i === 1
												? 'border-slate-300 shadow-lg'
												: i === 2
													? 'border-amber-600 shadow-lg'
													: 'border-red-900/40 shadow-md'
									}`}
								>
									<SorterCardBack rank={member.rank || i + 1} />
								</div>
							</div>
						</div>
					{/each}
				</div>
			{:else}
				<div class="flex flex-col gap-0 max-w-3xl mx-auto w-full">
					<!-- True 2 - 1 - 3 Olympic Top 3 Podium -->
					<div
						class={`grid items-end gap-2 sm:gap-4 mb-5 pt-6 sm:pt-10 max-w-xl mx-auto w-full ${
							podiumSlots.length === 2 ? 'grid-cols-2 max-w-sm' : 'grid-cols-3'
						}`}
					>
						{#each podiumSlots as slot (slot.member.id)}
							{@const isGold = slot.tier === 'gold'}
							{@const isSilver = slot.tier === 'silver'}
							<div
								in:fly={{ y: 20, delay: slot.idx * 80, duration: 500, easing: quintOut }}
								class={`flex flex-col items-center group cursor-pointer relative w-full flip-perspective ${
									isGold ? '-mt-6 sm:-mt-10 z-30' : 'z-20'
								} ${justRevealed[slot.idx] ? (isGold ? 'reveal-pop-gold' : 'reveal-pop') : ''}`}
								onclick={() => toggleFlip(slot.idx)}
								onkeydown={(e) => e.key === 'Enter' && toggleFlip(slot.idx)}
								role="button"
								tabindex="0"
							>
								<!-- Floating Golden Crown above Rank #1 Podium -->
								{#if isGold && !flippedCards[0]}
									<div
										in:fly={{ y: 8, duration: 400, easing: quintOut }}
										class="absolute -top-4 sm:-top-5 left-1/2 -translate-x-1/2 z-40 pointer-events-none"
									>
										<div
											class="w-8 h-8 sm:w-10 sm:h-10 rounded-full bg-gradient-to-br from-yellow-300 via-amber-400 to-amber-500 text-amber-950 flex items-center justify-center shadow-xl shadow-amber-500/50 border-2 border-yellow-100"
										>
											<Crown class="w-4 h-4 sm:w-5 sm:h-5" fill="currentColor" />
										</div>
									</div>
								{/if}

								<div
									class={`flip-card-inner w-full aspect-[3/4] rounded-xl relative ${
										flippedCards[slot.idx] ? 'is-flipped' : 'group-hover:scale-[1.04]'
									}`}
								>
									<!-- FRONT FACE -->
									<div
										data-card-face="front"
										data-card-visible={!flippedCards[slot.idx] ? 'true' : 'false'}
										class={`flip-card-face flip-card-front rounded-xl overflow-hidden border-2 shiny-card ${
											isGold
												? 'border-yellow-400 shadow-2xl shadow-yellow-400/35 group-hover:shadow-yellow-400/55'
												: isSilver
													? 'border-slate-300 shadow-xl shadow-slate-300/25'
													: 'border-amber-600 shadow-xl shadow-amber-700/20'
										}`}
									>
										<OptimizedImage
											src={getExternalMediaUrl(slot.member.img_medium || '') || ''}
											blurHash={slot.member.blurHash || ''}
											alt={slot.member.name}
											loading="eager"
											class="w-full h-full object-cover transition-transform duration-500 ease-out group-hover:scale-108"
											sizes="(max-width: 640px) 33vw, 25vw"
										/>
										<img
											src={getMemberFrame(slot.member.member_type || '') || ''}
											alt="frame"
											class="absolute inset-0 w-full h-full object-fill pointer-events-none z-10"
										/>
										<div
											class="absolute inset-0 bg-gradient-to-t from-black/95 via-black/20 to-transparent z-20"
										></div>
										<div
											class={`absolute top-1.5 left-1.5 sm:top-3 sm:left-3 w-6 h-6 sm:w-8 sm:h-8 rounded-full flex items-center justify-center font-black text-[10px] sm:text-sm z-30 border-2 shadow-lg ${
												isGold
													? 'bg-yellow-400 text-yellow-900 border-yellow-200'
													: isSilver
														? 'bg-slate-300 text-slate-800 border-slate-100'
														: 'bg-amber-700 text-white border-amber-500'
											}`}
										>
											{slot.member.rank || slot.idx + 1}
										</div>

										<div
											class="absolute bottom-2 left-2 right-2 sm:bottom-4 sm:left-4 sm:right-4 z-30 text-left"
										>
											<h4
												class="font-black text-white text-[11px] sm:text-xs leading-tight line-clamp-2 drop-shadow-md"
											>
												{slot.member.name}
											</h4>
											<span
												class="text-[7px] sm:text-[8px] font-black text-white/70 uppercase tracking-widest block -mt-0.5 whitespace-nowrap"
												>{t('theater.sorter.genLabel', {
													gen: slot.member.generation || ''
												}) || slot.member.generation}</span
											>
										</div>
									</div>

									<!-- BACK FACE -->
									<div
										data-card-face="back"
										data-card-visible={flippedCards[slot.idx] ? 'true' : 'false'}
										class={`flip-card-face flip-card-back rounded-xl overflow-hidden border-2 ${
											isGold
												? 'border-yellow-400 shadow-2xl shadow-yellow-400/35 card-back-anticipation'
												: isSilver
													? 'border-slate-300 shadow-xl'
													: 'border-amber-600 shadow-xl'
										}`}
									>
										<SorterCardBack rank={slot.member.rank || slot.idx + 1} />
									</div>
								</div>
							</div>
						{/each}
					</div>

					{#if results.length > 3}
						<div class="grid grid-cols-1 md:grid-cols-2 gap-3 w-full">
							{#each results.slice(3) as member, i (member.id)}
								{@const idx = i + 3}
								<div
									in:fly={{
										y: 20,
										delay: Math.min(idx * 25, 450),
										duration: 480,
										easing: quintOut
									}}
									class={`flex items-center gap-3 bg-white dark:bg-zinc-900 rounded-xl p-2.5 border transition-all hover:scale-[1.02] hover:shadow-xl group relative overflow-hidden shadow-sm cursor-pointer ${
										isPublic
											? 'border-slate-100 dark:border-zinc-800 hover:border-red-600'
											: 'border-zinc-100 dark:border-zinc-800 hover:border-red-600'
									}`}
									onclick={() => toggleFlip(idx)}
									onkeydown={(e) => e.key === 'Enter' && toggleFlip(idx)}
									role="button"
									tabindex="0"
								>
									<div
										class={`rank-badge w-8 h-8 rounded-full flex items-center justify-center font-black text-xs shrink-0 z-30 bg-slate-100 dark:bg-zinc-800 border shadow-sm ${
											isPublic
												? 'text-slate-900 dark:text-white border-slate-200 dark:border-zinc-700'
												: 'text-themed border-zinc-200 dark:border-zinc-700'
										}`}
									>
										{member.rank || i + 4}
									</div>

									<div
										class="relative w-11 aspect-[3/4] shrink-0 z-30 flip-perspective"
										style="container-type:inline-size"
									>
										<div
											class={`flip-card-inner w-full h-full rounded-lg relative ${
												flippedCards[idx] ? 'is-flipped' : ''
											}`}
										>
											<div
												data-card-face="front"
												data-card-visible={!flippedCards[idx] ? 'true' : 'false'}
												class="flip-card-face flip-card-front rounded-lg overflow-hidden border border-slate-100 dark:border-zinc-800 shadow-sm shiny-card"
											>
												<OptimizedImage
													src={getExternalMediaUrl(member.img_medium || '') || ''}
													blurHash={member.blurHash || ''}
													alt={member.name}
													loading="eager"
													class="w-full h-full object-cover"
													sizes="48px"
												/>
												<img
													src={getMemberFrame(member.member_type || '') || ''}
													alt="member frame"
													class="absolute inset-0 w-full h-full object-fill pointer-events-none z-10 opacity-80"
												/>
											</div>
											<div
												data-card-face="back"
												data-card-visible={flippedCards[idx] ? 'true' : 'false'}
												class="flip-card-face flip-card-back rounded-lg overflow-hidden border border-red-900/40 shadow-sm"
											>
												<SorterCardBack rank={member.rank || i + 4} />
											</div>
										</div>
									</div>

									<div class="flex flex-col gap-0.5 z-30 min-w-0">
										<h4
											class={`font-black text-xs sm:text-sm tracking-tight leading-tight line-clamp-2 ${
												isPublic ? 'text-slate-900 dark:text-white' : 'text-themed'
											}`}
										>
											{member.name}
										</h4>
										<span
											class={`text-[9px] font-bold uppercase tracking-widest truncate whitespace-nowrap ${
												isPublic ? 'text-slate-400' : 'text-themed-secondary'
											}`}
											>{t('theater.sorter.genLabel', { gen: member.generation || '' }) ||
												member.generation}</span
										>
									</div>
								</div>
							{/each}
						</div>
					{/if}
				</div>
			{/if}
		</div>
	{/key}
</div>

<style>
	/* True 3D Card Flip */
	.flip-perspective {
		perspective: 1000px;
	}

	.flip-card-inner {
		transform-style: preserve-3d;
		transition:
			transform 0.65s cubic-bezier(0.22, 1, 0.36, 1),
			scale 0.35s cubic-bezier(0.22, 1, 0.36, 1);
	}

	.flip-card-inner.is-flipped {
		transform: rotateY(180deg);
	}

	.flip-card-face {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		backface-visibility: hidden;
		-webkit-backface-visibility: hidden;
	}

	.flip-card-front {
		transform: rotateY(0deg);
	}

	.flip-card-back {
		transform: rotateY(180deg);
	}

	/* Anticipation Pulse on Face-Down Kami Oshi (#1) Card */
	.card-back-anticipation {
		animation: card-anticipation 1.4s ease-in-out infinite;
	}

	@keyframes card-anticipation {
		0%,
		100% {
			box-shadow: 0 0 14px rgba(250, 204, 21, 0.3);
		}
		50% {
			box-shadow: 0 0 28px rgba(250, 204, 21, 0.65);
		}
	}

	/* Reveal Pop on Top 3 Flip */
	.reveal-pop {
		animation: reveal-pop 0.6s cubic-bezier(0.34, 1.56, 0.64, 1);
	}

	.reveal-pop-gold {
		animation: reveal-pop-gold 0.75s cubic-bezier(0.34, 1.56, 0.64, 1);
	}

	@keyframes reveal-pop {
		0% {
			transform: scale(1);
		}
		45% {
			transform: scale(1.06);
		}
		100% {
			transform: scale(1);
		}
	}

	@keyframes reveal-pop-gold {
		0% {
			transform: scale(1);
		}
		40% {
			transform: scale(1.09);
		}
		100% {
			transform: scale(1);
		}
	}

	.shiny-card::after {
		content: '';
		position: absolute;
		top: -50%;
		left: -50%;
		width: 200%;
		height: 200%;
		background: linear-gradient(
			45deg,
			transparent 20%,
			rgba(255, 255, 255, 0.1) 35%,
			rgba(255, 255, 255, 0.22) 40%,
			rgba(255, 255, 255, 0.1) 45%,
			transparent 60%
		);
		transform: rotate(-45deg);
		animation: shine 6s infinite;
		pointer-events: none;
		z-index: 25;
	}

	@keyframes shine {
		0% {
			transform: translateX(-100%) rotate(-45deg);
		}
		20%,
		100% {
			transform: translateX(100%) rotate(-45deg);
		}
	}
</style>
