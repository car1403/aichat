from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
router = APIRouter(include_in_schema=False)
assets = StaticFiles(directory=WEB_DIR / "assets")


@router.get("/")
@router.get("/ui/chat")
@router.get("/ui/board")
@router.get("/ui/items")
def page():
    return FileResponse(
        WEB_DIR / "index.html",
        headers={
            "Content-Security-Policy": "default-src 'self'; img-src 'self' https:; base-uri 'none'; frame-ancestors 'none'",
            "Referrer-Policy": "no-referrer",
        },
    )
