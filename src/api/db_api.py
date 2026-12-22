import logging
import os
from datetime import datetime, timedelta, timezone

from dotenv import load_dotenv
from fastapi import HTTPException
from httpx import RequestError
from postgrest.exceptions import APIError
from supabase import create_client

load_dotenv()

logger = logging.getLogger(__name__)


def get_client():
    """Create the server-only database client."""
    url = os.getenv("SUPABASE_URL", "").strip()
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
    if not url or not key:
        raise RuntimeError("Supabase URL과 서버용 키를 설정하세요.")
    return create_client(url, key)


def get_public_client():
    try:
        return get_client()
    except Exception as exc:
        logger.warning("Database client setup failed: %s", type(exc).__name__)
        raise HTTPException(503, "데이터베이스 연결 설정을 확인하세요.") from None


def execute_query(query):
    try:
        return query.execute().data
    except APIError as exc:
        logger.warning("Database query failed: %s", exc.code)
        if exc.code == "23505":
            raise HTTPException(409, "이미 존재하는 데이터입니다.") from None
        raise HTTPException(503, "데이터베이스 요청에 실패했습니다.") from None
    except RequestError as exc:
        logger.warning("Database connection failed: %s", type(exc).__name__)
        raise HTTPException(503, "데이터베이스에 연결할 수 없습니다.") from None


def require_record(records):
    if not records:
        raise HTTPException(404, "요청한 데이터를 찾을 수 없습니다.")
    return records[0]


def get_ko_time(str_date):
    kst = timezone(timedelta(hours=9))
    return datetime.fromisoformat(str_date).astimezone(kst).strftime("%Y년%m월%d일 %H:%M:%S")


def get_date_key():
    kst = timezone(timedelta(hours=9))
    return datetime.now(kst).strftime("%Y%m%d%H%M%S%f")
