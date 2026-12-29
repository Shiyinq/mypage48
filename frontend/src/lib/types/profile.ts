/**
 * Profile-related types for user profiles.
 */

import type { PublicProfileStyle, User, UserOshi } from './auth';

export interface RankInfo {
	current: string;
	xp: number;
	nextLevelXp: number;
	nextRankTitle: string;
}

export interface ProfileStats {
	totalShows: number;
	totalAchievements: number;
	totalTwoShots: number;
	totalLiveWatched: number;
	oshiMeetings: number;
}

export interface ProfileRecentActivity {
	ticketId: string;
	title: string;
	date: string;
	section: string;
	number: string;
	hasTwoShot: boolean;
	twoShotMember?: string;
}

export interface OshiTwoShotCounts {
	roulette: number;
	birthday: number;
	graduate?: number;
	chekicha?: number;
}

export interface ProfileFullResponse {
	profile: User;
	oshis: UserOshi[];
	rank: RankInfo;
	stats: ProfileStats;
	oshiTwoShots: OshiTwoShotCounts;
	oshiTwoShotsList: OshiTwoShotCounts[];
	oshiMeetingsList: number[];
	recentActivity: ProfileRecentActivity[];
}

/**
 * Extended User type with profile stats for the profile page.
 * These optional fields are populated from ProfileFullResponse when fetching profile.
 */
export interface UserWithProfileStats extends User {
	/** Page48-only ban: the account is hidden and read-only. */
	isBanned?: boolean;
	/** When a timed ban lapses; null for a permanent ban. */
	bannedUntil?: string | null;
	profileRank?: RankInfo;
	profileStats?: ProfileStats;
	profileOshiTwoShots?: OshiTwoShotCounts;
	profileOshiTwoShotsList?: OshiTwoShotCounts[];
	profileOshiMeetingsList?: number[];
	profileRecentActivity?: ProfileRecentActivity[];
}

/**
 * Public profile data for public-facing profile pages.
 */
export interface PublicProfileData {
	name: string;
	username: string;
	bio?: string | null;
	profilePicture?: string | null;
	profilePicture_medium?: string | null;
	profilePicture_small?: string | null;
	blurHash?: string | null;
	oshis: UserOshi[];
	publicYear?: number | null;
	publicStyle?: PublicProfileStyle;
	isPublic?: boolean;
	isOwner?: boolean;
	wrapped?: WrappedStats | null;
}

/**
 * Single-page JKT48 Theater Wrapped types.
 */
export interface WrappedMemberStat {
	id: string;
	name: string;
	nickname?: string | null;
	generation?: string | null;
	memberType?: string | null;
	count: number;
	percentageOfShows: number;
	isOshi: boolean;
	imageUrl?: string | null;
	imageUrl_medium?: string | null;
	imageUrl_small?: string | null;
	blurHash?: string | null;
}

export interface WrappedTeamStat {
	team: string;
	count: number;
	percentageOfShows: number;
}

export interface WrappedOshiStat {
	id: string;
	name: string;
	nickname?: string | null;
	generation?: string | null;
	memberType?: string | null;
	profilePicture?: string | null;
	profilePicture_medium?: string | null;
	profilePicture_small?: string | null;
	blurHash?: string | null;
	theaterMeetings: number;
	twoShotCount: number;
}

export interface WrappedTwoShotStat {
	name: string;
	count: number;
	imageUrl?: string | null;
	imageUrl_medium?: string | null;
	imageUrl_small?: string | null;
	blurHash?: string | null;
}

export interface WrappedTwoShotBreakdown {
	roulette: number;
	birthday: number;
	graduate: number;
	chekicha: number;
}

export interface WrappedShowHighlight {
	title: string;
	date: string;
	time?: string | null;
	seat?: string | null;
}

export interface WrappedPeakMonth {
	monthIndex: number;
	count: number;
}

export interface WrappedFavoriteDay {
	day: string;
	count: number;
}

export interface WrappedStats {
	totalShows: number;
	estimatedHours: number;
	totalTwoShots: number;
	topRow?: string | null;
	topRowCount: number;
	topSeat?: string | null;
	topSeatCount: number;
	topShow?: string | null;
	topShowCount: number;
	rowCounts: Record<string, number>;
	seatCounts: Record<string, number>;
	showCounts: Record<string, number>;
	heatmapData: Record<string, number>;
	matchedShowsCount: number;
	matchedTeamShowsCount: number;
	uniqueMembersMet: number;
	totalActiveMembers: number;
	twoShotBreakdown: WrappedTwoShotBreakdown;
	topMembersMet: WrappedMemberStat[];
	topTeams: WrappedTeamStat[];
	oshiSpotlight: WrappedOshiStat[];
	topTwoShots: WrappedTwoShotStat[];
	monthlyCounts: number[];
	peakMonth?: WrappedPeakMonth | null;
	favoriteDay?: WrappedFavoriteDay | null;
	firstShow?: WrappedShowHighlight | null;
	lastShow?: WrappedShowHighlight | null;
	unlockedAchievements: number;
	totalAchievements: number;
}
