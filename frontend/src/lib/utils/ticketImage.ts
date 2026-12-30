/**
 * Client-side image optimization and safe auto-cropping utilities for ticket scanning.
 * Designed to fail gracefully so detected ticket data is never lost if cropping fails.
 */

import { THEATER_ROWS } from '$lib/constants';
import type { TwoShotType } from '$lib/constants/twoShot';
import type { AnalysisResult } from '$lib/types';
import { calculateDayFromDate, calculateGateOpenTime } from '$lib/utils/ticketUtils';

export interface DraftTicket {
	uid: string;
	image: string | null;
	cropFailed: boolean;
	showTwoShot: boolean;
	twoShotImage: string | null;
	formData: {
		event: {
			title: string;
			date: string;
			day: string;
			time: string;
			gate_open: string;
			venue: string;
		};
		seat: {
			section: string;
			number: string;
		};
		ticket_id: string;
		price: number;
		currency: string;
		notes: string;
		rules: { refund_allowed: boolean; exchange_allowed: boolean };
		two_shot: {
			imageUrl: string;
			member_name: string;
			type: TwoShotType;
			price: number;
		};
	};
}

export function loadImageElement(src: string): Promise<HTMLImageElement> {
	return new Promise((resolve, reject) => {
		const img = new Image();
		img.onload = () => {
			if (img.naturalWidth > 0 && img.naturalHeight > 0) {
				resolve(img);
			} else {
				reject(new Error('Invalid image dimensions'));
			}
		};
		img.onerror = () => reject(new Error('Failed to decode image'));
		img.src = src;
	});
}

function estimateBase64Bytes(dataUrl: string): number {
	const commaIdx = dataUrl.indexOf(',');
	const rawLength = commaIdx >= 0 ? dataUrl.length - commaIdx - 1 : dataUrl.length;
	return Math.ceil(rawLength * 0.75);
}

/**
 * Optimize an image for AI scanning: keeps up to 4K resolution (3840px) so
 * small text on 30-100 tickets stays legible while ensuring decoded size stays
 * safely below the backend limit.
 */
export async function optimizeScanImage(
	dataUrl: string,
	maxDimension = 3840,
	maxDecodedBytes = 15 * 1024 * 1024
): Promise<string> {
	const img = await loadImageElement(dataUrl);
	const origW = img.naturalWidth;
	const origH = img.naturalHeight;
	const maxSide = Math.max(origW, origH);

	const needsResize = maxSide > maxDimension;
	const approxBytes = estimateBase64Bytes(dataUrl);

	// Keep original untouched if already crisp, reasonable size, and allowed MIME
	if (
		!needsResize &&
		approxBytes <= maxDecodedBytes &&
		(dataUrl.startsWith('data:image/jpeg') ||
			dataUrl.startsWith('data:image/png') ||
			dataUrl.startsWith('data:image/webp'))
	) {
		return dataUrl;
	}

	const scale = needsResize ? maxDimension / maxSide : 1;
	const targetW = Math.max(1, Math.round(origW * scale));
	const targetH = Math.max(1, Math.round(origH * scale));

	const canvas = document.createElement('canvas');
	canvas.width = targetW;
	canvas.height = targetH;
	const ctx = canvas.getContext('2d');
	if (!ctx) return dataUrl;

	ctx.fillStyle = '#ffffff';
	ctx.fillRect(0, 0, targetW, targetH);
	ctx.drawImage(img, 0, 0, targetW, targetH);

	const qualities = [0.92, 0.86, 0.8, 0.72];
	let bestOutput = canvas.toDataURL('image/jpeg', 0.92);
	for (const quality of qualities) {
		bestOutput = canvas.toDataURL('image/jpeg', quality);
		if (estimateBase64Bytes(bestOutput) <= maxDecodedBytes) {
			return bestOutput;
		}
	}

	return bestOutput;
}

/**
 * Optimize a single ticket or 2-shot photo before uploading to storage (max 2000px, < 8 MB).
 */
export async function optimizeUploadPhoto(
	dataUrl: string,
	maxDimension = 2000,
	maxDecodedBytes = 6 * 1024 * 1024
): Promise<string> {
	return optimizeScanImage(dataUrl, maxDimension, maxDecodedBytes);
}

/**
 * Safely crop an individual ticket from an already-loaded HTMLImageElement using
 * Gemini's normalized [ymin, xmin, ymax, xmax] (0-1000) bounding box.
 * Never throws; returns null when the box is missing, invalid, or cropping fails.
 */
export function cropTicketFromBox(
	sourceImg: HTMLImageElement,
	box2d: number[] | null | undefined,
	maxCropDimension = 1200
): string | null {
	try {
		if (!Array.isArray(box2d) || box2d.length !== 4) return null;
		const parsed = box2d.map((n) => Number(n));
		if (parsed.some((n) => !Number.isFinite(n))) return null;

		const [rawYmin, rawXmin, rawYmax, rawXmax] = parsed.map((n) => Math.max(0, Math.min(1000, n)));
		if (rawYmax <= rawYmin || rawXmax <= rawXmin) return null;
		if (rawYmax - rawYmin < 15 || rawXmax - rawXmin < 15) return null;

		const imgW = sourceImg.naturalWidth;
		const imgH = sourceImg.naturalHeight;
		if (imgW <= 0 || imgH <= 0) return null;

		// Add gentle 2% padding around the detected box so ticket edges aren't clipped
		const padY = (rawYmax - rawYmin) * 0.02;
		const padX = (rawXmax - rawXmin) * 0.02;

		const ymin = Math.max(0, rawYmin - padY);
		const xmin = Math.max(0, rawXmin - padX);
		const ymax = Math.min(1000, rawYmax + padY);
		const xmax = Math.min(1000, rawXmax + padX);

		const sx = Math.floor((xmin / 1000) * imgW);
		const sy = Math.floor((ymin / 1000) * imgH);
		const sw = Math.ceil(((xmax - xmin) / 1000) * imgW);
		const sh = Math.ceil(((ymax - ymin) / 1000) * imgH);

		if (sw < 20 || sh < 20) return null;

		const clampW = Math.min(sw, imgW - sx);
		const clampH = Math.min(sh, imgH - sy);
		if (clampW < 20 || clampH < 20) return null;

		const maxSide = Math.max(clampW, clampH);
		const scale = maxSide > maxCropDimension ? maxCropDimension / maxSide : 1;
		const outW = Math.max(1, Math.round(clampW * scale));
		const outH = Math.max(1, Math.round(clampH * scale));

		const canvas = document.createElement('canvas');
		canvas.width = outW;
		canvas.height = outH;
		const ctx = canvas.getContext('2d');
		if (!ctx) return null;

		ctx.drawImage(sourceImg, sx, sy, clampW, clampH, 0, 0, outW, outH);
		const result = canvas.toDataURL('image/jpeg', 0.88);
		return result.startsWith('data:image/') ? result : null;
	} catch {
		return null;
	}
}

/**
 * Safely crop all detected tickets from a source scan image.
 * Always returns an array of the exact same length as `boxes`.
 */
export async function cropAllTicketsFromImage(
	sourceDataUrl: string,
	boxes: Array<number[] | null | undefined>
): Promise<Array<string | null>> {
	if (boxes.length === 0) return [];
	try {
		const sourceImg = await loadImageElement(sourceDataUrl);
		return boxes.map((box) => cropTicketFromBox(sourceImg, box));
	} catch {
		return boxes.map(() => null);
	}
}

export function normalizeTime(raw: string | null | undefined): string {
	if (!raw) return '';
	const clean = raw.trim().toUpperCase();
	const amPmMatch = clean.match(/(\d{1,2})[:.](\d{2})\s*(AM|PM)?/);
	if (amPmMatch) {
		const [, h, m, period] = amPmMatch;
		let hours = parseInt(h, 10);
		if (period === 'PM' && hours < 12) hours += 12;
		if (period === 'AM' && hours === 12) hours = 0;
		return `${hours.toString().padStart(2, '0')}:${m}`;
	}
	const simpleMatch = clean.match(/(\d{1,2})[:.](\d{2})/);
	return simpleMatch ? `${simpleMatch[1].padStart(2, '0')}:${simpleMatch[2]}` : '';
}

export function matchSetlistTitle(rawTitle: string | undefined, setlists: string[]): string {
	const cleaned = (rawTitle || '').trim();
	if (!cleaned || setlists.length === 0) return '';
	const lower = cleaned.toLowerCase();

	// 1. Exact case-insensitive match
	const exact = setlists.find((opt) => opt.toLowerCase() === lower);
	if (exact) return exact;

	// 2. Substring match in either direction
	const partial = setlists.find(
		(opt) => lower.includes(opt.toLowerCase()) || opt.toLowerCase().includes(lower)
	);
	return partial || '';
}

export function normalizeTheaterRow(rawSection: string | undefined): string {
	const inputChar = (rawSection || '').toUpperCase().trim().charAt(0);
	return (THEATER_ROWS as ReadonlyArray<string>).includes(inputChar) ? inputChar : '';
}

export function createEmptyDraftTicket(uid: string): DraftTicket {
	const today = new Date().toISOString().split('T')[0];
	return {
		uid,
		image: null,
		cropFailed: false,
		showTwoShot: false,
		twoShotImage: null,
		formData: {
			event: {
				title: '',
				date: today,
				day: calculateDayFromDate(today),
				time: '',
				gate_open: '',
				venue: 'JKT48 Theater'
			},
			seat: {
				section: '',
				number: ''
			},
			ticket_id: '',
			price: 200000,
			currency: 'IDR',
			notes: '',
			rules: { refund_allowed: false, exchange_allowed: false },
			two_shot: {
				imageUrl: '',
				member_name: '',
				type: 'Roulette' as TwoShotType,
				price: 100000
			}
		}
	};
}

export function createDraftFromAnalysis(
	result: AnalysisResult,
	setlists: string[],
	croppedImage: string | null,
	uid: string
): DraftTicket {
	const today = new Date().toISOString().split('T')[0];
	const date = result.date && /^\d{4}-\d{2}-\d{2}$/.test(result.date) ? result.date : today;
	const time = normalizeTime(result.time);
	const gateOpen = normalizeTime(result.gate_open) || calculateGateOpenTime(time);

	return {
		uid,
		image: croppedImage,
		cropFailed: croppedImage === null,
		showTwoShot: false,
		twoShotImage: null,
		formData: {
			event: {
				title: matchSetlistTitle(result.title, setlists),
				date,
				day: result.day || calculateDayFromDate(date),
				time,
				gate_open: gateOpen,
				venue: 'JKT48 Theater'
			},
			seat: {
				section: normalizeTheaterRow(result.section),
				number: result.number || ''
			},
			ticket_id: result.ticket_id || '',
			price: result.price && result.price > 0 ? result.price : 200000,
			currency: 'IDR',
			notes: '',
			rules: { refund_allowed: false, exchange_allowed: false },
			two_shot: {
				imageUrl: '',
				member_name: '',
				type: 'Roulette' as TwoShotType,
				price: 100000
			}
		}
	};
}

export function getDraftMissingFields(draft: DraftTicket): string[] {
	const missing: string[] = [];
	if (!draft.formData.event.title) missing.push('forms.showTitle');
	if (!draft.formData.event.date) missing.push('forms.date');
	if (!draft.formData.event.time) missing.push('forms.showTime');
	if (!draft.formData.seat.section) missing.push('forms.row');
	if (!draft.formData.seat.number) missing.push('forms.seatNumber');
	if (!(Number(draft.formData.price) > 0)) missing.push('forms.price');
	if (!draft.formData.ticket_id) missing.push('forms.ticketId');
	if (draft.showTwoShot) {
		if (!draft.formData.two_shot.member_name) missing.push('forms.memberName');
		if (
			draft.formData.two_shot.price === null ||
			draft.formData.two_shot.price === undefined ||
			Number(draft.formData.two_shot.price) < 0
		) {
			missing.push('forms.price');
		}
	}
	return missing;
}

export function isDraftTicketValid(draft: DraftTicket): boolean {
	return getDraftMissingFields(draft).length === 0;
}
