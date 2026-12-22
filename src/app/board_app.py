from fastapi import FastAPI

from src.db.board import store
from src.model.BoardModel import BoardModel

app = FastAPI()


@app.get("/get/{board_id}")
def board_get(board_id: str):
    return store.get(board_id)


@app.get("/getall")
def board_getall():
    return store.list()


@app.post("/create")
def board_create(payload: BoardModel):
    return store.create(payload.model_dump())


@app.delete("/delete/{board_id}")
def board_delete(board_id: str):
    return store.delete(board_id)


@app.put("/modify/{board_id}")
def board_modify(board_id: str, payload: BoardModel):
    return store.update(board_id, payload.model_dump())
