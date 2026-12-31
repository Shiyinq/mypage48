<script lang="ts">
	import {
		User,
		Camera,
		Heart,
		LoaderCircle,
		Sparkles,
		BookOpen,
		PencilLine,
		Check,
		X,
		Quote
	} from 'lucide-svelte';
	import { useTranslation } from '$lib/i18n/useTranslation';
	import type { PublicProfileData, PublicProfileStyle } from '$lib/types';
	import { getExternalMediaUrl } from '$lib/utils/media';
	import { OptimizedImage, FlyingOshiIcons } from '$lib/components/common';
	import { userProfile, showToast } from '$lib/stores';
	import DiaryFastener from './DiaryFastener.svelte';

	interface Props {
		profile: PublicProfileData;
		style?: PublicProfileStyle;
		isCurrentUser?: boolean;
		isUploading?: boolean;
		ontriggerUpload?: () => void;
	}

	let {
		profile,
		style = 'default',
		isCurrentUser = false,
		isUploading = false,
		ontriggerUpload
	}: Props = $props();

	let isDiary = $derived(style === 'diary');
	let isMagazine = $derived(style === 'magazine');
	let isReceipt = $derived(style === 'receipt');
	let isIdol = $derived(style === 'idol');

	const { t } = useTranslation();

	const currentYear = new Date().getFullYear();
	const currentMonth = new Date().getMonth();

	let isWrappedSeason = $derived(
		!profile.publicYear || // All data
			profile.publicYear < currentYear || // Past year
			(profile.publicYear === currentYear && currentMonth >= 10) // Nov-Dec
	);

	let isEditingBio = $state(false);
	let isBioExpanded = $state(false);
	let bioValue = $state('');
	let isSavingBio = $state(false);

	$effect(() => {
		if (!isEditingBio) {
			bioValue = profile.bio || '';
		}
	});

	async function saveBio() {
		if (isSavingBio) return;
		isSavingBio = true;
		try {
			await userProfile.updateProfile({ bio: bioValue });
			profile.bio = bioValue;
			isEditingBio = false;
			showToast(t('settings.publicProfile.updateSuccess'), 'success');
		} catch (_e) {
			showToast(t('settings.publicProfile.updateError'), 'error');
		} finally {
			isSavingBio = false;
		}
	}

	function cancelEdit() {
		bioValue = profile.bio || '';
		isEditingBio = false;
	}

	// Flying hearts logic
	let isHoveringBadge = $state(false);
	let flyingIconsComponent = $state<ReturnType<typeof FlyingOshiIcons>>();
</script>

<div
	class={isDiary
		? 'diary-paper-card diary-paper-card-hero mb-6 sm:mb-8'
		: isMagazine
			? 'mag-card mag-card-accent mb-6 sm:mb-8'
			: isReceipt
				? 'rcpt-slip mb-6 sm:mb-8'
				: isIdol
					? 'idol-card mb-6 sm:mb-8 overflow-visible'
					: 'relative rounded-3xl sm:rounded-[2rem] bg-white/95 dark:bg-zinc-900/95 backdrop-blur-xl border border-white/70 dark:border-white/10 mb-6 sm:mb-8 shadow-2xl shadow-red-500/10 dark:shadow-red-950/40 transition-all duration-300 hover:shadow-red-500/15'}
	role="region"
>
	{#if isDiary}
		<!-- Decorative Vintage Corner Pins & Ribbon Bookmark -->
		<DiaryFastener variant="pin" tone="crimson" class="top-3 left-3.5 sm:top-3.5 sm:left-4" />
		<DiaryFastener variant="ribbon" class="-top-[3px] right-11 sm:right-14" />
		<DiaryFastener variant="pin" tone="brass" class="top-3 right-3.5 sm:top-3.5 sm:right-4" />
	{:else if isMagazine}
		<!-- Magazine Issue Metadata Bar -->
		<div
			class="relative z-10 px-6 sm:px-8 py-2 border-b border-[var(--mag-rule-soft)] flex items-center justify-between text-[9px] sm:text-[10px] font-bold uppercase tracking-[0.22em] text-[var(--mag-ink-muted)]"
		>
			<span class="whitespace-nowrap">
				VOL. {profile.publicYear || 'ALL'} • SPECIAL ISSUE
			</span>
			<span class="whitespace-nowrap text-[var(--mag-accent)]">MYPAGE48 ARCHIVE</span>
		</div>
	{:else if isIdol}
		<!-- Idol Tartan Top Band + School Idol Ribbon Bow -->
		<div class="rounded-t-[16px] overflow-hidden">
			<div class="idol-tartan-strip"></div>
		</div>
		<DiaryFastener
			variant="bow"
			class="absolute -top-3.5 left-1/2 -translate-x-1/2 drop-shadow-sm"
		/>
	{:else if !isReceipt}
		<!-- Background decoration (subtle uniform soft glow) -->
		<div class="absolute inset-0 rounded-3xl sm:rounded-[2rem] overflow-hidden pointer-events-none">
			<div
				class="absolute top-0 right-0 w-64 h-64 bg-red-500/[0.06] rounded-full blur-3xl -mr-16 -mt-16 pointer-events-none"
			></div>
		</div>
	{/if}

	<!-- Integrated Wrapped Title Header Strip (same crisp elevated card surface) -->
	<div
		class="relative z-10 mx-6 sm:mx-7 md:mx-8 py-4 sm:py-5 flex items-center justify-center {isDiary
			? 'border-b border-dashed border-[var(--diary-border-strong)] pt-9 sm:pt-7 px-8 sm:px-14'
			: isMagazine
				? 'border-b-2 border-[var(--mag-rule)] py-5 sm:py-6'
				: isReceipt
					? 'flex-col gap-2 py-5 border-b border-dashed border-[var(--rcpt-border-strong)]'
					: isIdol
						? 'flex-col gap-1.5 pt-6 sm:pt-7 pb-4 sm:pb-5 border-b border-[var(--idol-gold-border)]'
						: 'border-b border-gray-100 dark:border-zinc-800/80'}"
	>
		{#if isDiary}
			<div class="inline-flex flex-wrap items-center justify-center gap-x-3 gap-y-2 leading-none">
				<BookOpen class="w-5 h-5 sm:w-6 sm:h-6 text-[var(--diary-accent)] flex-shrink-0" />
				<span
					class="diary-handwriting text-3xl sm:text-4xl md:text-[2.65rem] font-bold text-[var(--diary-ink)] whitespace-nowrap"
				>
					{t('profile.publicActivity.theaterBrand')}
					{#if !profile.publicYear || isWrappedSeason}
						<span class="text-[var(--diary-accent)]">Wrapped</span>
					{/if}
				</span>
				{#if profile.publicYear}
					<span
						class="diary-stamp px-3 py-0.5 sm:px-3.5 sm:py-1 diary-serif text-base sm:text-xl font-bold tracking-wider tabular-nums leading-none whitespace-nowrap"
					>
						{profile.publicYear}
					</span>
				{:else}
					<span
						class="diary-stamp px-3 py-1 text-[11px] sm:text-xs font-extrabold uppercase tracking-[0.18em] leading-none whitespace-nowrap"
					>
						{t('profile.publicActivity.allTimeBadge')}
					</span>
				{/if}
			</div>
		{:else if isMagazine}
			<div
				class="inline-flex flex-wrap items-baseline justify-center gap-x-3 gap-y-1.5 leading-none text-center"
			>
				<span
					class="mag-display text-2xl sm:text-4xl md:text-[2.65rem] font-extrabold uppercase tracking-tight text-[var(--mag-ink)] whitespace-nowrap"
				>
					{t('profile.publicActivity.theaterBrand')}
				</span>
				{#if !profile.publicYear || isWrappedSeason}
					<span
						class="mag-display italic text-2xl sm:text-4xl md:text-[2.65rem] font-bold text-[var(--mag-accent)] whitespace-nowrap"
					>
						Wrapped
					</span>
				{/if}
				{#if profile.publicYear}
					<span
						class="mag-badge-solid px-2.5 py-1 text-sm sm:text-lg font-extrabold tracking-widest tabular-nums leading-none whitespace-nowrap self-center"
					>
						{profile.publicYear}
					</span>
				{:else}
					<span
						class="mag-badge-solid px-2.5 py-1 text-[10px] sm:text-xs font-extrabold uppercase tracking-[0.2em] leading-none whitespace-nowrap self-center"
					>
						{t('profile.publicActivity.allTimeBadge')}
					</span>
				{/if}
			</div>
		{:else if isReceipt}
			<div class="w-full rcpt-rule-double"></div>
			<div class="text-center py-1 space-y-1">
				<p class="text-[10px] font-bold uppercase tracking-[0.24em] text-[var(--rcpt-ink-muted)]">
					MYPAGE48 • FX SUDIRMAN
				</p>
				<div
					class="inline-flex flex-wrap items-center justify-center gap-x-2 gap-y-1 text-lg sm:text-2xl font-extrabold uppercase tracking-[0.1em] text-[var(--rcpt-ink)] leading-tight"
				>
					<span class="whitespace-nowrap">{t('profile.publicActivity.theaterBrand')}</span>
					{#if !profile.publicYear || isWrappedSeason}
						<span class="text-[var(--rcpt-accent)] whitespace-nowrap">WRAPPED</span>
					{/if}
					<span
						class="px-2 py-0.5 border border-[var(--rcpt-ink)] text-xs sm:text-sm font-extrabold tracking-widest tabular-nums whitespace-nowrap"
					>
						{profile.publicYear || t('profile.publicActivity.allTimeBadge')}
					</span>
				</div>
			</div>
			<div class="w-full rcpt-rule-double"></div>
		{:else if isIdol}
			<p class="idol-jp-sub uppercase tracking-[0.22em]">✦ JKT48 劇場 • FAN MEMORY ARCHIVE ✦</p>
			<div
				class="inline-flex flex-wrap items-center justify-center gap-x-2.5 gap-y-1.5 leading-none"
			>
				<span
					class="idol-display text-2xl sm:text-3xl md:text-[2.15rem] font-bold tracking-tight text-[var(--idol-ink)] whitespace-nowrap"
				>
					{t('profile.publicActivity.theaterBrand')}
				</span>
				{#if !profile.publicYear || isWrappedSeason}
					<span
						class="idol-display italic text-2xl sm:text-3xl md:text-[2.15rem] font-bold text-[var(--idol-accent)] whitespace-nowrap"
					>
						Wrapped
					</span>
				{/if}
				{#if profile.publicYear}
					<span
						class="idol-crest-badge px-3 py-1 rounded-full idol-display text-base sm:text-xl font-bold tracking-wider tabular-nums leading-none whitespace-nowrap"
					>
						{profile.publicYear}
					</span>
				{:else}
					<span
						class="idol-crest-badge px-3 py-1 rounded-full text-[11px] sm:text-xs font-extrabold uppercase tracking-[0.16em] leading-none whitespace-nowrap"
					>
						{t('profile.publicActivity.allTimeBadge')}
					</span>
				{/if}
			</div>
		{:else}
			<div
				class="inline-flex flex-wrap items-center justify-center gap-x-2.5 gap-y-1.5 text-xl sm:text-3xl md:text-[2rem] font-black tracking-tight leading-none"
			>
				<Sparkles
					class="w-5 h-5 sm:w-6 sm:h-6 text-red-500 fill-red-500/20 dark:text-red-400 dark:fill-red-400/20 flex-shrink-0"
				/>
				<span class="text-gray-900 dark:text-white whitespace-nowrap">
					{t('profile.publicActivity.theaterBrand')}
				</span>
				{#if !profile.publicYear || isWrappedSeason}
					<span class="text-red-600 dark:text-red-400 whitespace-nowrap">Wrapped</span>
				{/if}
				{#if profile.publicYear}
					<span
						class="inline-flex items-center px-3 py-1 sm:px-3.5 sm:py-1 rounded-xl idol-gradient text-white shadow-md shadow-red-500/25 text-lg sm:text-2xl md:text-[1.65rem] font-black tracking-tight tabular-nums leading-none whitespace-nowrap"
					>
						{profile.publicYear}
					</span>
				{:else}
					<span
						class="inline-flex items-center px-3 py-1 rounded-xl idol-gradient text-white shadow-md shadow-red-500/25 text-xs sm:text-sm font-extrabold uppercase tracking-wider leading-none whitespace-nowrap"
					>
						{t('profile.publicActivity.allTimeBadge')}
					</span>
				{/if}
			</div>
		{/if}
	</div>

	<div
		class="relative z-10 p-6 sm:p-7 md:p-8 flex flex-col md:flex-row md:items-center gap-6 md:gap-8"
	>
		<!-- Left: Avatar + Identity -->
		<div class="flex flex-col sm:flex-row items-center gap-5 sm:gap-6 flex-shrink-0">
			<!-- Avatar (scoped group/avatar so camera overlay ONLY shows on direct avatar hover) -->
			<div class="relative group/avatar flex-shrink-0">
				{#if isDiary}
					<!-- Polaroid Instant Photo Avatar -->
					<div class="diary-polaroid p-2 pb-2.5 -rotate-2 hover:rotate-0 relative">
						<DiaryFastener
							variant="clip"
							tone="brass"
							size="sm"
							class="-top-3 right-2.5 rotate-6"
						/>
						<div
							class="w-24 h-24 sm:w-28 sm:h-28 rounded-[2px] overflow-hidden bg-[var(--diary-paper-soft)] relative border border-[var(--diary-border)]"
						>
							{#if profile.profilePicture}
								<OptimizedImage
									src={profile.profilePicture}
									srcMedium={profile.profilePicture_medium}
									srcSmall={profile.profilePicture_small}
									alt={profile.name}
									blurHash={profile.blurHash}
									sizes="112px"
									class="w-full h-full object-cover"
								/>
							{:else}
								<div
									class="w-full h-full flex items-center justify-center text-[var(--diary-ink-muted)]"
								>
									<User class="w-10 h-10 sm:w-11 sm:h-11" />
								</div>
							{/if}

							{#if isCurrentUser}
								<button
									type="button"
									class="absolute inset-0 bg-black/50 flex items-center justify-center transition-opacity cursor-pointer disabled:cursor-not-allowed {isUploading
										? 'opacity-100'
										: 'opacity-0 group-hover/avatar:opacity-100 focus-visible:opacity-100'}"
									onclick={() => ontriggerUpload?.()}
									disabled={isUploading}
									aria-label="Change profile picture"
								>
									{#if isUploading}
										<div class="flex flex-col items-center gap-1">
											<LoaderCircle class="w-6 h-6 sm:w-7 sm:h-7 text-white animate-spin" />
											<span class="text-[8px] text-white font-bold uppercase tracking-widest">
												{t('common.loading')}
											</span>
										</div>
									{:else}
										<Camera class="w-6 h-6 sm:w-7 sm:h-7 text-white" />
									{/if}
								</button>
							{/if}
						</div>
						<div
							aria-hidden="true"
							class="flex items-center justify-center gap-1.5 mt-1.5 leading-none select-none"
						>
							<svg
								width="10"
								height="10"
								viewBox="0 0 12 12"
								fill="none"
								class="text-[var(--diary-rose)] flex-shrink-0"
							>
								<path
									d="M6 10.2C5.8 10.2 1.5 7.4 1.5 4.2C1.5 2.7 2.6 1.6 4 1.6C4.9 1.6 5.6 2.1 6 2.8C6.4 2.1 7.1 1.6 8 1.6C9.4 1.6 10.5 2.7 10.5 4.2C10.5 7.4 6.2 10.2 6 10.2Z"
									fill="currentColor"
									fill-opacity="0.22"
									stroke="currentColor"
									stroke-width="1.2"
									stroke-linejoin="round"
								/>
							</svg>
							<span
								class="diary-handwriting text-sm sm:text-[15px] font-bold text-[var(--diary-ink-secondary)]"
							>
								memories
							</span>
							<svg
								width="9"
								height="9"
								viewBox="0 0 12 12"
								fill="none"
								class="text-[var(--diary-amber)] flex-shrink-0"
							>
								<path
									d="M6 1L7.2 4.8L11 6L7.2 7.2L6 11L4.8 7.2L1 6L4.8 4.8L6 1Z"
									fill="currentColor"
								/>
							</svg>
						</div>
					</div>
				{:else if isMagazine}
					<!-- Sharp Editorial Photobook Portrait -->
					<div class="mag-photo-frame relative">
						<div
							class="w-24 h-28 sm:w-28 sm:h-32 overflow-hidden bg-[var(--mag-surface-alt)] relative"
						>
							{#if profile.profilePicture}
								<OptimizedImage
									src={profile.profilePicture}
									srcMedium={profile.profilePicture_medium}
									srcSmall={profile.profilePicture_small}
									alt={profile.name}
									blurHash={profile.blurHash}
									sizes="112px"
									class="w-full h-full object-cover"
								/>
							{:else}
								<div
									class="w-full h-full flex items-center justify-center text-[var(--mag-ink-muted)]"
								>
									<User class="w-10 h-10 sm:w-11 sm:h-11" />
								</div>
							{/if}

							{#if isCurrentUser}
								<button
									type="button"
									class="absolute inset-0 bg-black/50 flex items-center justify-center transition-opacity cursor-pointer disabled:cursor-not-allowed {isUploading
										? 'opacity-100'
										: 'opacity-0 group-hover/avatar:opacity-100 focus-visible:opacity-100'}"
									onclick={() => ontriggerUpload?.()}
									disabled={isUploading}
									aria-label="Change profile picture"
								>
									{#if isUploading}
										<div class="flex flex-col items-center gap-1">
											<LoaderCircle class="w-6 h-6 sm:w-7 sm:h-7 text-white animate-spin" />
											<span class="text-[8px] text-white font-bold uppercase tracking-widest">
												{t('common.loading')}
											</span>
										</div>
									{:else}
										<Camera class="w-6 h-6 sm:w-7 sm:h-7 text-white" />
									{/if}
								</button>
							{/if}
						</div>
					</div>
				{:else if isReceipt}
					<!-- Thermal Receipt ID Photo -->
					<div
						class="p-1.5 border border-dashed border-[var(--rcpt-border-strong)] bg-[var(--rcpt-paper-alt)] relative"
					>
						<div class="w-20 h-20 sm:w-24 sm:h-24 overflow-hidden bg-[var(--rcpt-paper)] relative">
							{#if profile.profilePicture}
								<OptimizedImage
									src={profile.profilePicture}
									srcMedium={profile.profilePicture_medium}
									srcSmall={profile.profilePicture_small}
									alt={profile.name}
									blurHash={profile.blurHash}
									sizes="96px"
									class="w-full h-full object-cover"
								/>
							{:else}
								<div
									class="w-full h-full flex items-center justify-center text-[var(--rcpt-ink-muted)]"
								>
									<User class="w-9 h-9" />
								</div>
							{/if}

							{#if isCurrentUser}
								<button
									type="button"
									class="absolute inset-0 bg-black/50 flex items-center justify-center transition-opacity cursor-pointer disabled:cursor-not-allowed {isUploading
										? 'opacity-100'
										: 'opacity-0 group-hover/avatar:opacity-100 focus-visible:opacity-100'}"
									onclick={() => ontriggerUpload?.()}
									disabled={isUploading}
									aria-label="Change profile picture"
								>
									{#if isUploading}
										<div class="flex flex-col items-center gap-1">
											<LoaderCircle class="w-5 h-5 text-white animate-spin" />
										</div>
									{:else}
										<Camera class="w-5 h-5 text-white" />
									{/if}
								</button>
							{/if}
						</div>
					</div>
				{:else if isIdol}
					<!-- Official Namashashin / Photopack Frame -->
					<div class="idol-photocard p-1.5 pb-2 relative">
						<div
							class="w-24 h-28 sm:w-28 sm:h-32 rounded-[3px] overflow-hidden bg-[var(--idol-surface-soft)] relative border border-[var(--idol-border)]"
						>
							{#if profile.profilePicture}
								<OptimizedImage
									src={profile.profilePicture}
									srcMedium={profile.profilePicture_medium}
									srcSmall={profile.profilePicture_small}
									alt={profile.name}
									blurHash={profile.blurHash}
									sizes="112px"
									class="w-full h-full object-cover"
								/>
							{:else}
								<div
									class="w-full h-full flex items-center justify-center text-[var(--idol-ink-muted)]"
								>
									<User class="w-10 h-10 sm:w-11 sm:h-11" />
								</div>
							{/if}

							{#if isCurrentUser}
								<button
									type="button"
									class="absolute inset-0 bg-black/50 flex items-center justify-center transition-opacity cursor-pointer disabled:cursor-not-allowed {isUploading
										? 'opacity-100'
										: 'opacity-0 group-hover/avatar:opacity-100 focus-visible:opacity-100'}"
									onclick={() => ontriggerUpload?.()}
									disabled={isUploading}
									aria-label="Change profile picture"
								>
									{#if isUploading}
										<div class="flex flex-col items-center gap-1">
											<LoaderCircle class="w-6 h-6 sm:w-7 sm:h-7 text-white animate-spin" />
											<span class="text-[8px] text-white font-bold uppercase tracking-widest">
												{t('common.loading')}
											</span>
										</div>
									{:else}
										<Camera class="w-6 h-6 sm:w-7 sm:h-7 text-white" />
									{/if}
								</button>
							{/if}
						</div>
						<p
							class="text-[9px] font-extrabold uppercase tracking-[0.18em] text-[var(--idol-gold)] text-center mt-1.5 leading-none"
						>
							★ JKT48 FAN ★
						</p>
					</div>
				{:else}
					<div
						class="w-24 h-24 sm:w-28 sm:h-28 rounded-full p-1 bg-gradient-to-tr from-red-500/80 via-pink-400/80 to-rose-300/80 shadow-lg shadow-red-500/15"
					>
						<div
							class="w-full h-full rounded-full border-2 border-white dark:border-zinc-900 overflow-hidden bg-gray-100 dark:bg-zinc-800 relative"
						>
							{#if profile.profilePicture}
								<OptimizedImage
									src={profile.profilePicture}
									srcMedium={profile.profilePicture_medium}
									srcSmall={profile.profilePicture_small}
									alt={profile.name}
									blurHash={profile.blurHash}
									sizes="112px"
									class="w-full h-full object-cover"
								/>
							{:else}
								<div class="w-full h-full flex items-center justify-center text-gray-400">
									<User class="w-10 h-10 sm:w-11 sm:h-11" />
								</div>
							{/if}

							<!-- Edit Overlay -->
							{#if isCurrentUser}
								<button
									type="button"
									class="absolute inset-0 bg-black/50 flex items-center justify-center transition-opacity cursor-pointer disabled:cursor-not-allowed {isUploading
										? 'opacity-100'
										: 'opacity-0 group-hover/avatar:opacity-100 focus-visible:opacity-100'}"
									onclick={() => ontriggerUpload?.()}
									disabled={isUploading}
									aria-label="Change profile picture"
								>
									{#if isUploading}
										<div class="flex flex-col items-center gap-1">
											<LoaderCircle class="w-6 h-6 sm:w-7 sm:h-7 text-white animate-spin" />
											<span class="text-[8px] text-white font-bold uppercase tracking-widest">
												{t('common.loading')}
											</span>
										</div>
									{:else}
										<Camera class="w-6 h-6 sm:w-7 sm:h-7 text-white" />
									{/if}
								</button>
							{/if}
						</div>
					</div>
				{/if}

				<!-- Single Oshi Avatar overlay -->
				{#if profile.oshis && profile.oshis.length === 1}
					<div
						class="absolute -bottom-1 -right-1 rounded-full p-0.5 shadow-md flex items-center justify-center aspect-square {isDiary
							? 'bg-[var(--diary-polaroid-bg)] border border-[var(--diary-border-strong)]'
							: isMagazine
								? 'bg-[var(--mag-surface)] border border-[var(--mag-rule)]'
								: isReceipt
									? 'bg-[var(--rcpt-paper)] border border-[var(--rcpt-border-strong)]'
									: isIdol
										? 'bg-[var(--idol-surface)] border border-[var(--idol-gold)]'
										: 'bg-white dark:bg-zinc-900 border border-gray-100 dark:border-zinc-700'}"
					>
						<button
							type="button"
							class="block p-0 m-0 shrink-0 w-8 h-8 sm:w-9 sm:h-9 rounded-full overflow-hidden border-2 bg-gray-100 dark:bg-zinc-800 cursor-help group/oshi relative focus:outline-none aspect-square flex items-center justify-center {isDiary
								? 'border-[var(--diary-rose)]'
								: isMagazine
									? 'border-[var(--mag-accent)]'
									: isReceipt
										? 'border-[var(--rcpt-accent)]'
										: isIdol
											? 'border-[var(--idol-accent)]'
											: 'border-pink-400'}"
						>
							<OptimizedImage
								src={getExternalMediaUrl(profile.oshis[0].profilePicture)}
								srcMedium={getExternalMediaUrl(profile.oshis[0].profilePicture_medium)}
								srcSmall={getExternalMediaUrl(profile.oshis[0].profilePicture_small)}
								alt={profile.oshis[0].name}
								blurHash={profile.oshis[0].blurHash}
								sizes="36px"
								class="w-full h-full object-cover"
							/>
							<div
								class="absolute top-full left-1/2 -translate-x-1/2 mt-2 px-2.5 py-1 bg-gray-800 text-white text-[10px] font-medium rounded shadow-lg opacity-0 invisible group-hover/oshi:opacity-100 group-hover/oshi:visible group-focus/oshi:opacity-100 group-focus/oshi:visible transition-all z-50 text-center whitespace-nowrap pointer-events-none"
							>
								{profile.oshis[0].name}
								<div
									class="absolute bottom-full left-1/2 -translate-x-1/2 border-4 border-transparent border-b-gray-800"
								></div>
							</div>
						</button>
					</div>
				{/if}
			</div>

			<!-- Name + Handle + Oshi -->
			<div class="text-center sm:text-left min-w-0">
				<h1
					class="leading-tight tracking-tight {isDiary
						? 'text-2xl sm:text-3xl diary-serif font-bold text-[var(--diary-ink)]'
						: isMagazine
							? 'text-2xl sm:text-4xl mag-display font-bold text-[var(--mag-ink)]'
							: isReceipt
								? 'text-xl sm:text-2xl font-extrabold uppercase tracking-wider text-[var(--rcpt-ink)]'
								: isIdol
									? 'text-2xl sm:text-3xl idol-display font-bold text-[var(--idol-ink)]'
									: 'text-2xl sm:text-3xl font-black text-gray-900 dark:text-white'}"
				>
					{profile.name}
				</h1>

				<div class="flex flex-col items-center sm:items-start gap-2 mt-1">
					<p
						class="text-sm font-bold {isDiary
							? 'text-[var(--diary-ink-muted)]'
							: isMagazine
								? 'text-xs uppercase tracking-[0.18em] text-[var(--mag-ink-muted)]'
								: isReceipt
									? 'text-xs text-[var(--rcpt-ink-muted)]'
									: isIdol
										? 'text-xs tracking-wider text-[var(--idol-ink-muted)]'
										: 'text-gray-500 dark:text-zinc-400'}"
					>
						@{profile.username}
					</p>

					{#if profile.oshis && profile.oshis.length > 0}
						{#if profile.oshis.length === 1}
							<!-- svelte-ignore a11y_no_static_element_interactions -->
							<!-- svelte-ignore a11y_click_events_have_key_events -->
							<div
								class="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-bold relative cursor-pointer {isDiary
									? 'bg-[var(--diary-rose-soft)] text-[var(--diary-rose)] rounded-lg border border-dashed border-[var(--diary-rose)]/45'
									: isMagazine
										? 'bg-[var(--mag-accent-soft)] text-[var(--mag-accent)] rounded-[2px] border border-[var(--mag-accent)]/40 uppercase tracking-wider text-[11px]'
										: isReceipt
											? 'bg-[var(--rcpt-accent-soft)] text-[var(--rcpt-accent)] rounded-[2px] border border-dashed border-[var(--rcpt-accent)]/50 text-[11px]'
											: isIdol
												? 'bg-[var(--idol-accent-soft)] text-[var(--idol-accent)] rounded-full border border-[var(--idol-gold-border)]'
												: 'bg-pink-50 dark:bg-pink-900/20 text-pink-600 dark:text-pink-400 rounded-full border border-pink-100 dark:border-pink-900/30'}"
								onclick={() => {
									flyingIconsComponent?.burst(3);
								}}
								onmouseenter={() => (isHoveringBadge = true)}
								onmouseleave={() => (isHoveringBadge = false)}
								ontouchstart={() => (isHoveringBadge = true)}
								ontouchend={() => (isHoveringBadge = false)}
								ontouchcancel={() => (isHoveringBadge = false)}
							>
								<Heart
									class="w-3.5 h-3.5 z-10 relative {isDiary
										? 'text-[var(--diary-rose)] fill-[var(--diary-rose)]'
										: isMagazine
											? 'text-[var(--mag-accent)] fill-[var(--mag-accent)]'
											: isReceipt
												? 'text-[var(--rcpt-accent)] fill-[var(--rcpt-accent)]'
												: isIdol
													? 'text-[var(--idol-accent)] fill-[var(--idol-accent)]'
													: 'text-pink-500 fill-pink-500'}"
								/>
								<span class="z-10 relative">{profile.oshis[0].name}</span>

								<FlyingOshiIcons
									bind:this={flyingIconsComponent}
									active={isHoveringBadge}
									memberType={profile.oshis[0].memberType}
								/>
							</div>
						{:else}
							<!-- svelte-ignore a11y_no_static_element_interactions -->
							<!-- svelte-ignore a11y_click_events_have_key_events -->
							<div
								class="inline-flex items-center gap-2 pr-1.5 pl-2.5 py-0.5 transition-all duration-300 relative cursor-pointer {isDiary
									? 'bg-[var(--diary-rose-soft)] rounded-lg border border-dashed border-[var(--diary-rose)]/45'
									: isMagazine
										? 'bg-[var(--mag-accent-soft)] rounded-[2px] border border-[var(--mag-accent)]/40'
										: isReceipt
											? 'bg-[var(--rcpt-accent-soft)] rounded-[2px] border border-dashed border-[var(--rcpt-accent)]/50'
											: isIdol
												? 'bg-[var(--idol-accent-soft)] rounded-full border border-[var(--idol-gold-border)]'
												: 'bg-pink-50 dark:bg-pink-900/20 rounded-full border border-pink-100/80 dark:border-pink-900/30'}"
								onclick={() => {
									flyingIconsComponent?.burst(3);
								}}
								onmouseenter={() => (isHoveringBadge = true)}
								onmouseleave={() => (isHoveringBadge = false)}
								ontouchstart={() => (isHoveringBadge = true)}
								ontouchend={() => (isHoveringBadge = false)}
								ontouchcancel={() => (isHoveringBadge = false)}
							>
								<FlyingOshiIcons
									bind:this={flyingIconsComponent}
									active={isHoveringBadge}
									oshis={profile.oshis}
								/>

								<button
									type="button"
									class="group/heart relative cursor-help focus:outline-none z-10"
								>
									<Heart
										class="w-3.5 h-3.5 {isDiary
											? 'text-[var(--diary-rose)] fill-[var(--diary-rose)]'
											: isMagazine
												? 'text-[var(--mag-accent)] fill-[var(--mag-accent)]'
												: isReceipt
													? 'text-[var(--rcpt-accent)] fill-[var(--rcpt-accent)]'
													: isIdol
														? 'text-[var(--idol-accent)] fill-[var(--idol-accent)]'
														: 'text-pink-500 fill-pink-500'}"
									/>
									<div
										class="absolute top-full left-1/2 -translate-x-1/2 mt-2 px-2.5 py-1 bg-gray-800 text-white text-[10px] font-medium rounded shadow-lg opacity-0 invisible group-hover/heart:opacity-100 group-hover/heart:visible group-focus/heart:opacity-100 group-focus/heart:visible transition-all z-50 text-center whitespace-nowrap pointer-events-none"
									>
										Oshi
										<div
											class="absolute bottom-full left-1/2 -translate-x-1/2 border-4 border-transparent border-b-gray-800"
										></div>
									</div>
								</button>
								<div class="flex items-center">
									{#each profile.oshis as oshi, index}
										<button
											type="button"
											class="group/oshi relative cursor-help transition-all duration-300 hover:z-20 focus:z-20 focus:outline-none {index >
											0
												? '-ml-1.5'
												: ''}"
											style="z-index: {profile.oshis.length - index};"
										>
											<div
												class="relative w-6 h-6 rounded-full overflow-hidden border-2 border-white dark:border-zinc-900 transition-transform duration-300 group-hover/oshi:scale-125 group-focus/oshi:scale-125 bg-gray-100 dark:bg-zinc-800"
											>
												<OptimizedImage
													src={getExternalMediaUrl(oshi.profilePicture)}
													srcMedium={getExternalMediaUrl(oshi.profilePicture_medium)}
													srcSmall={getExternalMediaUrl(oshi.profilePicture_small)}
													alt={oshi.name}
													blurHash={oshi.blurHash}
													sizes="24px"
													class="w-full h-full object-cover"
												/>
											</div>
											<div
												class="absolute top-full left-1/2 -translate-x-1/2 mt-3 px-2 py-1 bg-gray-800 text-white text-[10px] rounded shadow-lg opacity-0 invisible group-hover/oshi:opacity-100 group-hover/oshi:visible group-focus/oshi:opacity-100 group-focus/oshi:visible transition-all z-50 whitespace-nowrap pointer-events-none"
											>
												{oshi.name}
												<div
													class="absolute bottom-full left-1/2 -translate-x-1/2 border-4 border-transparent border-b-gray-800"
												></div>
											</div>
										</button>
									{/each}
								</div>
							</div>
						{/if}
					{/if}
				</div>
			</div>
		</div>

		<!-- Right: Bio (clean divider on desktop, vertically centered) -->
		{#if profile.bio || isCurrentUser || isEditingBio}
			<div
				class="flex-1 min-w-0 w-full md:pl-8 {isDiary
					? 'md:border-l md:border-dashed md:border-[var(--diary-border-strong)]'
					: isMagazine
						? 'md:border-l md:border-[var(--mag-rule-soft)]'
						: isReceipt
							? 'md:border-l md:border-dashed md:border-[var(--rcpt-border-strong)]'
							: isIdol
								? 'md:border-l md:border-[var(--idol-gold-border)]'
								: 'md:border-l md:border-red-100/80 dark:md:border-zinc-800'}"
			>
				{#if isEditingBio}
					<div class="flex flex-col gap-2">
						<div class="relative">
							<textarea
								bind:value={bioValue}
								class="w-full px-4 py-3 text-sm rounded-2xl border outline-none resize-none transition-all duration-300 {isDiary
									? 'border-[var(--diary-border-strong)] bg-[var(--diary-paper-alt)] text-[var(--diary-ink)] focus:ring-2 focus:ring-[var(--diary-accent)]'
									: isMagazine
										? 'rounded-[2px] border-[var(--mag-rule)] bg-[var(--mag-surface-alt)] text-[var(--mag-ink)] focus:ring-2 focus:ring-[var(--mag-accent)]'
										: isReceipt
											? 'rounded-[3px] border-[var(--rcpt-border-strong)] bg-[var(--rcpt-paper-alt)] text-[var(--rcpt-ink)] focus:ring-2 focus:ring-[var(--rcpt-accent)]'
											: isIdol
												? 'rounded-xl border-[var(--idol-gold-border)] bg-[var(--idol-surface-alt)] text-[var(--idol-ink)] focus:ring-2 focus:ring-[var(--idol-accent)]'
												: 'border-gray-200 dark:border-zinc-700 bg-white dark:bg-zinc-800/70 text-gray-900 dark:text-white focus:ring-2 focus:ring-red-500 focus:border-transparent'}"
								placeholder={t('settings.publicProfile.bioPlaceholder')}
								rows="3"
								maxlength="300"
							></textarea>
							<div
								class="absolute bottom-2 right-3 text-[10px] font-bold {bioValue.length >= 300
									? 'text-red-500'
									: 'text-gray-400'}"
							>
								{bioValue.length}/300
							</div>
						</div>
						<div class="flex items-center gap-2 justify-end">
							<button
								type="button"
								class="flex items-center gap-1.5 px-4 py-1.5 ios-liquid-btn-accent text-white rounded-full text-xs font-bold hover:brightness-105 active:scale-95 transition-all duration-300 disabled:opacity-50 cursor-pointer"
								onclick={saveBio}
								disabled={isSavingBio}
							>
								{#if isSavingBio}
									<LoaderCircle class="w-3.5 h-3.5 animate-spin" />
								{:else}
									<Check class="w-3.5 h-3.5" />
								{/if}
								{t('common.save')}
							</button>
							<button
								type="button"
								class="flex items-center gap-1.5 px-4 py-1.5 bg-gray-100 dark:bg-zinc-800 hover:bg-gray-200 dark:hover:bg-zinc-700 text-gray-600 dark:text-gray-400 rounded-xl text-xs font-bold transition-all duration-300 cursor-pointer"
								onclick={cancelEdit}
								disabled={isSavingBio}
							>
								<X class="w-3.5 h-3.5" />
								{t('common.cancel')}
							</button>
						</div>
					</div>
				{:else}
					<div
						class="relative group/bio {isDiary
							? 'diary-ruled-note px-3.5 py-2 rounded-xl bg-[var(--diary-paper-alt)]/60 border border-[var(--diary-border)]'
							: isMagazine
								? 'mag-pullquote py-1'
								: isReceipt
									? 'rcpt-box px-3.5 py-2.5'
									: isIdol
										? 'idol-tile px-4 py-3 border-[var(--idol-gold-border)]'
										: ''}"
					>
						{#if isReceipt}
							<p
								class="text-[9px] font-extrabold uppercase tracking-[0.2em] text-[var(--rcpt-ink-muted)] mb-1"
							>
								MEMO:
							</p>
						{/if}
						{#if profile.bio}
							<!-- svelte-ignore a11y_click_events_have_key_events -->
							<!-- svelte-ignore a11y_no_static_element_interactions -->
							<div
								class="flex items-start gap-3 cursor-pointer md:cursor-auto"
								onclick={() => (isBioExpanded = !isBioExpanded)}
							>
								{#if !isMagazine && !isReceipt}
									<Quote
										class="w-5 h-5 flex-shrink-0 mt-1 {isDiary
											? 'text-[var(--diary-accent)]/50'
											: isIdol
												? 'text-[var(--idol-gold)]/75'
												: 'text-red-300 dark:text-red-500/40'}"
									/>
								{/if}
								<p
									class="whitespace-pre-wrap flex-1 pr-7 {isDiary
										? 'text-sm sm:text-[15px] italic diary-serif text-[var(--diary-ink-secondary)] leading-[28px]'
										: isMagazine
											? 'text-base sm:text-lg italic mag-editorial-serif text-[var(--mag-ink-secondary)] leading-relaxed'
											: isReceipt
												? 'text-xs sm:text-[13px] text-[var(--rcpt-ink-secondary)] leading-relaxed'
												: isIdol
													? 'text-sm sm:text-[15px] italic idol-serif text-[var(--idol-ink-secondary)] leading-relaxed'
													: 'text-sm sm:text-[15px] italic text-gray-600 dark:text-zinc-300 font-medium leading-relaxed'} {isBioExpanded
										? 'line-clamp-none'
										: 'line-clamp-3 md:group-hover/bio:line-clamp-none'}"
								>
									{profile.bio}
								</p>
							</div>
						{:else if isCurrentUser}
							<p
								class="text-sm italic font-medium pr-7 {isDiary
									? 'diary-serif text-[var(--diary-ink-muted)]'
									: isMagazine
										? 'mag-editorial-serif text-[var(--mag-ink-muted)]'
										: isReceipt
											? 'text-xs not-italic text-[var(--rcpt-ink-muted)]'
											: isIdol
												? 'idol-serif text-[var(--idol-ink-muted)]'
												: 'text-gray-400'}"
							>
								{t('settings.publicProfile.noBio')}
							</p>
						{/if}

						{#if isCurrentUser}
							<button
								type="button"
								class="absolute top-1.5 right-1.5 p-1.5 md:opacity-0 md:group-hover/bio:opacity-100 focus-visible:opacity-100 transition-all duration-200 rounded-full border cursor-pointer {isDiary
									? 'text-[var(--diary-ink-muted)] hover:text-[var(--diary-accent)] bg-[var(--diary-paper)] border-[var(--diary-border-strong)]'
									: isMagazine
										? 'rounded-[2px] text-[var(--mag-ink-muted)] hover:text-[var(--mag-accent)] bg-[var(--mag-surface)] border-[var(--mag-rule-soft)]'
										: isReceipt
											? 'rounded-[2px] text-[var(--rcpt-ink-muted)] hover:text-[var(--rcpt-accent)] bg-[var(--rcpt-paper)] border-[var(--rcpt-border-strong)]'
											: isIdol
												? 'text-[var(--idol-gold)] hover:text-[var(--idol-accent)] bg-[var(--idol-surface)] border-[var(--idol-gold-border)]'
												: 'text-gray-400 hover:text-red-500 bg-white/80 dark:bg-zinc-900/80 border-gray-200/70 dark:border-zinc-700'}"
								onclick={() => (isEditingBio = true)}
								title="Edit Bio"
								aria-label="Edit Bio"
							>
								<PencilLine class="w-3.5 h-3.5" />
							</button>
						{/if}
					</div>
				{/if}
			</div>
		{/if}
	</div>
</div>
