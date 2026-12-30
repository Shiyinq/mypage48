/**
 * File upload validation utilities
 * Provides security validation for file uploads
 */

export const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp'] as const;

export const MAX_FILE_SIZE_BYTES = 3 * 1024 * 1024; // 3 MB
export const MAX_SCAN_FILE_SIZE_BYTES = 20 * 1024 * 1024; // 20 MB (modern smartphone photos)
export const MAX_TICKET_PHOTO_SIZE_BYTES = MAX_SCAN_FILE_SIZE_BYTES;

export interface FileValidationResult {
	valid: boolean;
	error?: 'FILE_TOO_LARGE' | 'SCAN_FILE_TOO_LARGE' | 'INVALID_TYPE' | 'NO_FILE';
}

/**
 * Validate a file for upload
 * Checks file type and size
 */
export function validateImageFile(
	file: File | null | undefined,
	maxSizeBytes: number = MAX_FILE_SIZE_BYTES
): FileValidationResult {
	if (!file) {
		return { valid: false, error: 'NO_FILE' };
	}

	// Check MIME type first so non-images get a clear type error
	if (!ALLOWED_IMAGE_TYPES.includes(file.type as (typeof ALLOWED_IMAGE_TYPES)[number])) {
		return { valid: false, error: 'INVALID_TYPE' };
	}

	// Check file size
	if (file.size > maxSizeBytes) {
		return {
			valid: false,
			error: maxSizeBytes > MAX_FILE_SIZE_BYTES ? 'SCAN_FILE_TOO_LARGE' : 'FILE_TOO_LARGE'
		};
	}

	return { valid: true };
}

/**
 * Validate a ticket scan or ticket/2-shot photo file (allows up to 20 MB for smartphone photos)
 */
export function validateScanImageFile(file: File | null | undefined): FileValidationResult {
	return validateImageFile(file, MAX_SCAN_FILE_SIZE_BYTES);
}

export const validateTicketPhotoFile = validateScanImageFile;

/**
 * Validate base64 image string
 * Checks if it's a valid image data URL and validates approximate size
 */
export function validateBase64Image(
	base64: string,
	maxSizeBytes: number = MAX_FILE_SIZE_BYTES
): FileValidationResult {
	if (!base64) {
		return { valid: false, error: 'NO_FILE' };
	}

	// Check if it starts with valid image data URL prefix
	const validPrefixes = ['data:image/jpeg', 'data:image/png', 'data:image/webp'];

	const hasValidPrefix = validPrefixes.some((prefix) => base64.startsWith(prefix));
	if (!hasValidPrefix) {
		return { valid: false, error: 'INVALID_TYPE' };
	}

	// Approximate file size from base64 length
	// Base64 increases size by ~33%, so original ≈ base64.length * 0.75
	const approximateSize = base64.length * 0.75;
	if (approximateSize > maxSizeBytes) {
		return {
			valid: false,
			error: maxSizeBytes > MAX_FILE_SIZE_BYTES ? 'SCAN_FILE_TOO_LARGE' : 'FILE_TOO_LARGE'
		};
	}

	return { valid: true };
}

/**
 * Get human-readable error message for validation result
 */
export function getValidationErrorMessage(error: FileValidationResult['error']): string {
	switch (error) {
		case 'FILE_TOO_LARGE':
			return 'File is too large. Maximum 3MB allowed.';
		case 'SCAN_FILE_TOO_LARGE':
			return 'File is too large. Maximum 20MB allowed.';
		case 'INVALID_TYPE':
			return 'File format not supported. Please use JPEG, PNG, or WebP.';
		case 'NO_FILE':
			return 'No file selected.';
		default:
			return 'An error occurred while validating the file.';
	}
}

/**
 * Get i18n key for validation error
 * Returns the key to use with t() for localized messages
 */
export function getValidationErrorI18nKey(error: FileValidationResult['error']): string {
	switch (error) {
		case 'FILE_TOO_LARGE':
			return 'validation.alert.fileTooLarge';
		case 'SCAN_FILE_TOO_LARGE':
			return 'validation.alert.scanFileTooLarge';
		case 'INVALID_TYPE':
			return 'validation.alert.invalidType';
		case 'NO_FILE':
			return 'validation.alert.noFile';
		default:
			return 'validation.alert.noFile';
	}
}
