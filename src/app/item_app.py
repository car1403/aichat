from fastapi import FastAPI

from src.db.item import store
from src.model.ItemModel import ItemModel

app = FastAPI()


@app.get("/get/{item_id}")
def item_get(item_id: str):
    return store.get(item_id)


@app.get("/getall")
def item_getall():
    return store.list()


@app.post("/create")
def item_create(payload: ItemModel):
    return store.create(payload.model_dump())


@app.delete("/delete/{item_id}")
def item_delete(item_id: str):
    return store.delete(item_id)


@app.put("/modify/{item_id}")
def item_modify(item_id: str, payload: ItemModel):
    return store.update(item_id, payload.model_dump())
