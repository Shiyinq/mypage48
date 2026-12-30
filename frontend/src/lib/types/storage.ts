export interface ImageUploadResponse {
	filename: string;
	url: string;
	blurHash?: string;
}

export interface BatchImageUploadItem {
	image: string;
	category: ImageCategory;
	slug?: string;
}

export interface BatchImageUploadResponse {
	results: ImageUploadResponse[];
}

export interface PresignedUrlResponse {
	url: string;
	expires_in: number;
}

export type ImageCategory =
	| 'ticket'
	| 'twoshot'
	| 'avatar'
	| 'journal'
	| 'member'
	| 'setlist'
	| 'page48'
	| 'banner';

export interface BatchPresignedUrlRequest {
	filenames: string[];
}

export interface BatchPresignedUrlResponse {
	urls: Record<string, string>;
	expires_in: number;
}
