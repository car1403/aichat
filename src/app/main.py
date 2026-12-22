from fastapi import FastAPI
import src.app.aichat_app as aichat
import src.app.board_app as board
import src.app.item_app as item
from src.app import web_app

app = FastAPI(title="Total API Server")
app.mount("/ui/assets", web_app.assets, name="web-assets")
app.include_router(web_app.router)

app.include_router(
    aichat.app.router,
    prefix="/aichat",
    tags=["Ai Chat"]
)
app.include_router(
    board.app.router,
    prefix="/board",
    tags=["Board API"]
)
app.include_router(
    item.app.router,
    prefix="/item",
    tags=["Item API"]
)

@app.get("/health")
def health():
    return {"status": "OK"}
