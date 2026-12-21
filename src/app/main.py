from fastapi import FastAPI
import aichat_app as aichat
import board_app as board

app = FastAPI(title="Total API Server")

app.mount("/boards", board.app)
app.mount("/aichat", aichat.app)

@app.get("/health")
def health():
    return {"status": "OK"}
