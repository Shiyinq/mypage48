import typing

from fastapi import BackgroundTasks, Depends, Request
from fastapi.security import OAuth2PasswordBearer
from fastapi_sso.sso.github import GithubSSO
from fastapi_sso.sso.google import GoogleSSO

from src.achievements.service import AchievementsService
from src.admin.repository import AdminRepository
from src.admin.service import AdminService
from src.api_keys.repository import ApiKeyRepository
from src.api_keys.service import ApiKeyService
from src.auth.csrf_service import CSRFService
from src.auth.email_service import EmailService
from src.auth.http_exceptions import InvalidCSRFToken, InvalidJWTToken
from src.auth.repository import AuthRepository
from src.auth.schemas import UserCurrent
from src.auth.security_service import SecurityService
from src.auth.service import AuthService
from src.concerts.repository import ConcertsRepository
from src.concerts.service import ConcertsService
from src.config import Settings, config
from src.dashboard.service import DashboardService
from src.database import database_instance
from src.events.repository import EventsRepository
from src.events.service import EventsService
from src.export.repository import ExportRepository
from src.export.service import ExportService
from src.feedback.repository import FeedbackRepository
from src.feedback.service import FeedbackService
from src.health.repository import HealthRepository
from src.health.service import HealthService
from src.http_exceptions import AdminRequired
from src.infrastructure import AsyncBackgroundRunner
from src.link_resolver.repository import LinkResolverRepository
from src.link_resolver.service import LinkResolverService
from src.live.service import LiveService
from src.live_history.repository import LiveHistoryRepository
from src.live_history.service import LiveHistoryService
from src.llm.repository import LLMRepository
from src.llm.service import LLMService
from src.logging_config import create_logger
from src.members.repository import MemberRepository
from src.members.service import MemberService
from src.memories.repository import MemoriesRepository
from src.memories.service import MemoriesService
from src.news.repository import NewsRepository
from src.news.service import NewsService
from src.page48.constants import ban_is_active
from src.page48.http_exceptions import AccountBanned
from src.page48.repository import Page48Repository
from src.page48.service import Page48Service
from src.replay.repository import ReplayRepository
from src.replay.service import ReplayService
from src.setlists.repository import SetlistsRepository
from src.setlists.service import SetlistsService
from src.sorter.repository import SortersRepository
from src.sorter.service import SortersService
from src.storage.repository import StorageRepository
from src.storage.service import StorageService
from src.tickets.repository import TicketsRepository
from src.tickets.service import TicketsService
from src.users.repository import UserRepository
from src.users.service import UserService
from src.users.wrapped_service import WrappedService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/signin")
logger = create_logger("dependencies", __name__)


def get_db():
    return database_instance.database


def get_settings() -> Settings:
    return config


def get_email_service(config: Settings = Depends(get_settings)) -> EmailService:
    background_runner = AsyncBackgroundRunner()
    return EmailService(config, background_runner)


def get_storage_repository(
    config: Settings = Depends(get_settings),
) -> StorageRepository:
    return StorageRepository(config)


def get_storage_service(
    repo: StorageRepository = Depends(get_storage_repository),
    config: Settings = Depends(get_settings),
) -> StorageService:
    return StorageService(repo, config)


# Shared so the in-memory resolution cache survives across requests.
_link_resolver_repository = LinkResolverRepository()


def get_link_resolver_service() -> LinkResolverService:
    return LinkResolverService(_link_resolver_repository)


def get_api_key_repository(db=Depends(get_db)) -> ApiKeyRepository:
    return ApiKeyRepository(db)


def get_api_key_service(
    repo: ApiKeyRepository = Depends(get_api_key_repository),
    config: Settings = Depends(get_settings),
) -> ApiKeyService:
    background_runner = AsyncBackgroundRunner()
    return ApiKeyService(repo, background_runner, config)


def get_user_repository(db=Depends(get_db)) -> UserRepository:
    return UserRepository(db)


def get_auth_repository(db=Depends(get_db)) -> AuthRepository:
    return AuthRepository(db)


def get_security_service(
    auth_repo: AuthRepository = Depends(get_auth_repository),
    user_repo: UserRepository = Depends(get_user_repository),
    email_service: EmailService = Depends(get_email_service),
    config: Settings = Depends(get_settings),
) -> SecurityService:
    background_runner = AsyncBackgroundRunner()
    return SecurityService(
        auth_repo, user_repo, email_service, background_runner, config
    )


def get_auth_service(
    auth_repo: AuthRepository = Depends(get_auth_repository),
    user_repo: UserRepository = Depends(get_user_repository),
    security_service: SecurityService = Depends(get_security_service),
    email_service: EmailService = Depends(get_email_service),
    config: Settings = Depends(get_settings),
) -> AuthService:
    return AuthService(auth_repo, user_repo, security_service, email_service, config)


async def get_current_user(
    background_tasks: BackgroundTasks,
    token: str = Depends(oauth2_scheme),
    api_key_service: ApiKeyService = Depends(get_api_key_service),
    auth_service: AuthService = Depends(get_auth_service),
    user_repo: UserRepository = Depends(get_user_repository),
    config: Settings = Depends(get_settings),
):
    if token.startswith(config.api_key_prefix):
        try:
            user = await api_key_service.validate_api_key(token)
            if background_tasks:
                background_tasks.add_task(user_repo.update_last_active, user["userId"])
            return UserCurrent(**user)
        except Exception as e:
            logger.warning(f"API Key validation failed: {str(e)}")
            raise InvalidJWTToken()  # Re-raise as 401 for consistency

    token_data = auth_service.verify_access_token(token)
    user = await auth_service.get_user(username_or_email=token_data.username)
    if user is None:
        logger.warning("User not found for provided token")
        raise InvalidJWTToken()

    if background_tasks:
        background_tasks.add_task(user_repo.update_last_active, user.userId)

    return UserCurrent(**user.model_dump())


async def get_current_user_optional(
    background_tasks: BackgroundTasks,
    request: Request,
    api_key_service: ApiKeyService = Depends(get_api_key_service),
    auth_service: AuthService = Depends(get_auth_service),
    user_repo: UserRepository = Depends(get_user_repository),
    config: Settings = Depends(get_settings),
) -> typing.Optional[UserCurrent]:
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ")[1]

    try:
        if token.startswith(config.api_key_prefix):
            user = await api_key_service.validate_api_key(token)
            if background_tasks:
                background_tasks.add_task(user_repo.update_last_active, user["userId"])
            return UserCurrent(**user)

        token_data = auth_service.verify_access_token(token)
        user = await auth_service.get_user(username_or_email=token_data.username)
        if user is None:
            raise InvalidJWTToken()

        if background_tasks:
            background_tasks.add_task(user_repo.update_last_active, user.userId)

        return UserCurrent(**user.model_dump())
    except Exception as e:
        logger.warning(f"Optional auth failed: {e}")
        raise InvalidJWTToken()


async def require_active_account(
    request: Request,
    current_user: typing.Optional[UserCurrent] = Depends(get_current_user_optional),
) -> None:
    """Reject mutating Page48 requests from a banned account.

    Attached at the Page48 router, so a banned user stays read-only: reads pass
    (they can still browse), writes are refused. Admins are never banned, so the
    admin routes on the same router are unaffected.
    """
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    # Admin routes carry their own guard (`require_admin`), which answers a
    # non-admin with 404 (the endpoint is hidden). Let that run instead, so a
    # banned non-admin still gets the same 404 there rather than this 403.
    if "/admin/" in request.url.path:
        return
    if current_user and ban_is_active(
        current_user.page48Banned, current_user.page48BannedUntil
    ):
        raise AccountBanned()


def require_csrf_protection(request: Request, config: Settings = Depends(get_settings)):
    if request.method == "OPTIONS":
        return True

    if request.headers.get("authorization") and request.headers.get(
        "authorization"
    ).startswith(f"Bearer {config.api_key_prefix}"):
        return True

    if config.is_env_dev:
        referer = request.headers.get("referer", "")
        sec_fetch_site = request.headers.get("sec-fetch-site", "")
        if (
            referer.startswith("http://localhost:8000/docs")
            or referer.startswith("http://localhost:8000/redoc")
            or referer.startswith("http://localhost:8080/docs")
            or referer.startswith("http://localhost:8080/redoc")
        ) and sec_fetch_site == "same-origin":
            return True

        user_agent = request.headers.get("user-agent", "").lower()
        if "postman" in user_agent:
            return True

    header_token = request.headers.get(CSRFService.CSRF_TOKEN_HEADER)
    cookie_token = request.cookies.get(CSRFService.CSRF_TOKEN_COOKIE)

    if not CSRFService.validate_csrf_token_string(header_token, cookie_token):
        raise InvalidCSRFToken()
    return True


def get_google_sso(config: Settings = Depends(get_settings)) -> GoogleSSO:
    return GoogleSSO(
        client_id=config.google_client_id,
        client_secret=config.google_client_secret,
        redirect_uri=config.google_redirect_uri,
        allow_insecure_http=config.is_env_dev,
    )


def get_github_sso(config: Settings = Depends(get_settings)) -> GithubSSO:
    return GithubSSO(
        client_id=config.github_client_id,
        client_secret=config.github_client_secret,
        redirect_uri=config.github_redirect_uri,
        allow_insecure_http=config.is_env_dev,
    )


async def require_admin(
    background_tasks: BackgroundTasks,
    request: Request,
    api_key_service: ApiKeyService = Depends(get_api_key_service),
    auth_service: AuthService = Depends(get_auth_service),
    user_repo: UserRepository = Depends(get_user_repository),
    config: Settings = Depends(get_settings),
) -> UserCurrent:
    """Dependency that requires the current user to be an admin."""
    current_user = None
    try:
        current_user = await get_current_user_optional(
            background_tasks=background_tasks,
            request=request,
            api_key_service=api_key_service,
            auth_service=auth_service,
            user_repo=user_repo,
            config=config,
        )
    except Exception:
        pass

    if not current_user or not current_user.isAdmin:
        raise AdminRequired()
    return current_user


def get_llm_repository(db=Depends(get_db)) -> LLMRepository:
    return LLMRepository(db)


def get_llm_service(
    repo: LLMRepository = Depends(get_llm_repository),
    config: Settings = Depends(get_settings),
) -> LLMService:
    return LLMService(repo, config)


def get_events_repository(db=Depends(get_db)) -> EventsRepository:
    return EventsRepository(db)


def get_tickets_repository(db=Depends(get_db)) -> TicketsRepository:
    return TicketsRepository(db)


def get_tickets_service(
    repo: TicketsRepository = Depends(get_tickets_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
) -> TicketsService:
    return TicketsService(repo, config, storage_service)


def get_member_repository(db=Depends(get_db)) -> MemberRepository:
    return MemberRepository(db)


def get_member_service(
    repo: MemberRepository = Depends(get_member_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
) -> MemberService:
    return MemberService(repo, config, storage_service)


def get_events_service(
    repo: EventsRepository = Depends(get_events_repository),
    config: Settings = Depends(get_settings),
    member_service: MemberService = Depends(get_member_service),
    storage_service: StorageService = Depends(get_storage_service),
) -> EventsService:
    background_runner = AsyncBackgroundRunner()
    return EventsService(
        repo, background_runner, config, member_service, storage_service
    )


def get_achievements_service(
    tickets_service: TicketsService = Depends(get_tickets_service),
    config: Settings = Depends(get_settings),
) -> AchievementsService:
    return AchievementsService(tickets_service, config)


def get_live_history_repository(db=Depends(get_db)) -> LiveHistoryRepository:
    return LiveHistoryRepository(db)


def get_live_history_service(
    repo: LiveHistoryRepository = Depends(get_live_history_repository),
    storage_service: StorageService = Depends(get_storage_service),
) -> LiveHistoryService:
    return LiveHistoryService(repo, storage_service)


def get_user_service(
    repo: UserRepository = Depends(get_user_repository),
    security_service: SecurityService = Depends(get_security_service),
    email_service: EmailService = Depends(get_email_service),
    config: Settings = Depends(get_settings),
    tickets_service: TicketsService = Depends(get_tickets_service),
    member_service: MemberService = Depends(get_member_service),
    achievements_service: AchievementsService = Depends(get_achievements_service),
    events_service: EventsService = Depends(get_events_service),
    storage_service: StorageService = Depends(get_storage_service),
    live_history_repo: LiveHistoryRepository = Depends(get_live_history_repository),
) -> UserService:
    return UserService(
        repo,
        security_service,
        email_service,
        config,
        tickets_service,
        member_service,
        achievements_service,
        events_service,
        storage_service,
        live_history_repo,
    )


def get_memories_repository(db=Depends(get_db)) -> MemoriesRepository:
    return MemoriesRepository(db)


def get_memories_service(
    repo: MemoriesRepository = Depends(get_memories_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
    tickets_repo: TicketsRepository = Depends(get_tickets_repository),
) -> MemoriesService:
    return MemoriesService(repo, config, storage_service, tickets_repo)


def get_setlists_repository(db=Depends(get_db)) -> SetlistsRepository:
    return SetlistsRepository(db)


def get_wrapped_service(
    user_repo: UserRepository = Depends(get_user_repository),
    tickets_service: TicketsService = Depends(get_tickets_service),
    events_repo: EventsRepository = Depends(get_events_repository),
    member_service: MemberService = Depends(get_member_service),
    achievements_service: AchievementsService = Depends(get_achievements_service),
    storage_service: StorageService = Depends(get_storage_service),
) -> WrappedService:
    return WrappedService(
        user_repo,
        tickets_service,
        events_repo,
        member_service,
        achievements_service,
        storage_service,
    )


def get_setlists_service(
    repo: SetlistsRepository = Depends(get_setlists_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
) -> SetlistsService:
    return SetlistsService(repo, config, storage_service)


def get_dashboard_service(
    tickets_repo: TicketsRepository = Depends(get_tickets_repository),
    setlists_repo: SetlistsRepository = Depends(get_setlists_repository),
    events_repo: EventsRepository = Depends(get_events_repository),
    config: Settings = Depends(get_settings),
) -> DashboardService:
    return DashboardService(tickets_repo, setlists_repo, events_repo, config)


def get_health_repository(db=Depends(get_db)) -> HealthRepository:
    return HealthRepository(db)


def get_health_service(
    storage_repo: StorageRepository = Depends(get_storage_repository),
    health_repo: HealthRepository = Depends(get_health_repository),
) -> HealthService:
    return HealthService(database_instance, storage_repo, health_repo)


def get_export_repository(db=Depends(get_db)) -> ExportRepository:
    return ExportRepository(db)


def get_export_service(
    export_repo: ExportRepository = Depends(get_export_repository),
    tickets_repo: TicketsRepository = Depends(get_tickets_repository),
    memories_repo: MemoriesRepository = Depends(get_memories_repository),
    storage_repo: StorageRepository = Depends(get_storage_repository),
    user_repo: UserRepository = Depends(get_user_repository),
    member_repo: MemberRepository = Depends(get_member_repository),
    config: Settings = Depends(get_settings),
) -> ExportService:
    background_runner = AsyncBackgroundRunner()
    return ExportService(
        export_repo,
        tickets_repo,
        memories_repo,
        storage_repo,
        user_repo,
        member_repo,
        background_runner,
        config,
    )


def get_feedback_repository(db=Depends(get_db)) -> FeedbackRepository:
    return FeedbackRepository(db)


def get_feedback_service(
    repo: FeedbackRepository = Depends(get_feedback_repository),
    email_service: EmailService = Depends(get_email_service),
) -> FeedbackService:
    return FeedbackService(repo, email_service)


def get_news_repository(db=Depends(get_db)) -> NewsRepository:
    return NewsRepository(db)


def get_news_service(
    repo: NewsRepository = Depends(get_news_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
) -> NewsService:
    return NewsService(repo, config, storage_service)


def get_admin_repository(db=Depends(get_db)) -> AdminRepository:
    return AdminRepository(db)


def get_admin_service(
    repo: AdminRepository = Depends(get_admin_repository),
) -> AdminService:
    return AdminService(repo)


def get_live_service(
    member_repo: MemberRepository = Depends(get_member_repository),
    admin_service: AdminService = Depends(get_admin_service),
    config: Settings = Depends(get_settings),
) -> LiveService:
    return LiveService(member_repo, admin_service, config)


def get_page48_repository(db=Depends(get_db)) -> Page48Repository:
    return Page48Repository(db)


def get_page48_service(
    repo: Page48Repository = Depends(get_page48_repository),
    config: Settings = Depends(get_settings),
    storage_service: StorageService = Depends(get_storage_service),
    user_repo: UserRepository = Depends(get_user_repository),
) -> Page48Service:
    background_runner = AsyncBackgroundRunner()
    return Page48Service(repo, background_runner, config, storage_service, user_repo)


def get_sorters_repository(db=Depends(get_db)) -> SortersRepository:
    return SortersRepository(db)


def get_sorters_service(
    repo: SortersRepository = Depends(get_sorters_repository),
    config: Settings = Depends(get_settings),
) -> SortersService:
    return SortersService(repo, config)


def get_replay_repository(db=Depends(get_db)) -> ReplayRepository:
    return ReplayRepository(db)


def get_replay_service(
    repo: ReplayRepository = Depends(get_replay_repository),
    storage_repo: StorageRepository = Depends(get_storage_repository),
    live_history_repo: LiveHistoryRepository = Depends(get_live_history_repository),
    config: Settings = Depends(get_settings),
) -> ReplayService:
    return ReplayService(repo, storage_repo, live_history_repo, config)


def get_concerts_repository(db=Depends(get_db)) -> ConcertsRepository:
    return ConcertsRepository(db)


def get_concerts_service(
    repo: ConcertsRepository = Depends(get_concerts_repository),
    config: Settings = Depends(get_settings),
) -> ConcertsService:
    background_runner = AsyncBackgroundRunner()
    return ConcertsService(repo, background_runner, config)
