from datetime import datetime
from typing import Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from src.achievements.schemas import RankInfo
from src.auth.schemas import OshiResponse
from src.users.constants import ErrorCode, Info
from src.utils import cleanse_image_url, validate_image_path, validate_password_strength

PublicProfileStyle = Literal["default", "diary", "magazine", "receipt", "idol"]


class UserCreateRequest(BaseModel):
    """
    Request schema for user registration.
    Only contains fields that users are allowed to input.
    This prevents Mass Assignment attacks.
    """

    fullName: str = Field(max_length=100)
    username: str = Field(max_length=50)
    email: EmailStr
    password: str
    confirmPassword: str

    @model_validator(mode="after")
    def verify_password_match(self):
        if self.password != self.confirmPassword:
            raise ValueError(ErrorCode.PASSWORD_MISMATCH)

        if not validate_password_strength(self.password):
            raise ValueError(ErrorCode.PASSWORD_RULES)

        return self

    class Config:
        json_schema_extra = {
            "example": {
                "fullName": "John Doe",
                "username": "johndoe",
                "email": "user@example.com",
                "password": "SecurePass123!",
                "confirmPassword": "SecurePass123!",
            }
        }


class ProviderUserCreateRequest(BaseModel):
    """
    Request schema for OAuth provider user creation.
    Only contains fields from OAuth provider response.
    """

    profilePicture: Optional[str] = Field(default=None)
    name: str = Field(max_length=100)
    username: str = Field(max_length=50)
    email: EmailStr
    provider: str

    @field_validator("profilePicture")
    @classmethod
    def validate_profile_picture(cls, v: Optional[str]) -> Optional[str]:
        return cleanse_image_url(v)


class UserInDB(BaseModel):
    """
    Schema for user data stored in database.
    All sensitive fields are set by the service layer, not from user input.
    """

    userId: str = Field(default_factory=lambda: str(uuid4()))
    profilePicture: Optional[str] = Field(default=None)
    blurHash: Optional[str] = Field(default=None)
    bannerPicture: Optional[str] = Field(default=None)
    bannerBlurHash: Optional[str] = Field(default=None)
    name: str = Field(max_length=100)  # Stores fullName or OAuth name
    memberId: Optional[str] = Field(
        max_length=20, default=None
    )  # Optional for OAuth users
    oshiIds: list[str] = Field(default_factory=list)
    username: str = Field(max_length=50)
    email: EmailStr
    ofcStatus: str = Field(default="Active")
    bio: Optional[str] = Field(default=None, max_length=300)
    password: Optional[str] = Field(default=None)
    provider: Optional[str] = Field(default=None)
    createdAt: datetime = Field(default_factory=datetime.now)
    updatedAt: datetime = Field(default_factory=datetime.now)
    isEmailVerified: bool = Field(default=False)
    isPublic: bool = Field(default=False)
    # Page48-only account badge: "official_account" or "page48_admin".
    # None means a regular account with no check mark.
    page48AccountType: Optional[str] = Field(default=None)
    publicYear: Optional[int] = Field(default=-1)  # -1 = This Year, None = All Years
    publicStyle: PublicProfileStyle = Field(default="default")
    failedLoginAttempts: int = Field(default=0)
    isAccountLocked: bool = Field(default=False)
    accountLockedUntil: Optional[datetime] = Field(default=None)
    lastActiveAt: Optional[datetime] = Field(default=None)
    # Page48-only ban flags; unrelated to the MyPage48 login lockout.
    page48Banned: bool = Field(default=False)
    page48BannedUntil: Optional[datetime] = Field(default=None)
    page48BanReason: Optional[str] = Field(default=None)
    page48BannedBy: Optional[str] = Field(default=None)
    page48BannedAt: Optional[datetime] = Field(default=None)

    @field_validator("publicStyle", mode="before")
    @classmethod
    def default_public_style(cls, v):
        return v or "default"


class UserCreateResponse(BaseModel):
    detail: str


class UserCreatedWithEmail(UserCreateResponse):
    detail: str = Info.USER_CREATED_WITH_EMAIL


class UserCreated(UserCreateResponse):
    detail: str = Info.USER_CREATED


class PublicUserResponse(BaseModel):
    name: str
    username: str
    bio: Optional[str] = None
    profilePicture: Optional[str] = None
    profilePicture_medium: Optional[str] = None
    profilePicture_small: Optional[str] = None
    blurHash: Optional[str] = None
    oshis: list[OshiResponse] = []
    createdAt: datetime
    lastActiveAt: Optional[datetime] = None
    publicYear: Optional[int] = None
    publicStyle: PublicProfileStyle = "default"
    isPublic: bool = True
    isOwner: bool = False
    wrapped: Optional["WrappedStats"] = None


class WrappedMemberStat(BaseModel):
    id: str
    name: str
    nickname: Optional[str] = None
    generation: Optional[str] = None
    memberType: Optional[str] = None
    count: int
    percentageOfShows: float = 0.0
    isOshi: bool = False
    imageUrl: Optional[str] = None
    imageUrl_medium: Optional[str] = None
    imageUrl_small: Optional[str] = None
    blurHash: Optional[str] = None


class WrappedTeamStat(BaseModel):
    team: str
    count: int
    percentageOfShows: float = 0.0


class WrappedOshiStat(BaseModel):
    id: str
    name: str
    nickname: Optional[str] = None
    generation: Optional[str] = None
    memberType: Optional[str] = None
    profilePicture: Optional[str] = None
    profilePicture_medium: Optional[str] = None
    profilePicture_small: Optional[str] = None
    blurHash: Optional[str] = None
    theaterMeetings: int = 0
    twoShotCount: int = 0


class WrappedTwoShotStat(BaseModel):
    name: str
    count: int
    imageUrl: Optional[str] = None
    imageUrl_medium: Optional[str] = None
    imageUrl_small: Optional[str] = None
    blurHash: Optional[str] = None


class WrappedTwoShotBreakdown(BaseModel):
    roulette: int = 0
    birthday: int = 0
    graduate: int = 0
    chekicha: int = 0


class WrappedShowHighlight(BaseModel):
    title: str
    date: str
    time: Optional[str] = None
    seat: Optional[str] = None


class WrappedPeakMonth(BaseModel):
    monthIndex: int  # 1-12
    count: int


class WrappedFavoriteDay(BaseModel):
    day: str  # Monday..Sunday
    count: int


class WrappedStats(BaseModel):
    totalShows: int = 0
    estimatedHours: int = 0
    totalTwoShots: int = 0
    topRow: Optional[str] = None
    topRowCount: int = 0
    topSeat: Optional[str] = None
    topSeatCount: int = 0
    topShow: Optional[str] = None
    topShowCount: int = 0
    rowCounts: dict[str, int] = Field(default_factory=dict)
    seatCounts: dict[str, int] = Field(default_factory=dict)
    showCounts: dict[str, int] = Field(default_factory=dict)
    heatmapData: dict[str, int] = Field(default_factory=dict)
    matchedShowsCount: int = 0
    matchedTeamShowsCount: int = 0
    uniqueMembersMet: int = 0
    totalActiveMembers: int = 0
    twoShotBreakdown: WrappedTwoShotBreakdown = Field(
        default_factory=WrappedTwoShotBreakdown
    )
    topMembersMet: list[WrappedMemberStat] = Field(default_factory=list)
    topTeams: list[WrappedTeamStat] = Field(default_factory=list)
    oshiSpotlight: list[WrappedOshiStat] = Field(default_factory=list)
    topTwoShots: list[WrappedTwoShotStat] = Field(default_factory=list)
    monthlyCounts: list[int] = Field(default_factory=lambda: [0] * 12)
    peakMonth: Optional[WrappedPeakMonth] = None
    favoriteDay: Optional[WrappedFavoriteDay] = None
    firstShow: Optional[WrappedShowHighlight] = None
    lastShow: Optional[WrappedShowHighlight] = None
    unlockedAchievements: int = 0
    totalAchievements: int = 0


PublicUserResponse.model_rebuild()


class UpdateProfilePictureRequest(BaseModel):
    profilePicture: str = Field(max_length=100)
    blurHash: Optional[str] = Field(default=None, max_length=100)

    @field_validator("profilePicture")
    @classmethod
    def validate_profile_picture(cls, v: str) -> str:
        return validate_image_path(v, "avatar/", "Profile picture")


class UpdateBannerRequest(BaseModel):
    bannerPicture: str = Field(max_length=100)
    blurHash: Optional[str] = Field(default=None, max_length=100)

    @field_validator("bannerPicture")
    @classmethod
    def validate_banner_picture(cls, v: str) -> str:
        return validate_image_path(v, "banner/", "Banner")


class BatchAddOshiRequest(BaseModel):
    oshiIds: list[str]

    @field_validator("oshiIds", mode="before")
    @classmethod
    def allow_int_oshi_ids(cls, v):
        if v is None:
            return None
        return [str(x) for x in v]


class RemoveOshiRequest(BaseModel):
    oshiId: str

    @field_validator("oshiId", mode="before")
    @classmethod
    def allow_int_oshi_id(cls, v):
        if v is None:
            return None
        return str(v)


class UpdatePublicStatusRequest(BaseModel):
    isPublic: bool
    publicYear: Optional[int] = None  # None means "All Time"


class UpdateProfileRequest(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    username: Optional[str] = Field(None, max_length=50)
    email: Optional[EmailStr] = None
    bio: Optional[str] = Field(None, max_length=300)
    publicStyle: Optional[PublicProfileStyle] = None


class MessageResponse(BaseModel):
    detail: str


class ProfileStats(BaseModel):
    """Quick stats for profile page."""

    totalShows: int
    totalAchievements: int
    totalTwoShots: int = 0
    totalLiveWatched: int = 0
    oshiMeetings: int = 0


class ProfileRecentActivity(BaseModel):
    """Recent activity entry for profile page."""

    ticketId: str
    title: str
    date: str
    section: str
    number: str
    hasTwoShot: bool
    twoShotMember: Optional[str] = None


class OshiTwoShotCounts(BaseModel):
    """2-shot counts with user's oshi."""

    roulette: int = 0
    birthday: int = 0
    graduate: int = 0
    chekicha: int = 0


class ProfileFullResponse(BaseModel):
    """Complete profile response with all sections."""

    profile: dict  # UserCurrent as dict to avoid circular import
    oshis: list[OshiResponse] = []
    rank: RankInfo
    stats: ProfileStats
    oshiTwoShots: OshiTwoShotCounts
    oshiTwoShotsList: list[OshiTwoShotCounts] = []
    oshiMeetingsList: list[int] = []
    recentActivity: list[ProfileRecentActivity]


# Admin User List Schemas
class UserListItem(BaseModel):
    """User item for admin list view."""

    userId: str
    name: str
    username: str
    profilePicture: Optional[str] = None
    profilePicture_medium: Optional[str] = None
    profilePicture_small: Optional[str] = None
    blurHash: Optional[str] = None
    isAdmin: bool = False
    isEmailVerified: bool = False
    isAccountLocked: bool = False
    createdAt: datetime
    lastActiveAt: Optional[datetime] = None


class UserPaginationMeta(BaseModel):
    """Pagination metadata for user list."""

    current_page: int
    last_page: int
    total_data: int
    per_page: int
    next_page: Optional[int] = None


class UserListResponse(BaseModel):
    """Paginated user list response for admin."""

    data: list[UserListItem]
    meta: UserPaginationMeta
