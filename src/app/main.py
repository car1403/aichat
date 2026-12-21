from fastapi import FastAPI
import src.app.aichat_app as aichat
import src.app.board_app as board
import src.app.item_app as item

app = FastAPI(title="Total API Server")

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

@app.get("/")
def main():
    return {"status": "Loading Main Page ....."}
