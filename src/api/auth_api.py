import logging
import os
import re
from hashlib import sha256
from secrets import token_urlsafe
from dataclasses import dataclass
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from supabase import Client, create_client
from supabase_auth.errors import AuthApiError
from src.api.db_api import get_public_client

load_dotenv()

logger = logging.getLogger(__name__)
bearer = HTTPBearer(auto_error=False)
guest_cookie = "aichat_guest"


@dataclass(frozen=True)
class Session:
    client: Client
    user_id: str


def unauthorized():
    return HTTPException(401, "유효한 로그인 토큰이 필요합니다.", headers={"WWW-Authenticate": "Bearer"})


def verify_user(credentials: HTTPAuthorizationCredentials):
    client = create_auth_client()
    try:
        result = client.auth.get_user(credentials.credentials)
        if result is None or result.user is None:
            raise unauthorized()
    except HTTPException:
        raise
    except AuthApiError as exc:
        if exc.status in (400, 401, 403, 404, 422):
            raise unauthorized() from None
        raise unavailable(exc) from None
    except Exception as exc:
        raise unavailable(exc) from None

    return str(result.user.id)


def require_shop_admin(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    if credentials is None:
        raise unauthorized()
    admin_ids = set(os.getenv("SHOP_ADMIN_USER_IDS", "").replace(",", " ").split())
    if not admin_ids or verify_user(credentials) not in admin_ids:
        raise HTTPException(403, "쇼핑몰 관리자 권한이 필요합니다.")


def get_chat_session(
    request: Request,
    response: Response,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    response.headers["Cache-Control"] = "no-store"
    if credentials is not None:
        user_id = verify_user(credentials)
        return Session(get_public_client(), f"account:{user_id}")

    client = get_public_client()
    token = request.cookies.get(guest_cookie, "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{43}", token):
        token = token_urlsafe(32)
        response.set_cookie(
            guest_cookie, token, max_age=30 * 24 * 60 * 60, path="/aichat",
            httponly=True, secure=request.url.scheme == "https", samesite="strict",
        )
    user_id = "guest:" + sha256(token.encode("ascii")).hexdigest()
    return Session(client, user_id)


def create_auth_client():
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
    if not url or not key:
        raise HTTPException(503, "인증 서버 설정을 확인하세요.")
    try:
        return create_client(url, key)
    except Exception as exc:
        raise unavailable(exc) from None


def unavailable(exc):
    logger.warning("Supabase Auth failed: %s", type(exc).__name__)
    return HTTPException(503, "인증 서버에 연결할 수 없습니다.")


ChatSession = Annotated[Session, Depends(get_chat_session)]
