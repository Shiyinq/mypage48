"""
Image validation utilities for base64 encoded images.
Validates MIME types, magic bytes, image integrity (via Pillow), and dimensions
to ensure uploaded content is a real, non-manipulated image.
"""
import base64
from io import BytesIO
from typing import Optional, Tuple

from PIL import Image, ImageOps, UnidentifiedImageError

# Maximum file size in bytes (3 MB default for avatars/general uploads)
MAX_IMAGE_SIZE_BYTES = 3 * 1024 * 1024

# Maximum pixel count to prevent decompression bombs & OOM spikes (50 megapixels)
MAX_IMAGE_PIXELS = 50_000_000
MAX_IMAGE_DIMENSION = 12_000

# Configure Pillow's decompression bomb limit once at module load (thread-safe)
Image.MAX_IMAGE_PIXELS = MAX_IMAGE_PIXELS

# Allowed MIME types and their corresponding Pillow formats
ALLOWED_MIME_TYPES = frozenset(
    [
        "image/jpeg",
        "image/png",
        "image/webp",
    ]
)

MIME_TO_PIL_FORMAT = {
    "image/jpeg": "JPEG",
    "image/png": "PNG",
    "image/webp": "WEBP",
}

PIL_FORMAT_TO_MIME = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

# Valid data URL prefixes
VALID_DATA_URL_PREFIXES = (
    "data:image/jpeg;base64,",
    "data:image/jpg;base64,",
    "data:image/png;base64,",
    "data:image/webp;base64,",
)


class ImageValidationError(Exception):
    """Raised when image validation fails."""


class ImageTooLargeError(ImageValidationError):
    """Raised when image exceeds maximum size."""

    def __init__(self, size_bytes: int, max_size_bytes: int = MAX_IMAGE_SIZE_BYTES):
        self.size_bytes = size_bytes
        self.max_size_bytes = max_size_bytes
        super().__init__(
            f"Image size {size_bytes} bytes exceeds maximum "
            f"allowed {max_size_bytes} bytes"
        )


class InvalidImageTypeError(ImageValidationError):
    """Raised when image type is not allowed or mismatched."""

    def __init__(self, detected_type: Optional[str] = None):
        self.detected_type = detected_type
        msg = (
            f"Invalid image type: {detected_type}"
            if detected_type
            else "Invalid image type"
        )
        super().__init__(msg)


class InvalidBase64Error(ImageValidationError):
    """Raised when base64 string is malformed or image data is corrupted."""


def _extract_base64_data(data_url: str) -> Tuple[str, str]:
    """
    Extract the base64 data and MIME type from a data URL.

    Args:
        data_url: A data URL string (e.g., "data:image/png;base64,...")

    Returns:
        Tuple of (base64_data, mime_type)

    Raises:
        InvalidBase64Error: If the data URL format is invalid
    """
    if not data_url:
        raise InvalidBase64Error("Empty data URL")

    if not data_url.startswith("data:"):
        raise InvalidBase64Error("Invalid data URL: must start with 'data:'")

    comma_index = data_url.find(",")
    if comma_index == -1:
        raise InvalidBase64Error("Invalid data URL: missing base64 data separator")

    header = data_url[:comma_index]
    base64_data = data_url[comma_index + 1 :]

    if not base64_data:
        raise InvalidBase64Error("Empty base64 data")

    header_content = header[5:]
    parts = [p.strip().lower() for p in header_content.split(";")]
    if len(parts) < 2 or parts[-1] != "base64":
        raise InvalidBase64Error("Invalid data URL: missing ';base64' encoding marker")

    mime_type = parts[0]
    if not mime_type:
        raise InvalidBase64Error("Invalid data URL: missing MIME type")

    # Normalize jpg to jpeg
    if mime_type == "image/jpg":
        mime_type = "image/jpeg"

    return base64_data, mime_type


def _decode_base64(base64_data: str) -> bytes:
    """
    Decode base64 string to bytes strictly.

    Raises:
        InvalidBase64Error: If decoding fails
    """
    cleaned = "".join(base64_data.split())
    try:
        return base64.b64decode(cleaned, validate=True)
    except Exception as e:
        raise InvalidBase64Error(f"Failed to decode base64 data: {str(e)}")


def _detect_magic_mime(image_bytes: bytes) -> Optional[str]:
    """
    Detect image MIME type strictly from raw magic bytes.

    Args:
        image_bytes: Raw image bytes

    Returns:
        MIME type string ('image/jpeg', 'image/png', 'image/webp') or None
    """
    if len(image_bytes) >= 3 and image_bytes[:3] == b"\xff\xd8\xff":
        return "image/jpeg"

    if len(image_bytes) >= 8 and image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"

    if (
        len(image_bytes) >= 12
        and image_bytes[:4] == b"RIFF"
        and image_bytes[8:12] == b"WEBP"
    ):
        return "image/webp"

    return None


def _verify_image_integrity(image_bytes: bytes, expected_mime: str) -> None:
    """
    Fully verify image structure, dimensions, format consistency, and pixel decoding
    using Pillow to block spoofed, corrupted, truncated, or decompression-bomb files.
    """
    try:
        # Pass 1: Structural & header verification
        with Image.open(BytesIO(image_bytes)) as img:
            pil_format = (img.format or "").upper()
            actual_mime = PIL_FORMAT_TO_MIME.get(pil_format)
            if actual_mime is None or actual_mime not in ALLOWED_MIME_TYPES:
                raise InvalidImageTypeError(pil_format or None)

            if actual_mime != expected_mime:
                raise InvalidImageTypeError(actual_mime)

            width, height = img.size
            if (
                width <= 0
                or height <= 0
                or width > MAX_IMAGE_DIMENSION
                or height > MAX_IMAGE_DIMENSION
                or (width * height) > MAX_IMAGE_PIXELS
            ):
                raise InvalidBase64Error("Image dimensions exceed allowed limits")

            img.verify()

        # Pass 2: Full pixel decode to catch truncated/corrupted streams
        with Image.open(BytesIO(image_bytes)) as img:
            img.load()
    except (ImageValidationError,):
        raise
    except Image.DecompressionBombError:
        raise InvalidBase64Error("Image exceeds safe pixel decompression limits")
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as e:
        raise InvalidBase64Error(f"Corrupted or invalid image content: {str(e)}")


def validate_base64_image_with_mime(
    data_url: str, max_size_bytes: int = MAX_IMAGE_SIZE_BYTES
) -> Tuple[bytes, str]:
    """
    Validate a base64-encoded image and return (decoded_bytes, verified_mime_type).

    Validations performed:
    1. Strict data URL format and ';base64' marker
    2. Declared MIME type in allowed list (JPEG, PNG, WebP)
    3. Strict base64 decoding
    4. Decoded byte size within max_size_bytes
    5. Magic bytes match an allowed image format AND match the declared MIME type
    6. Full Pillow verification (format, dimensions, bomb guard, full decode)
    """
    base64_data, declared_mime = _extract_base64_data(data_url)

    if declared_mime not in ALLOWED_MIME_TYPES:
        raise InvalidImageTypeError(declared_mime)

    image_bytes = _decode_base64(base64_data)

    if len(image_bytes) > max_size_bytes:
        raise ImageTooLargeError(len(image_bytes), max_size_bytes)

    magic_mime = _detect_magic_mime(image_bytes)
    if magic_mime is None or magic_mime not in ALLOWED_MIME_TYPES:
        raise InvalidImageTypeError(magic_mime)

    if magic_mime != declared_mime:
        raise InvalidImageTypeError(magic_mime)

    _verify_image_integrity(image_bytes, declared_mime)

    return image_bytes, declared_mime


def validate_base64_image(
    data_url: str, max_size_bytes: int = MAX_IMAGE_SIZE_BYTES
) -> bytes:
    """
    Validate a base64-encoded image and return the decoded bytes.
    """
    image_bytes, _ = validate_base64_image_with_mime(
        data_url, max_size_bytes=max_size_bytes
    )
    return image_bytes


def sanitize_image_bytes(
    image_bytes: bytes,
    mime_type: str,
    max_dimension: int = 4096,
    jpeg_quality: int = 92,
) -> Tuple[bytes, str]:
    """
    Re-encode validated image bytes via Pillow to strip EXIF metadata, hidden
    trailing polyglot payloads, and normalize orientation while preserving high
    clarity for OCR/vision analysis.
    """
    try:
        with Image.open(BytesIO(image_bytes)) as img:
            img = ImageOps.exif_transpose(img)
            if max(img.width, img.height) > max_dimension:
                img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)

            output = BytesIO()
            if mime_type == "image/png":
                mode = "RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB"
                img = img.convert(mode)
                img.save(output, format="PNG", optimize=True)
                return output.getvalue(), "image/png"

            if mime_type == "image/webp":
                mode = "RGBA" if img.mode in ("RGBA", "LA", "P") else "RGB"
                img = img.convert(mode)
                img.save(output, format="WEBP", quality=jpeg_quality)
                return output.getvalue(), "image/webp"

            img = img.convert("RGB")
            img.save(output, format="JPEG", quality=jpeg_quality, optimize=True)
            return output.getvalue(), "image/jpeg"
    except Exception as e:
        raise InvalidBase64Error(f"Failed to sanitize image: {str(e)}")


def is_valid_base64_image(
    data_url: str, max_size_bytes: int = MAX_IMAGE_SIZE_BYTES
) -> bool:
    """
    Check if a data URL contains a valid image.
    """
    try:
        validate_base64_image(data_url, max_size_bytes=max_size_bytes)
        return True
    except ImageValidationError:
        return False
