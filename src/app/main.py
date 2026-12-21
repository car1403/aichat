from fastapi import FastAPI
import src.app.aichat_app as aichat
import src.app.board_app as board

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

@app.get("/health")
def health():
    return {"status": "OK"}
