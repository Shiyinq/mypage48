<script lang="ts">
	import { adminStore } from '$lib/stores/admin.svelte';
	import { onMount } from 'svelte';
	import {
		Users,
		UserCheck,
		ShieldCheck,
		MessageSquare,
		Activity,
		Globe,
		Ticket,
		Camera,
		BookOpen,
		Heart,
		Wallet,
		Star,
		Music,
		Calendar,
		MonitorPlay,
		Radio,
		Newspaper,
		Gift,
		Video,
		ListOrdered
	} from 'lucide-svelte';
	import AdminDashboardSkeleton from '$lib/components/skeletons/AdminDashboardSkeleton.svelte';

	import { useTranslation } from '$lib/i18n/useTranslation';

	const { t } = useTranslation();

	onMount(() => {
		adminStore.loadDashboardStats();
	});

	let usersStats = $derived(adminStore.dashboardStats.users);
	let mypageStats = $derived(adminStore.dashboardStats.mypage);
	let theaterStats = $derived(adminStore.dashboardStats.theater);

	function formatCurrency(amount: number) {
		return new Intl.NumberFormat('id-ID', {
			style: 'currency',
			currency: 'IDR',
			maximumFractionDigits: 0
		}).format(amount);
	}
</script>

<div class="space-y-8 pb-10">
	{#if adminStore.isDashboardStatsLoading || !usersStats || !mypageStats || !theaterStats}
		<AdminDashboardSkeleton />
	{:else}
		<!-- DATA USERS SECTION -->
		<section>
			<div class="flex items-center gap-3 mb-4">
				<div
					class="p-2 bg-gradient-to-br from-blue-400 to-blue-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(59,130,246,0.45)] text-white rounded-xl"
				>
					<Users class="w-6 h-6" />
				</div>
				<h2 class="text-xl font-bold text-gray-900 dark:text-white">
					{t('admin.dashboard.stats.dataUsers')}
				</h2>
			</div>

			<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
				<!-- Total Users -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-blue-400 to-blue-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(59,130,246,0.45)] text-white rounded-xl shrink-0"
						>
							<Users class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{usersStats.total_users}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.totalUsers')}</span
								>
							</div>
							<div
								class="flex items-center gap-1 text-[11px] text-blue-500 dark:text-blue-400 font-medium mt-1"
							>
								{t('admin.dashboard.stats.joinedToday', { count: usersStats.users_joined_today })}
							</div>
						</div>
					</div>
				</div>

				<!-- Active & Public -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-green-400 to-green-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(34,197,94,0.45)] text-white rounded-xl shrink-0"
						>
							<Activity class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-1">
								<span class="text-2xl font-black text-gray-900 dark:text-white leading-none"
									>{usersStats.active_users_last_days}</span
								>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.active7d')}</span
								>
							</div>
							<div
								class="flex items-center gap-1 text-[11px] font-medium text-gray-500 dark:text-gray-400 mt-0.5"
							>
								<Globe class="w-3 h-3" />
								{usersStats.public_profiles}
								{t('admin.dashboard.stats.publicProfiles')}
							</div>
						</div>
					</div>
				</div>

				<!-- Verified/Unverified -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-purple-400 to-purple-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(168,85,247,0.45)] text-white rounded-xl shrink-0"
						>
							<UserCheck class="w-6 h-6" />
						</div>
						<div class="flex-1 space-y-1.5">
							<div class="flex items-center justify-between">
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<div class="w-1.5 h-1.5 rounded-full bg-green-500"></div>
									{t('admin.dashboard.stats.verified')}
								</div>
								<span class="font-bold text-gray-900 dark:text-white text-sm"
									>{usersStats.verified_users}</span
								>
							</div>
							<div class="flex items-center justify-between">
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<div class="w-1.5 h-1.5 rounded-full bg-yellow-500"></div>
									{t('admin.dashboard.stats.unverified')}
								</div>
								<span class="font-bold text-gray-900 dark:text-white text-sm"
									>{usersStats.unverified_users}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Admins & Feedback -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-orange-400 to-orange-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(249,115,22,0.45)] text-white rounded-xl shrink-0"
						>
							<ShieldCheck class="w-6 h-6" />
						</div>
						<div class="flex-1 space-y-1.5">
							<div class="flex items-center justify-between">
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<ShieldCheck class="w-3.5 h-3.5" />
									{t('admin.dashboard.stats.admins')}
								</div>
								<span class="font-bold text-gray-900 dark:text-white text-sm"
									>{usersStats.total_admins}</span
								>
							</div>
							<div class="flex items-center justify-between">
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<MessageSquare class="w-3.5 h-3.5" />
									{t('admin.dashboard.stats.feedback')}
								</div>
								<span class="font-bold text-gray-900 dark:text-white text-sm"
									>{usersStats.total_feedback}</span
								>
							</div>
						</div>
					</div>
				</div>
			</div>
		</section>

		<!-- DATA MYPAGE SECTION -->
		<section>
			<div class="flex items-center gap-3 mb-4 mt-8">
				<div
					class="p-2 bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] text-white rounded-xl"
				>
					<Heart class="w-6 h-6" />
				</div>
				<h2 class="text-xl font-bold text-gray-900 dark:text-white">
					{t('admin.dashboard.stats.dataMyPage')}
				</h2>
			</div>

			<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
				<!-- Tickets -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] text-white rounded-xl shrink-0"
						>
							<Ticket class="w-6 h-6" />
						</div>
						<div>
							<div class="text-2xl font-black text-gray-900 dark:text-white leading-none mb-1">
								{mypageStats.total_tickets}
							</div>
							<div class="text-xs font-medium text-gray-500 dark:text-gray-400">
								{t('admin.dashboard.stats.ticketsLogged')}
							</div>
						</div>
					</div>
				</div>

				<!-- 2-Shot -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-indigo-400 to-indigo-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(99,102,241,0.45)] text-white rounded-xl shrink-0"
						>
							<Camera class="w-6 h-6" />
						</div>
						<div>
							<div class="text-2xl font-black text-gray-900 dark:text-white leading-none mb-1">
								{mypageStats.total_2shot}
							</div>
							<div class="text-xs font-medium text-gray-500 dark:text-gray-400">
								{t('admin.dashboard.stats.total2Shot')}
							</div>
						</div>
					</div>
				</div>

				<!-- Journals & Favorites -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-teal-400 to-teal-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(20,184,166,0.45)] text-white rounded-xl shrink-0"
						>
							<BookOpen class="w-6 h-6" />
						</div>
						<div class="flex-1 space-y-1.5">
							<div class="flex items-center gap-4">
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<BookOpen class="w-3.5 h-3.5" />
									{t('admin.dashboard.stats.journals')}
									<span class="font-bold text-gray-900 dark:text-white text-sm ml-0.5"
										>{mypageStats.total_journal}</span
									>
								</div>
								<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
									<Star class="w-3.5 h-3.5 text-yellow-400" />
									{t('admin.dashboard.stats.favorites')}
									<span class="font-bold text-gray-900 dark:text-white text-sm ml-0.5"
										>{mypageStats.total_favorites}</span
									>
								</div>
							</div>
							<div class="flex items-center gap-1.5 text-xs text-gray-600 dark:text-gray-400">
								<ListOrdered class="w-3.5 h-3.5 text-blue-400" />
								{t('admin.dashboard.stats.sorters')}
								<span class="font-bold text-gray-900 dark:text-white text-sm ml-0.5"
									>{mypageStats.total_sorter}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Money Spent -->
				<div
					class="bg-gradient-to-br from-green-400 to-emerald-600 p-4 rounded-2xl shadow-md text-white"
				>
					<div class="flex items-center gap-4">
						<div class="p-3 bg-white/20 rounded-xl shrink-0">
							<Wallet class="w-6 h-6" />
						</div>
						<div class="overflow-hidden">
							<div
								class="text-xl font-black leading-none mb-1 truncate"
								title={formatCurrency(mypageStats.total_money_spent_idr)}
							>
								{formatCurrency(mypageStats.total_money_spent_idr)}
							</div>
							<div class="text-xs font-medium text-green-50 truncate">
								{t('admin.dashboard.stats.totalEstSpent')}
							</div>
						</div>
					</div>
				</div>
			</div>
		</section>

		<!-- DATA THEATER SECTION -->
		<section>
			<div class="flex items-center gap-3 mb-4 mt-8">
				<div
					class="p-2 bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)] text-white rounded-xl"
				>
					<Star class="w-6 h-6" />
				</div>
				<h2 class="text-xl font-bold text-gray-900 dark:text-white">
					{t('admin.dashboard.stats.dataTheater')}
				</h2>
			</div>

			<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
				<!-- Members -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-red-400 to-red-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(239,68,68,0.45)] text-white rounded-xl shrink-0"
						>
							<Users class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_members_jkt}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.members')}</span
								>
							</div>
							<div
								class="flex items-center gap-3 text-[11px] text-gray-500 dark:text-gray-400 mt-1"
							>
								<span class="flex items-center gap-1.5"
									><div class="w-1.5 h-1.5 rounded-full bg-green-500"></div>
									{theaterStats.active_members_count}
									{t('admin.dashboard.stats.active')}</span
								>
								<span class="flex items-center gap-1.5"
									><div class="w-1.5 h-1.5 rounded-full bg-gray-400"></div>
									{theaterStats.graduated_members_count}
									{t('admin.dashboard.stats.grad')}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Setlists -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-purple-400 to-purple-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(168,85,247,0.45)] text-white rounded-xl shrink-0"
						>
							<Music class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_setlists}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.setlists')}</span
								>
							</div>
							<div
								class="flex items-center gap-3 text-[11px] text-gray-500 dark:text-gray-400 mt-1"
							>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-green-500"></div>
									{theaterStats.active_setlists_count}
									{t('admin.dashboard.stats.active')}</span
								>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-gray-400"></div>
									{theaterStats.inactive_setlists_count}
									{t('admin.dashboard.stats.inactive')}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Shows -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-indigo-400 to-indigo-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(99,102,241,0.45)] text-white rounded-xl shrink-0"
						>
							<MonitorPlay class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_show_setlist}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.shows')}</span
								>
							</div>
							<div
								class="flex items-center gap-1 text-[11px] text-indigo-500 dark:text-indigo-400 font-medium mt-1"
							>
								{theaterStats.total_upcoming_shows}
								{t('admin.dashboard.stats.upcoming')}
							</div>
						</div>
					</div>
				</div>

				<!-- Events -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-orange-400 to-orange-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(249,115,22,0.45)] text-white rounded-xl shrink-0"
						>
							<Calendar class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_events}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.events')}</span
								>
							</div>
							<div
								class="flex items-center gap-1 text-[11px] text-orange-500 dark:text-orange-400 font-medium mt-1"
							>
								{theaterStats.total_upcoming_events}
								{t('admin.dashboard.stats.upcoming')}
							</div>
						</div>
					</div>
				</div>

				<!-- News -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-sky-400 to-sky-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(14,165,233,0.45)] text-white rounded-xl shrink-0"
						>
							<Newspaper class="w-6 h-6" />
						</div>
						<div>
							<div class="text-2xl font-black text-gray-900 dark:text-white leading-none mb-1">
								{theaterStats.total_news}
							</div>
							<div class="text-xs font-medium text-gray-500 dark:text-gray-400">
								{t('admin.dashboard.stats.newsPublished')}
							</div>
						</div>
					</div>
				</div>

				<!-- Live -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-cyan-400 to-cyan-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(6,182,212,0.45)] text-white rounded-xl shrink-0"
						>
							<Radio class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_live_member}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.liveHistory')}</span
								>
							</div>
							<div
								class="flex items-center gap-3 text-[11px] text-gray-500 dark:text-gray-400 mt-1"
							>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-blue-400"></div>
									{theaterStats.showroom_live_count}
									{t('admin.dashboard.stats.sr')}</span
								>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-rose-500"></div>
									{theaterStats.idn_live_count}
									{t('admin.dashboard.stats.idn')}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Replay Live -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-fuchsia-400 to-fuchsia-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(217,70,239,0.45)] text-white rounded-xl shrink-0"
						>
							<Video class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-0.5">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.total_replay_live}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.replayLive')}</span
								>
							</div>
							<div
								class="flex items-center gap-3 text-[11px] text-gray-500 dark:text-gray-400 mt-1"
							>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-blue-400"></div>
									{theaterStats.showroom_replay_count}
									{t('admin.dashboard.stats.sr')}</span
								>
								<span class="flex items-center gap-1"
									><div class="w-1.5 h-1.5 rounded-full bg-rose-500"></div>
									{theaterStats.idn_replay_count}
									{t('admin.dashboard.stats.idn')}</span
								>
							</div>
						</div>
					</div>
				</div>

				<!-- Birthdays -->
				<div class="ios-liquid-glass p-4 rounded-2xl">
					<div class="flex items-center gap-4">
						<div
							class="p-3 bg-gradient-to-br from-pink-400 to-pink-600 border border-white/40 shadow-[inset_0_1px_1px_rgba(255,255,255,0.5),0_4px_10px_-2px_rgba(236,72,153,0.45)] text-white rounded-xl shrink-0"
						>
							<Gift class="w-6 h-6" />
						</div>
						<div>
							<div class="flex items-baseline gap-2 mb-1">
								<div class="text-2xl font-black text-gray-900 dark:text-white leading-none">
									{theaterStats.upcoming_birthdays_count}
								</div>
								<span class="text-xs font-medium text-gray-400"
									>{t('admin.dashboard.stats.upcoming')}</span
								>
							</div>
							<div class="text-xs font-medium text-gray-500 dark:text-gray-400">
								{t('admin.dashboard.stats.birthdaysThisYear')}
							</div>
						</div>
					</div>
				</div>
			</div>
		</section>
	{/if}
</div>
