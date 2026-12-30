/**
 * Ticket-related types for theater tickets.
 */

import type { PaginationMeta } from './common';
import type { TwoShotType } from '$lib/constants/twoShot';

export interface Ticket {
	_id: string;
	user_id: string | null;
	ticket_id: string;
	event: {
		title: string;
		date: string; // YYYY-MM-DD
		day: string;
		time: string;
		gate_open?: string;
		venue: string;
	};
	seat: {
		section: string;
		number: string | number;
	};
	price: number;
	currency: string;
	rules: {
		refund_allowed: boolean;
		exchange_allowed: boolean;
	};
	created_at: string;
	updated_at: string;
	imageUrl?: string; // Kept for local UI display functionality
	imageUrl_medium?: string;
	imageUrl_small?: string;
	blurHash?: string;
	notes?: string; // User's personal notes/diary for the show
	is_favorite?: boolean;
	two_shot?: {
		imageUrl?: string;
		imageUrl_medium?: string;
		imageUrl_small?: string;
		blurHash?: string;
		member_name: string;
		type: TwoShotType;
		price: number;
		is_favorite?: boolean;
	} | null;
}

export interface TicketFilters {
	title?: string;
	hasTwoShot?: boolean;
	isFavorite?: boolean;
	days?: string[];
	startDate?: string;
	endDate?: string;
}

export interface TicketPaginationResponse {
	data: Ticket[];
	meta: PaginationMeta;
}

export interface AnalysisResult {
	title: string;
	date: string;
	time: string;
	gate_open?: string | null;
	day: string;
	section: string;
	number: string;
	price: number;
	ticket_id: string;
	box_2d?: number[] | null;
}

export interface AnalyzeTicketsResponse {
	tickets: AnalysisResult[];
	total_detected: number;
	truncated: boolean;
	max_tickets: number;
}

export interface TicketBatchCreateResponse {
	tickets: Ticket[];
	created_count: number;
}
