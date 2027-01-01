<script lang="ts">
	import {
		Calendar,
		Clock,
		Heart,
		MapPin,
		NotebookPen,
		Pencil,
		Save,
		Trash2,
		X,
		Ticket as TicketIcon,
		Images
	} from 'lucide-svelte';
	import type { Ticket } from '../../types/ticket';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import { formatDate } from '$lib/i18n';
	import { cleanseMarkdown } from '$lib/utils/markdown';
	import { OptimizedImage } from '$lib/components/common';
	import { onMount } from 'svelte';
	import { setlistsStore, getTicketSlideIndex } from '$lib/stores/theater.svelte';
	interface Props {
		ticket: Ticket;
		onfavoriteToggle?: (ticketId: string) => void;
		onupdateNote?: (ticketId: string, note: string) => void;
		oneditTicket?: (ticket: Ticket) => void;
		ondeleteTicket?: (ticketId: string) => void;
	}

	let { ticket, onfavoriteToggle, onupdateNote, oneditTicket, ondeleteTicket }: Props = $props();

	const { t } = useTranslation();

	let isEditingNote = $state(false);
	let noteText = $state('');

	function startEditingNote() {
		isEditingNote = true;
		noteText = cleanseMarkdown(ticket.notes || '');
	}

	function cancelEditingNote() {
		isEditingNote = false;
		noteText = '';
	}

	function saveNote() {
		if (ticket.notes !== noteText) {
			onupdateNote?.(ticket._id, noteText);
		}
		isEditingNote = false;
	}

	function handleKeydown(e: KeyboardEvent) {
		if (e.key === 'Enter' && !e.shiftKey) {
			e.preventDefault();
			saveNote();
		}
	}

	onMount(() => {
		setlistsStore.loadOptions();
	});

	let posterImage = $derived.by(() => {
		if (setlistsStore.options && ticket.event?.title) {
			const titleLower = ticket.event.title.toLowerCase();
			const matched = setlistsStore.options.find((opt) => opt.title.toLowerCase() === titleLower);
			if (matched?.imageUrl) {
				return {
					src: matched.imageUrl,
					srcMedium: matched.imageUrl_medium,
					srcSmall: matched.imageUrl_small,
					blurHash: matched.blurHash
				};
			}
		}
		return null;
	});

	let userImage = $derived(
		ticket.imageUrl
			? {
					src: ticket.imageUrl,
					srcMedium: ticket.imageUrl_medium,
					srcSmall: ticket.imageUrl_small,
					blurHash: ticket.blurHash
				}
			: null
	);

	let overrideImageIndex = $state<number | null>(null);

	let activeImageIndex = $derived.by(() => {
		if (overrideImageIndex !== null) {
			return overrideImageIndex;
		}
		if (userImage && posterImage) {
			return getTicketSlideIndex();
		}
		return userImage ? 1 : 0;
	});
</script>

<div class="shadow-sm hover:shadow-xl transition-all duration-300 w-full group rounded-2xl">
	<div
		class="ticket-mask ios-liquid-glass-flat rounded-2xl overflow-hidden flex flex-row h-[210px] w-full"
	>
		<div class="w-[140px] sm:w-[180px] h-full relative bg-gray-50 overflow-hidden flex-shrink-0">
			{#if posterImage || userImage}
				<div class="w-full h-full relative">
					{#if posterImage}
						<div
							class="absolute inset-0 transition-opacity duration-1000 ease-in-out {userImage &&
							activeImageIndex === 1
								? 'opacity-0 pointer-events-none'
								: 'opacity-100'}"
						>
							<OptimizedImage
								src={posterImage?.src}
								srcMedium={posterImage?.srcMedium}
								srcSmall={posterImage?.srcSmall}
								blurHash={posterImage?.blurHash}
								alt={ticket.event.title}
								class="w-full h-full transition-transform duration-700 group-hover:scale-105"
								sizes="(max-width: 640px) 140px, 180px"
							/>
						</div>
					{/if}

					{#if userImage}
						<div
							class="absolute inset-0 transition-opacity duration-1000 ease-in-out {posterImage &&
							activeImageIndex === 0
								? 'opacity-0 pointer-events-none'
								: 'opacity-100'}"
						>
							<OptimizedImage
								src={userImage?.src}
								srcMedium={userImage?.srcMedium}
								srcSmall={userImage?.srcSmall}
								blurHash={userImage?.blurHash}
								alt={ticket.event.title}
								class="w-full h-full transition-transform duration-700 group-hover:scale-105"
								sizes="(max-width: 640px) 140px, 180px"
							/>
						</div>
					{/if}

					<div
						class="absolute inset-0 bg-gradient-to-r from-black/60 to-transparent opacity-60 pointer-events-none"
					></div>

					{#if posterImage && userImage}
						<button
							type="button"
							class="absolute bottom-2 right-2 flex items-center gap-1.5 px-2 py-1 bg-black/50 hover:bg-black/80 backdrop-blur-md rounded-full border border-white/20 z-10 text-white shadow-md transition-all cursor-pointer hover:scale-105 active:scale-95"
							onclick={(e) => {
								e.stopPropagation();
								overrideImageIndex = activeImageIndex === 0 ? 1 : 0;
							}}
							title="Klik untuk ganti gambar"
						>
							<Images class="w-3 h-3 text-white/90" />
							<div class="flex items-center gap-1">
								<span
									onclick={(e) => {
										e.stopPropagation();
										overrideImageIndex = 0;
									}}
									role="button"
									tabindex="0"
									onkeydown={(e) => e.key === 'Enter' && (overrideImageIndex = 0)}
									class="h-1.5 rounded-full transition-all duration-300 hover:bg-white {activeImageIndex ===
									0
										? 'bg-white w-2.5'
										: 'bg-white/40 w-1.5'}"
									title="Poster Pertunjukan"
								></span>
								<span
									onclick={(e) => {
										e.stopPropagation();
										overrideImageIndex = 1;
									}}
									role="button"
									tabindex="0"
									onkeydown={(e) => e.key === 'Enter' && (overrideImageIndex = 1)}
									class="h-1.5 rounded-full transition-all duration-300 hover:bg-white {activeImageIndex ===
									1
										? 'bg-white w-2.5'
										: 'bg-white/40 w-1.5'}"
									title="Foto Tiket User"
								></span>
							</div>
						</button>
					{/if}
				</div>
			{:else}
				<div
					class="w-full h-full idol-gradient flex items-center justify-center relative overflow-hidden bg-gray-800"
				>
					<div
						class="absolute inset-0 bg-[radial-gradient(circle_at_center,_rgba(255,255,255,0.2)_1px,_transparent_1px)] bg-[length:20px_20px] opacity-30"
					></div>
					<TicketIcon class="text-white opacity-20 w-16 h-16 transform -rotate-12" />
				</div>
			{/if}

			<div class="absolute top-2 left-2">
				<span
					class="inline-block px-2 py-0.5 bg-black/40 backdrop-blur-md text-white text-[10px] font-bold rounded-md uppercase tracking-wider border border-white/20 shadow-sm"
				>
					{ticket.event.day ? t('time.days.' + ticket.event.day.toLowerCase()) : t('history.show')}
				</span>
			</div>

			<button
				onclick={() => onfavoriteToggle?.(ticket._id)}
				class="absolute top-2 right-2 z-10 cursor-pointer transition-transform hover:scale-110"
				aria-label="Toggle favorite"
			>
				<Heart
					class={`w-5 h-5 drop-shadow-lg ${ticket.is_favorite ? 'text-red-500 fill-red-500' : 'text-white/60'}`}
				/>
			</button>
		</div>

		<!-- Dotted Divider Line -->
		<div
			class="w-0 border-l-[2px] border-dotted border-gray-300 dark:border-zinc-600 my-3 relative z-10"
		></div>

		<!-- Content Section (Right) -->
		<div class="flex-1 flex flex-col min-w-0">
			<!-- Header -->
			<div class="p-3 pb-0">
				<div class="flex justify-between items-start gap-2">
					<div class="flex-1 min-w-0">
						<div
							class="text-gray-400 dark:text-gray-500 font-mono text-[10px] mb-0.5 tracking-wide"
						>
							#{ticket.ticket_id}
						</div>
						<h3
							class="font-bold text-gray-900 dark:text-gray-100 leading-tight text-sm line-clamp-3 break-words"
						>
							{ticket.event.title}
						</h3>
					</div>
				</div>
			</div>

			<!-- Details Grid -->
			<div class="px-3 py-2 grid grid-cols-2 gap-x-2 gap-y-1 text-xs">
				<!-- Date & Time -->
				<div class="flex items-center text-gray-600 dark:text-gray-400">
					<div
						class="w-5 h-5 rounded-full bg-gradient-to-br from-red-400 to-red-600 border border-white/40 flex items-center justify-center mr-1.5 flex-shrink-0 text-white"
					>
						<Calendar class="w-2.5 h-2.5" />
					</div>
					<span class="truncate"
						>{formatDate(ticket.event.date, {
							day: 'numeric',
							month: 'short',
							year: '2-digit'
						})}</span
					>
				</div>

				<div class="flex items-center text-gray-600 dark:text-gray-400">
					<div
						class="w-5 h-5 rounded-full bg-gradient-to-br from-red-400 to-red-600 border border-white/40 flex items-center justify-center mr-1.5 flex-shrink-0 text-white"
					>
						<Clock class="w-2.5 h-2.5" />
					</div>
					<span>{ticket.event.time}</span>
				</div>
				<!-- Seat -->
				<div class="col-span-2 flex items-center mt-1">
					<div
						class="w-5 h-5 rounded-full bg-gradient-to-br from-red-400 to-red-600 border border-white/40 flex items-center justify-center mr-1.5 flex-shrink-0 text-white"
					>
						<MapPin class="w-2.5 h-2.5" />
					</div>
					<span class="font-bold text-gray-800 dark:text-gray-200">
						{ticket.seat.section} - {ticket.seat.number}
					</span>
				</div>
			</div>

			<!-- Notes Area (Compact) -->
			<div class="px-3 flex-1 min-h-0 flex flex-col">
				{#if isEditingNote}
					<div class="flex-1 relative pb-1">
						<textarea
							bind:value={noteText}
							onkeydown={handleKeydown}
							class="w-full h-full p-2 text-xs text-gray-900 border border-gray-200 rounded-lg focus:ring-1 focus:ring-red-500 focus:border-transparent outline-none bg-yellow-50/50 resize-none"
							placeholder="Add note..."
						></textarea>
						<div class="absolute bottom-2 right-2 flex gap-1">
							<button
								onclick={cancelEditingNote}
								class="p-1 text-gray-400 hover:text-gray-600 bg-white rounded shadow-sm border border-gray-100 cursor-pointer"
							>
								<X class="w-3 h-3" />
							</button>
							<button
								onclick={saveNote}
								class="p-1 text-red-600 hover:text-red-700 bg-white rounded shadow-sm border border-red-50 cursor-pointer"
							>
								<Save class="w-3 h-3" />
							</button>
						</div>
					</div>
				{:else}
					<div
						class="group/note relative flex-1 bg-white/60 dark:bg-white/5 rounded-lg px-2 py-1.5 border border-white/60 dark:border-white/10 hover:border-red-200 dark:hover:border-red-900/30 transition-colors cursor-pointer"
						onclick={startEditingNote}
						onkeydown={(e) => e.key === 'Enter' && startEditingNote()}
						role="button"
						tabindex="0"
					>
						{#if ticket.notes}
							<p class="text-xs text-gray-600 dark:text-gray-400 line-clamp-2 italic">
								"{cleanseMarkdown(ticket.notes)}"
							</p>
						{:else}
							<div
								class="h-full flex items-center text-gray-400 dark:text-gray-600 italic text-[10px]"
							>
								<NotebookPen class="w-3 h-3 mr-1 opacity-50" />
								{t('history.addNote')}
							</div>
						{/if}
						<div
							class="absolute top-1 right-1 opacity-0 group-hover/note:opacity-100 transition-opacity"
						>
							<Pencil class="w-3 h-3 text-gray-400" />
						</div>
					</div>
				{/if}
			</div>

			<!-- Footer Actions -->
			<div
				class="px-3 py-2 flex justify-between items-center border-t border-gray-50 dark:border-zinc-800 mt-1"
			>
				<button
					onclick={() => oneditTicket?.(ticket)}
					class="text-[10px] font-bold text-gray-500 hover:text-red-600 flex items-center gap-1 transition-colors cursor-pointer"
				>
					<Pencil class="w-3 h-3" />
					{t('history.editDetails')}
				</button>
				<button
					onclick={() => ondeleteTicket?.(ticket._id)}
					class="text-gray-400 hover:text-red-600 transition-colors cursor-pointer"
				>
					<Trash2 class="w-3.5 h-3.5" />
				</button>
			</div>
		</div>
	</div>
</div>

<style>
	.ticket-mask {
		--mask-pos: 140px;
		--cutout-size: 10px;
		-webkit-mask-image:
			radial-gradient(
				circle at var(--mask-pos) 0,
				transparent var(--cutout-size),
				black calc(var(--cutout-size) + 0.5px)
			),
			radial-gradient(
				circle at var(--mask-pos) 100%,
				transparent var(--cutout-size),
				black calc(var(--cutout-size) + 0.5px)
			);
		-webkit-mask-size:
			100% 51%,
			100% 51%;
		-webkit-mask-position: top, bottom;
		-webkit-mask-repeat: no-repeat;
		mask-image:
			radial-gradient(
				circle at var(--mask-pos) 0,
				transparent var(--cutout-size),
				black calc(var(--cutout-size) + 0.5px)
			),
			radial-gradient(
				circle at var(--mask-pos) 100%,
				transparent var(--cutout-size),
				black calc(var(--cutout-size) + 0.5px)
			);
		mask-size:
			100% 51%,
			100% 51%;
		mask-position: top, bottom;
		mask-repeat: no-repeat;
	}

	@media (min-width: 640px) {
		.ticket-mask {
			--mask-pos: 180px;
		}
	}
</style>
