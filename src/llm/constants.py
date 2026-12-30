MAX_TICKETS_PER_SCAN = 100
MAX_SCAN_IMAGE_SIZE_BYTES = 20 * 1024 * 1024  # 20 MB


class Info:
    IMAGE_ANALYZED = "Image analyzed successfully."


class ErrorCode:
    ANALYSIS_FAILED = "Failed to analyze image."
    INVALID_IMAGE = "Invalid image format."
    IMAGE_TOO_LARGE = "Image is too large. Maximum 20MB allowed."
    INVALID_IMAGE_TYPE = "Invalid image type. Only JPEG, PNG, and WebP are allowed."


class DomainErrorCode:
    ANALYSIS_FAILED = "Failed to analyze image."
    IMAGE_TOO_LARGE = "Image is too large"
    INVALID_IMAGE_TYPE = "Invalid image type"
    INVALID_IMAGE = "Invalid image data"
