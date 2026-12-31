<script lang="ts">
	import { onMount } from 'svelte';
	import { fade } from 'svelte/transition';
	import { AlertTriangle, PenLine, PanelLeft, BookOpen } from 'lucide-svelte';
	import SEO from '$lib/components/SEO.svelte';
	import { ticketsStore, showToast, isTicketsLoading, pageHeaderStore } from '$lib/stores';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import JournalSidebar from '$lib/components/journal/JournalSidebar.svelte';
	import JournalEditor from '$lib/components/journal/JournalEditor.svelte';
	import { JournalDetailSkeleton } from '$lib/components/skeletons';
	import { isCacheExpired } from '$lib/utils/cache';
	import { CalendarDays } from 'lucide-svelte';
	import { PageHeader } from '$lib/components';

	const { t } = useTranslation();

	let innerWidth = $state(0);
	let isSidebarVisible = $state(true);

	// Store data via reactive properties
	let tickets = $derived(ticketsStore.list);
	let filters = $derived(ticketsStore.filters);
	let error = $derived(ticketsStore.error);
	let loading = $derived(isTicketsLoading.value);

	let selectedTicketId: string | null = $state(null);
	let selectedTicket = $derived(tickets.find((t_item) => t_item._id === selectedTicketId) || null);

	let hasMore = $derived(
		ticketsStore.pagination
			? ticketsStore.pagination.current_page < ticketsStore.pagination.last_page
			: false
	);
	let totalData = $derived(ticketsStore.pagination?.total_data || tickets.length);

	$effect(() => {
		pageHeaderStore.set({
			title: t('journal.title'),
			icon: BookOpen,
			theme: 'green',
			badge: `${totalData || tickets.length} ${t('shows.unit')}`,
			loading: loading
		});
		return () => pageHeaderStore.reset();
	});

	onMount(() => {
		if (tickets.length === 0 || isCacheExpired(ticketsStore.lastUpdated)) {
			ticketsStore.load(1);
		}
	});

	function handleSelect(id: string) {
		selectedTicketId = id;
		if (innerWidth < 768) {
			isSidebarVisible = false; // collapse sidebar on mobile when selected
		}
	}

	function handleToggleSidebar() {
		isSidebarVisible = !isSidebarVisible;
	}

	async function handleSaveNote(ticketId: string, note: string) {
		try {
			await ticketsStore.updateNote(ticketId, note);
			showToast(t('journal.saved'), 'success');
		} catch {
			showToast(t('common.error'), 'error');
		}
	}

	function handleLoadMore() {
		if (hasMore && !loading && ticketsStore.pagination) {
			ticketsStore.load(ticketsStore.pagination.current_page + 1, filters);
		}
	}

	function handleFilterChange(newFilters: import('$lib/types').TicketFilters) {
		ticketsStore.load(1, newFilters);
	}

	async function handleToggleFavorite(ticketId: string) {
		try {
			await ticketsStore.toggleFavorite(ticketId);
		} catch {
			showToast(t('common.error'), 'error');
		}
	}
</script>

<svelte:window bind:innerWidth />

<SEO title={t('nav.journal')} description={t('seo.journal')} />

<div
	class="-mt-[calc(4.25rem+env(safe-area-inset-top))] pt-[calc(4.25rem+env(safe-area-inset-top))] md:mt-0 md:pt-0 h-[100dvh] md:h-[calc(100dvh-7.25rem)] flex flex-col bg-white dark:bg-zinc-950 md:border-t md:border-black/[0.05] md:dark:border-white/[0.06] overflow-hidden relative overscroll-none"
>
	{#if loading && tickets.length === 0}
		<JournalDetailSkeleton />
	{:else if error && tickets.length === 0}
		<div
			class="flex-1 flex flex-col items-center justify-center p-6 text-center space-y-6 pb-32"
			in:fade
		>
			<div
				class="w-20 h-20 rounded-full bg-red-100 dark:bg-red-900/20 flex items-center justify-center"
			>
				<AlertTriangle class="w-10 h-10 text-red-600" />
			</div>
			<div class="max-w-md">
				<h2 class="text-2xl font-black text-gray-900 dark:text-white mb-2">{t('common.error')}</h2>
				<p class="text-sm text-gray-500 dark:text-gray-400 mb-6">{error}</p>
				<button
					onclick={() => window.location.reload()}
					class="px-6 py-3 ios-liquid-btn-accent text-white rounded-full font-bold hover:brightness-105 active:scale-95 transition-all"
				>
					{t('errors.tryAgain')}
				</button>
			</div>
		</div>
	{:else}
		<!-- Page Header (Hidden visually but kept for MobileHeader store sync) -->
		<div class="hidden max-w-7xl mx-auto w-full px-4 sm:px-6 pt-4 sm:pt-6 mb-0 sm:mb-8">
			<PageHeader
				title={t('journal.title')}
				subtitle={t('journal.subtitle')}
				badge={`${totalData || tickets.length} ${t('shows.unit')}`}
				{loading}
				icon={CalendarDays}
				theme="red"
			/>
		</div>
		<div class="flex-1 flex flex-col md:flex-row overflow-hidden relative" in:fade>
			<!-- Desktop Content Spacer -->
			{#if innerWidth >= 768}
				<div
					class="hidden md:block transition-all duration-300 ease-in-out shrink-0 overflow-hidden"
					style="width: {isSidebarVisible ? '320px' : '0px'}; opacity: {isSidebarVisible
						? '1'
						: '0'};"
				></div>
			{/if}

			<!-- Sidebar Drawer -->
			<div
				class="h-full overflow-hidden border-r border-gray-100 dark:border-white/5 shrink-0
					   absolute inset-y-0 left-0 z-30 md:z-[40] bg-white dark:bg-zinc-900/60 backdrop-blur-md
					   transition-transform duration-300 ease-in-out w-full md:w-[320px] md:shadow-none
					   {isSidebarVisible ? 'translate-x-0' : '-translate-x-full'}"
			>
				<div class="w-full h-full">
					<JournalSidebar
						{tickets}
						{loading}
						{hasMore}
						{totalData}
						{filters}
						selectedId={selectedTicketId}
						onselect={handleSelect}
						onloadMore={handleLoadMore}
						onfilterChange={handleFilterChange}
						ontoggleSidebar={handleToggleSidebar}
						onfavoriteToggle={handleToggleFavorite}
					/>
				</div>
			</div>

			<!-- Main Content Area -->
			<div class="flex-1 flex flex-col md:flex-row overflow-hidden relative">
				<!-- Floating Toggle Button (Sleek Edge Tab) -->
				{#if !isSidebarVisible}
					<div
						class="absolute top-4 left-0 z-[50] transition-all duration-300"
						transition:fade={{ duration: 200 }}
					>
						<button
							onclick={handleToggleSidebar}
							class="flex items-center justify-center w-8 h-10 bg-white dark:bg-zinc-900 border-y border-r border-gray-200 dark:border-white/10 rounded-r-xl shadow-lg text-gray-400 hover:text-red-500 transition-all hover:w-10 active:scale-95 cursor-pointer"
							title={t('journal.showSidebar')}
						>
							<PanelLeft class="w-4 h-4 ml-1" />
						</button>
					</div>
				{/if}

				<div class="flex-1 min-h-0 min-w-0 overflow-hidden flex relative">
					{#if !selectedTicket}
						<div
							class="flex-1 flex flex-col items-center justify-center p-12 text-center relative pb-32"
						>
							<div
								class="w-24 h-24 bg-gray-50 dark:bg-zinc-900/50 rounded-full flex items-center justify-center mb-6"
							>
								<PenLine class="w-10 h-10 text-gray-300 dark:text-gray-700" />
							</div>
							<h2 class="text-2xl font-black text-gray-900 dark:text-gray-100 mb-2">
								{t('journal.emptyTitle')}
							</h2>
							<p class="text-gray-500 dark:text-gray-400 max-w-sm mx-auto leading-relaxed">
								{t('journal.emptyState')}
							</p>
						</div>
					{:else}
						<JournalEditor
							ticket={selectedTicket}
							onsave={handleSaveNote}
							ontoggleSidebar={handleToggleSidebar}
							onfavoriteToggle={handleToggleFavorite}
						/>
					{/if}
				</div>
			</div>
		</div>
	{/if}
</div>
