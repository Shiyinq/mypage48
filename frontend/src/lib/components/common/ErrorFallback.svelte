<script lang="ts">
	import { RotateCcw, AlertTriangle } from 'lucide-svelte';

	interface Props {
		onRetry: () => void;
		error?: Error | null;
	}

	let { onRetry, error = null }: Props = $props();
</script>

<div class="fixed inset-0 z-[9999] flex items-center justify-center bg-gray-50 dark:bg-black p-4">
	<div class="text-center max-w-md w-full">
		<div
			class="w-20 h-20 bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)] rounded-3xl flex items-center justify-center mx-auto mb-6"
		>
			<AlertTriangle class="w-10 h-10 text-white" />
		</div>

		<h1 class="text-2xl font-bold text-gray-900 dark:text-white mb-2">Something went wrong</h1>

		<p class="text-gray-600 dark:text-gray-400 mb-8">
			We encountered an unexpected error. Please try reloading the page.
		</p>

		{#if error && import.meta.env.DEV}
			<div
				class="bg-white/60 dark:bg-white/5 p-4 rounded-xl text-left mb-8 overflow-auto max-h-40 text-xs font-mono border border-white/60 dark:border-white/10"
			>
				<p class="text-red-800 dark:text-red-200 font-bold mb-1">{error.name}: {error.message}</p>
			</div>
		{/if}

		<button
			onclick={onRetry}
			class="inline-flex items-center gap-2 px-6 py-3 bg-gray-900 dark:bg-white text-white dark:text-gray-900 rounded-xl font-bold hover:bg-black dark:hover:bg-gray-100 transition-colors cursor-pointer"
		>
			<RotateCcw class="w-4 h-4" />
			Reload Application
		</button>
	</div>
</div>
