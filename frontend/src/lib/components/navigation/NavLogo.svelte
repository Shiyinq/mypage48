<script lang="ts">
	import { Ticket } from 'lucide-svelte';
	interface Props {
		mouse?: { x: number; y: number };
		tagline?: string;
	}

	let { mouse = { x: 0, y: 0 }, tagline = '' }: Props = $props();
</script>

<div class="flex items-center gap-2.5 group">
	<div
		class="w-9 h-9 rounded-full idol-gradient flex items-center justify-center text-white shadow-md shadow-red-500/25 ring-1 ring-white/40 dark:ring-white/20 transition-transform group-hover:scale-105 duration-300 shrink-0"
	>
		<Ticket class="w-[18px] h-[18px] transition-transform group-hover:rotate-12" />
	</div>
	<div class="flex flex-col relative">
		<div
			class="absolute inset-0"
			style="transform: translate({mouse.x * 10}px, {mouse.y * 10}px)"
		></div>
		<h1
			class="text-xl font-black tracking-tighter text-slate-900 dark:text-white leading-none relative z-10"
			style="transform: translate({mouse.x * 5}px, {mouse.y * 5}px)"
		>
			MyPage<span class="text-red-600">48</span>
		</h1>
		{#if tagline}
			<span
				class="text-[8px] sm:text-[9px] font-bold text-slate-400 dark:text-zinc-500 tracking-[0.2em] uppercase mt-0.5 hidden sm:block relative z-10"
				style="transform: translate({mouse.x * 8}px, {mouse.y * 8}px)"
			>
				{tagline}
			</span>
		{/if}
	</div>
</div>
