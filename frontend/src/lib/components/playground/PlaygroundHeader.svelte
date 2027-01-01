<script lang="ts">
	import { Home, User } from 'lucide-svelte';
	import { userProfile, isAuthenticated, isInitialDataLoaded } from '$lib/stores';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { onMount } from 'svelte';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import { OptimizedImage } from '$lib/components/common';
	import NavLogo from '$lib/components/navigation/NavLogo.svelte';

	const { t } = useTranslation();

	/* Loading State */
	let mounted = $state(false);

	onMount(() => {
		mounted = true;
	});

	let isLoading = $derived(!mounted || (isAuthenticated.value && !isInitialDataLoaded.value));
</script>

<header
	class="sticky top-0 z-50 pt-3 px-4 sm:px-6 pb-3 bg-white/85 dark:bg-zinc-900/85 backdrop-blur-xl pointer-events-none"
>
	<div class="max-w-full mx-auto flex items-center justify-between gap-3">
		<!-- Left Floating Glass Island: Logo + Version -->
		<div
			class="ios-liquid-glass pointer-events-auto h-12 pl-1.5 pr-4 rounded-full flex items-center gap-4"
		>
			<a href="/" class="flex items-center gap-2.5 cursor-pointer group">
				<NavLogo tagline={t('playground.tagline')} />
			</a>

			<div
				class="hidden md:flex items-center gap-2 px-3 py-1 bg-black/[0.04] dark:bg-white/[0.07] rounded-full border border-black/[0.06] dark:border-white/[0.08]"
			>
				<span class="text-[10px] font-black uppercase tracking-widest text-red-500">v1.0</span>
				<div class="w-1 h-1 rounded-full bg-emerald-500 animate-pulse"></div>
				<span
					class="text-[10px] font-bold text-gray-500 dark:text-zinc-400 uppercase tracking-widest"
					>Stable</span
				>
			</div>
		</div>

		<!-- Right Floating Glass Island: Actions & Profile -->
		<div
			class="ios-liquid-glass pointer-events-auto h-12 p-1 rounded-full flex items-center gap-1.5"
		>
			<!-- Back to Dashboard -->
			<a
				href="/"
				class="flex items-center gap-2 h-10 px-4 rounded-full text-xs font-bold text-gray-700 dark:text-zinc-200 hover:text-red-600 dark:hover:text-red-400 hover:bg-black/[0.05] dark:hover:bg-white/[0.08] transition-all group"
			>
				<Home class="w-3.5 h-3.5 group-hover:-translate-y-0.5 transition-transform" />
				<span class="hidden sm:inline">{t('playground.backToDashboard')}</span>
			</a>

			<!-- Profile Icon Button -->
			<a
				href="/profile"
				class={`w-10 h-10 rounded-full flex items-center justify-center transition-all duration-300 relative overflow-hidden group ring-1 ring-black/10 dark:ring-white/15 hover:ring-red-400`}
			>
				{#if isLoading}
					<div class="w-full h-full bg-gray-200 dark:bg-zinc-700 animate-pulse"></div>
				{:else if userProfile.data?.oshis?.[0]?.profilePicture || userProfile.data?.profilePicture}
					<OptimizedImage
						src={userProfile.data?.oshis?.[0]?.profilePicture
							? getExternalMediaUrl(userProfile.data.oshis[0].profilePicture)
							: userProfile.data?.profilePicture || ''}
						alt="Profile"
						class="w-full h-full object-cover"
					/>
				{:else}
					<div
						class="w-full h-full bg-black/[0.04] dark:bg-white/[0.08] flex items-center justify-center"
					>
						<User class="w-5 h-5 text-gray-500 dark:text-gray-300" />
					</div>
				{/if}
				<div
					class="absolute inset-0 bg-red-500/10 transition-opacity opacity-0 group-hover:opacity-100"
				></div>
			</a>
		</div>
	</div>
</header>
