<script lang="ts">
	import { ArrowUpDown } from 'lucide-svelte';
</script>

<div
	data-screenshot-footer="true"
	class="pt-4 flex items-center justify-center opacity-70 hover:opacity-100 transition-opacity"
>
	<div
		class="inline-flex items-center gap-2.5 px-4 py-2 rounded-full bg-white/80 dark:bg-zinc-900/80 border border-zinc-200/70 dark:border-zinc-800 shadow-sm"
	>
		<div
			class="w-6 h-6 rounded-full idol-gradient flex items-center justify-center text-white shadow-sm shrink-0"
		>
			<ArrowUpDown class="w-3 h-3" />
		</div>
		<div class="flex items-center gap-1.5 leading-none">
			<span class="text-[11px] font-black tracking-tight text-slate-900 dark:text-white">
				Oshi <span class="text-red-600 italic">Sorter</span>
			</span>
			<span class="text-[10px] text-zinc-300 dark:text-zinc-700">&bull;</span>
			<span class="text-[11px] font-extrabold tracking-tight text-slate-600 dark:text-zinc-300">
				MyPage<span class="text-red-600">48</span>
			</span>
		</div>
	</div>
</div>
