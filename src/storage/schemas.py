from typing import List, Literal, Optional

from pydantic import BaseModel, Field

ImageCategory = Literal[
    "ticket", "twoshot", "avatar", "journal", "member", "setlist", "page48", "banner"
]

MAX_BATCH_IMAGE_UPLOADS = 20


class ImageUploadRequest(BaseModel):
    image: str  # base64 encoded
    category: ImageCategory
    slug: Optional[str] = None


class ImageUploadResponse(BaseModel):
    filename: str
    url: str
    url_medium: Optional[str] = None
    url_small: Optional[str] = None
    blurHash: Optional[str] = None


class BatchImageUploadRequest(BaseModel):
    items: List[ImageUploadRequest] = Field(
        ..., min_length=1, max_length=MAX_BATCH_IMAGE_UPLOADS
    )


class BatchImageUploadResponse(BaseModel):
    results: List[ImageUploadResponse]


class PresignedUrlResponse(BaseModel):
    url: str
    expires_in: int


class BatchPresignedUrlRequest(BaseModel):
    filenames: list[str]


class BatchPresignedUrlResponse(BaseModel):
    urls: dict[str, str]  # filename -> presigned_url
    expires_in: int
