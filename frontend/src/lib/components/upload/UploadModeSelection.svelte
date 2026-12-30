<script lang="ts">
	import {
		ScanLine,
		Keyboard,
		X,
		Image,
		Layers,
		CircleCheck,
		CircleX,
		Lightbulb,
		Info
	} from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { TICKET_EXAMPLE_BASE64 } from '$lib/constants/ticketExample';

	interface Props {
		onScanClick: () => void;
		onManualClick: () => void;
		onCancel: () => void;
	}

	let { onScanClick, onManualClick, onCancel }: Props = $props();

	const { t } = useTranslation();

	let showExample = $state(false);
	let exampleTab = $state<'multi' | 'single'>('multi');

	const multiGoodSeats = ['A-1', 'A-2', 'A-3', 'A-4', 'A-5', 'A-6'];

	const openExample = (tab: 'multi' | 'single') => {
		exampleTab = tab;
		showExample = true;
	};
</script>

<div class="min-h-[80vh] flex flex-col items-center justify-center p-4 max-w-4xl mx-auto">
	<div class="hidden sm:block text-center mb-6 sm:mb-10">
		<h2 class="text-2xl sm:text-3xl font-black text-gray-800 dark:text-white mb-2">
			{t('upload.title')}
		</h2>
		<p class="text-sm sm:text-base text-gray-500 dark:text-gray-400">{t('upload.subtitle')}</p>
	</div>
	<div class="grid md:grid-cols-2 gap-4 sm:gap-6 w-full px-2 sm:px-0">
		<button
			onclick={onScanClick}
			class="group relative overflow-hidden bg-white dark:bg-zinc-800 p-6 sm:p-8 rounded-3xl border-2 border-red-100 dark:border-red-900/30 hover:border-red-500 dark:hover:border-red-500 shadow-lg hover:shadow-xl transition-all duration-300 text-left flex flex-col h-52 sm:h-64 justify-between cursor-pointer"
		>
			<div
				class="absolute top-0 right-0 w-32 h-32 bg-red-50 dark:bg-red-900/10 rounded-bl-full -mr-10 -mt-10 transition-transform group-hover:scale-110"
			></div>
			<div
				class="p-3 sm:p-4 bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400 rounded-2xl w-fit z-10"
			>
				<ScanLine class="w-6 h-6 sm:w-8 sm:h-8" />
			</div>
			<div class="z-10">
				<h3
					class="text-xl sm:text-2xl font-bold text-gray-800 dark:text-gray-100 mb-1 group-hover:text-red-600 dark:group-hover:text-red-400 transition-colors"
				>
					{t('upload.scanTicket')}
				</h3>
				<p
					class="text-[12px] sm:text-sm font-medium text-gray-600 dark:text-gray-400 leading-relaxed"
				>
					{t('upload.scanDescription')}
				</p>
			</div>
		</button>
		<button
			onclick={onManualClick}
			class="group relative overflow-hidden bg-white dark:bg-zinc-800 p-6 sm:p-8 rounded-3xl border-2 border-gray-100 dark:border-zinc-700 hover:border-gray-400 dark:hover:border-zinc-500 shadow-lg hover:shadow-xl transition-all duration-300 text-left flex flex-col h-52 sm:h-64 justify-between cursor-pointer"
		>
			<div
				class="absolute top-0 right-0 w-32 h-32 bg-gray-50 dark:bg-zinc-700/50 rounded-bl-full -mr-10 -mt-10 transition-transform group-hover:scale-110"
			></div>
			<div
				class="p-3 sm:p-4 bg-gray-100 dark:bg-zinc-700 text-gray-600 dark:text-gray-300 rounded-2xl w-fit z-10"
			>
				<Keyboard class="w-6 h-6 sm:w-8 sm:h-8" />
			</div>
			<div class="z-10">
				<h3
					class="text-xl sm:text-2xl font-bold text-gray-800 dark:text-gray-100 mb-1 group-hover:text-gray-600 dark:group-hover:text-gray-300 transition-colors"
				>
					{t('upload.manualEntry')}
				</h3>
				<p class="text-[12px] sm:text-sm font-medium text-gray-600 dark:text-gray-400">
					{t('upload.manualDescription')}
				</p>
			</div>
		</button>
	</div>

	<!-- Two direct example buttons outside: Multi-Ticket first, 1 Ticket second -->
	<div class="mt-8 flex flex-wrap items-center justify-center gap-3">
		<button
			type="button"
			onclick={() => openExample('multi')}
			class="inline-flex items-center gap-2 px-5 py-2.5 text-xs sm:text-sm font-semibold text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-950/20 rounded-full border border-red-200 dark:border-red-900/40 hover:bg-red-100 dark:hover:bg-red-900/40 transition-all duration-300 cursor-pointer shadow-sm hover:shadow active:scale-95"
		>
			<Layers class="w-4 h-4" />
			{t('upload.viewMultiExample')}
		</button>
		<button
			type="button"
			onclick={() => openExample('single')}
			class="inline-flex items-center gap-2 px-5 py-2.5 text-xs sm:text-sm font-semibold text-gray-600 dark:text-gray-300 bg-white dark:bg-zinc-800 rounded-full border border-gray-200 dark:border-zinc-700 hover:border-red-200 dark:hover:border-red-900/40 hover:text-red-600 dark:hover:text-red-400 transition-all duration-300 cursor-pointer shadow-sm hover:shadow active:scale-95"
		>
			<Image class="w-4 h-4" />
			{t('upload.viewSingleExample')}
		</button>
	</div>

	<button
		onclick={onCancel}
		class="mt-10 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 font-medium text-sm flex items-center gap-2 px-4 py-2 rounded-full hover:bg-gray-100 dark:hover:bg-zinc-800 transition-colors cursor-pointer"
	>
		<X class="w-4 h-4" />
		{t('common.cancel')}
	</button>
</div>

{#if showExample}
	<div
		class="fixed inset-0 z-[100] flex flex-col items-center justify-center p-3 sm:p-4 gap-4 sm:gap-5"
		role="presentation"
	>
		<button
			class="absolute inset-0 w-full h-full bg-black/75 backdrop-blur-md border-none cursor-default transition-opacity duration-300"
			onclick={() => (showExample = false)}
			aria-label="Close modal"
		></button>

		<div
			class="relative bg-white dark:bg-zinc-900 rounded-3xl max-w-2xl w-full max-h-[82vh] overflow-hidden shadow-2xl border border-gray-100 dark:border-zinc-800 flex flex-col transition-transform duration-300 scale-100"
			onclick={(e) => e.stopPropagation()}
			role="presentation"
		>
			<!-- Header row -->
			<div
				class="flex flex-col sm:flex-row sm:items-start sm:justify-between w-full gap-3 sm:gap-4 p-4 sm:p-6 pb-3.5 border-b border-gray-100 dark:border-zinc-800 shrink-0"
			>
				<div class="flex flex-col text-left min-w-0">
					<h3
						class="text-base sm:text-lg font-black text-gray-800 dark:text-gray-100 flex items-center gap-2 leading-snug"
					>
						<ScanLine class="w-5 h-5 text-red-500 shrink-0" />
						<span>{t('upload.exampleTitle')}</span>
					</h3>
					<p
						class="text-[11px] sm:text-xs text-gray-500 dark:text-gray-400 mt-1 font-medium leading-relaxed"
					>
						{t('upload.exampleSubtitle')}
					</p>
				</div>

				<!-- Multi / Single Mode Switcher (Multi-Ticket prioritized first) -->
				<div
					class="grid grid-cols-2 sm:inline-flex items-center p-1 rounded-full bg-gray-100 dark:bg-zinc-800 border border-gray-200/80 dark:border-zinc-700 w-full sm:w-auto shrink-0"
				>
					<button
						type="button"
						onclick={() => (exampleTab = 'multi')}
						class="px-3 py-1.5 sm:py-1 rounded-full text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-1.5 whitespace-nowrap {exampleTab ===
						'multi'
							? 'bg-white dark:bg-zinc-700 text-red-600 dark:text-red-400 shadow-sm'
							: 'text-gray-500 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200'}"
					>
						<Layers class="w-3.5 h-3.5 shrink-0" />
						{t('upload.exampleTabMulti')}
					</button>
					<button
						type="button"
						onclick={() => (exampleTab = 'single')}
						class="px-3 py-1.5 sm:py-1 rounded-full text-xs font-bold transition-all cursor-pointer flex items-center justify-center gap-1.5 whitespace-nowrap {exampleTab ===
						'single'
							? 'bg-white dark:bg-zinc-700 text-red-600 dark:text-red-400 shadow-sm'
							: 'text-gray-500 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200'}"
					>
						<ScanLine class="w-3.5 h-3.5 shrink-0" />
						{t('upload.exampleTabSingle')}
					</button>
				</div>
			</div>

			<!-- Scrollable Content -->
			<div class="p-5 sm:p-6 pt-4 overflow-y-auto custom-scrollbar space-y-4">
				{#if exampleTab === 'multi'}
					<!-- Multi-Ticket Visual Guide (Reusing TICKET_EXAMPLE_BASE64 with seats A-1..A-6) -->
					<div
						class="bg-red-50/60 dark:bg-red-950/15 border border-red-100 dark:border-red-900/30 rounded-2xl p-3.5 text-left flex items-start gap-2.5"
					>
						<Layers class="w-4 h-4 text-red-500 shrink-0 mt-0.5" />
						<p class="text-xs text-gray-700 dark:text-gray-200 leading-relaxed font-medium">
							{t('upload.exampleMultiIntro')}
						</p>
					</div>

					<!-- Visual Comparison: Good vs Bad Layout -->
					<div class="grid sm:grid-cols-2 gap-3">
						<!-- GOOD Example: Neatly Spaced Grid (A-1 to A-6) -->
						<div
							class="rounded-2xl border-2 border-emerald-200 dark:border-emerald-800/70 bg-emerald-50/40 dark:bg-emerald-950/15 p-3 flex flex-col gap-2.5"
						>
							<div class="flex items-center gap-1.5 text-emerald-700 dark:text-emerald-400">
								<CircleCheck class="w-4 h-4 shrink-0" />
								<span class="text-xs font-extrabold uppercase tracking-wide">
									{t('upload.exampleGoodLabel')}
								</span>
							</div>
							<div
								class="rounded-xl bg-zinc-200/70 dark:bg-zinc-950 p-2.5 grid grid-cols-3 gap-1.5 border border-emerald-200/60 dark:border-emerald-900/40"
							>
								{#each multiGoodSeats as seat, i}
									<div
										class="relative rounded-md overflow-hidden shadow-sm ring-1 ring-black/10 bg-white"
									>
										<img
											src={TICKET_EXAMPLE_BASE64}
											alt={`Multi ticket good example ${seat}`}
											class="w-full h-auto block object-cover"
										/>
										<svg
											viewBox="0 0 1024 724"
											class="absolute inset-0 w-full h-full pointer-events-none"
											aria-hidden="true"
										>
											<rect x="782" y="598" width="175" height="96" rx="10" fill="#43a356" />
											<text
												x="870"
												y="670"
												text-anchor="middle"
												fill="#172c1d"
												font-family="Georgia, 'Times New Roman', serif"
												font-size="78"
												font-weight="600"
												font-style="italic">{seat}</text
											>
										</svg>
										<span
											class="absolute top-0.5 left-0.5 px-1 py-0.2 rounded bg-emerald-600/90 text-white text-[8px] font-black leading-tight"
										>
											#{i + 1}
										</span>
									</div>
								{/each}
							</div>
							<p
								class="text-[11px] text-emerald-800 dark:text-emerald-300 font-medium leading-snug"
							>
								{t('upload.exampleGoodCaption')}
							</p>
						</div>

						<!-- BAD Example: Stacked / Overlapping / Tilted -->
						<div
							class="rounded-2xl border-2 border-red-200 dark:border-red-900/70 bg-red-50/40 dark:bg-red-950/15 p-3 flex flex-col gap-2.5"
						>
							<div class="flex items-center gap-1.5 text-red-700 dark:text-red-400">
								<CircleX class="w-4 h-4 shrink-0" />
								<span class="text-xs font-extrabold uppercase tracking-wide">
									{t('upload.exampleBadLabel')}
								</span>
							</div>
							<div
								class="relative rounded-xl bg-zinc-200/70 dark:bg-zinc-950 p-2.5 min-h-[124px] flex items-center justify-center overflow-hidden border border-red-200/60 dark:border-red-900/40"
							>
								<div
									class="relative w-28 sm:w-32 shrink-0 rounded-md overflow-hidden shadow-md -rotate-12 -translate-x-7 -translate-y-2 opacity-80 blur-[0.8px]"
								>
									<img
										src={TICKET_EXAMPLE_BASE64}
										alt="Overlapping ticket bad example A-1"
										class="w-full h-auto block"
									/>
									<svg
										viewBox="0 0 1024 724"
										class="absolute inset-0 w-full h-full pointer-events-none"
										aria-hidden="true"
									>
										<rect x="782" y="598" width="175" height="96" rx="10" fill="#43a356" />
										<text
											x="870"
											y="670"
											text-anchor="middle"
											fill="#172c1d"
											font-family="Georgia, 'Times New Roman', serif"
											font-size="78"
											font-weight="600"
											font-style="italic">A-1</text
										>
									</svg>
								</div>
								<div
									class="relative w-28 sm:w-32 shrink-0 rounded-md overflow-hidden shadow-md rotate-6 translate-x-2 -ml-20 translate-y-2 opacity-90"
								>
									<img
										src={TICKET_EXAMPLE_BASE64}
										alt="Overlapping ticket bad example A-2"
										class="w-full h-auto block"
									/>
									<svg
										viewBox="0 0 1024 724"
										class="absolute inset-0 w-full h-full pointer-events-none"
										aria-hidden="true"
									>
										<rect x="782" y="598" width="175" height="96" rx="10" fill="#43a356" />
										<text
											x="870"
											y="670"
											text-anchor="middle"
											fill="#172c1d"
											font-family="Georgia, 'Times New Roman', serif"
											font-size="78"
											font-weight="600"
											font-style="italic">A-2</text
										>
									</svg>
								</div>
								<div
									class="relative w-28 sm:w-32 shrink-0 rounded-md overflow-hidden shadow-md -rotate-6 -ml-16 translate-y-4 brightness-75"
								>
									<img
										src={TICKET_EXAMPLE_BASE64}
										alt="Overlapping ticket bad example A-3"
										class="w-full h-auto block"
									/>
									<svg
										viewBox="0 0 1024 724"
										class="absolute inset-0 w-full h-full pointer-events-none"
										aria-hidden="true"
									>
										<rect x="782" y="598" width="175" height="96" rx="10" fill="#43a356" />
										<text
											x="870"
											y="670"
											text-anchor="middle"
											fill="#172c1d"
											font-family="Georgia, 'Times New Roman', serif"
											font-size="78"
											font-weight="600"
											font-style="italic">A-3</text
										>
									</svg>
								</div>
							</div>
							<p class="text-[11px] text-red-800 dark:text-red-300 font-medium leading-snug">
								{t('upload.exampleBadCaption')}
							</p>
						</div>
					</div>

					<!-- Tips & Don'ts Cards -->
					<div class="grid sm:grid-cols-2 gap-3 text-left">
						<!-- Tips (Do's) -->
						<div
							class="rounded-2xl bg-emerald-50/50 dark:bg-emerald-950/10 border border-emerald-200/70 dark:border-emerald-900/40 p-3.5 space-y-2"
						>
							<h4
								class="text-xs font-black text-emerald-700 dark:text-emerald-400 uppercase tracking-wider flex items-center gap-1.5"
							>
								<Lightbulb class="w-4 h-4 shrink-0" />
								{t('upload.exampleTipsTitle')}
							</h4>
							<ul class="space-y-1.5 text-[11px] sm:text-xs text-gray-700 dark:text-gray-300">
								<li class="flex items-start gap-1.5">
									<CircleCheck class="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
									<span>{t('upload.exampleTip1')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleCheck class="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
									<span>{t('upload.exampleTip2')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleCheck class="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
									<span>{t('upload.exampleTip3')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleCheck class="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
									<span>{t('upload.exampleTip4')}</span>
								</li>
							</ul>
						</div>

						<!-- Pantangan (Don'ts) -->
						<div
							class="rounded-2xl bg-red-50/50 dark:bg-red-950/10 border border-red-200/70 dark:border-red-900/40 p-3.5 space-y-2"
						>
							<h4
								class="text-xs font-black text-red-700 dark:text-red-400 uppercase tracking-wider flex items-center gap-1.5"
							>
								<CircleX class="w-4 h-4 shrink-0" />
								{t('upload.exampleDontsTitle')}
							</h4>
							<ul class="space-y-1.5 text-[11px] sm:text-xs text-gray-700 dark:text-gray-300">
								<li class="flex items-start gap-1.5">
									<CircleX class="w-3.5 h-3.5 text-red-500 shrink-0 mt-0.5" />
									<span>{t('upload.exampleDont1')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleX class="w-3.5 h-3.5 text-red-500 shrink-0 mt-0.5" />
									<span>{t('upload.exampleDont2')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleX class="w-3.5 h-3.5 text-red-500 shrink-0 mt-0.5" />
									<span>{t('upload.exampleDont3')}</span>
								</li>
								<li class="flex items-start gap-1.5">
									<CircleX class="w-3.5 h-3.5 text-red-500 shrink-0 mt-0.5" />
									<span>{t('upload.exampleDont4')}</span>
								</li>
							</ul>
						</div>
					</div>

					<!-- Practical Accuracy Note -->
					<div
						class="rounded-2xl bg-amber-50/70 dark:bg-amber-950/15 border border-amber-200/80 dark:border-amber-800/50 p-3.5 text-left flex items-start gap-2.5"
					>
						<Info class="w-4 h-4 text-amber-600 dark:text-amber-400 shrink-0 mt-0.5" />
						<div class="space-y-0.5">
							<p
								class="text-[11px] sm:text-xs font-extrabold text-amber-800 dark:text-amber-300 uppercase tracking-wide"
							>
								{t('upload.exampleAccuracyNoteTitle')}
							</p>
							<p
								class="text-[11px] sm:text-xs text-amber-900/90 dark:text-amber-200/90 leading-relaxed font-medium"
							>
								{t('upload.exampleAccuracyNote')}
							</p>
						</div>
					</div>
				{:else}
					<!-- Single Ticket Preview (Seat A-1) -->
					<div
						class="relative w-full rounded-2xl overflow-hidden shadow-lg border border-gray-100 dark:border-zinc-800/80 bg-zinc-50 dark:bg-zinc-950 flex justify-center items-center p-2 group"
					>
						<div
							class="relative inline-block max-w-full rounded-xl overflow-hidden transition-transform duration-500 group-hover:scale-[1.02]"
						>
							<img
								src={TICKET_EXAMPLE_BASE64}
								alt="JKT48 Theater Ticket Example A-1"
								class="w-auto max-w-full h-auto max-h-[300px] block object-contain"
							/>
							<svg
								viewBox="0 0 1024 724"
								class="absolute inset-0 w-full h-full pointer-events-none"
								aria-hidden="true"
							>
								<rect x="782" y="598" width="175" height="96" rx="10" fill="#43a356" />
								<text
									x="870"
									y="670"
									text-anchor="middle"
									fill="#172c1d"
									font-family="Georgia, 'Times New Roman', serif"
									font-size="78"
									font-weight="600"
									font-style="italic">A-1</text
								>
							</svg>
						</div>
					</div>

					<div
						class="bg-red-50/50 dark:bg-red-950/10 border border-red-100/80 dark:border-red-900/30 rounded-2xl p-4 text-left w-full"
					>
						<div class="flex items-start gap-2.5">
							<Lightbulb class="w-4 h-4 text-red-500 shrink-0 mt-0.5" />
							<p class="text-xs text-gray-600 dark:text-gray-300 leading-relaxed font-medium">
								{t('upload.exampleDescription')}
							</p>
						</div>
					</div>
				{/if}
			</div>
		</div>

		<!-- Close Button Below Card -->
		<button
			onclick={(e) => {
				e.stopPropagation();
				showExample = false;
			}}
			class="relative p-3.5 sm:p-4 bg-white/10 hover:bg-white/20 backdrop-blur-md rounded-full transition-all cursor-pointer text-white shadow-xl hover:scale-110 active:scale-95 shrink-0"
			aria-label="Close"
		>
			<X class="w-6 h-6" />
		</button>
	</div>
{/if}
