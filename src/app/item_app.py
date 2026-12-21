from fastapi import FastAPI
from src.model.ItemModel import ItemModel
import src.db.item as item

app = FastAPI()


# CRUD API Server 개발 한다
@app.get("/get/{item_id}")
def item_get(item_id: str):
    result = item.get_item(item_id)
    return result

@app.get("/getall")
def item_getall():
    result = item.list_items()
    return result

@app.post("/create")
def item_create(item_model: ItemModel):
    result = item.create_item(item_model.name, item_model.price, item_model.rate)
    return result

@app.delete("/delete/{item_id}")
def item_delete(item_id: str):
    result = item.delete_item(item_id)
    return result

@app.put("/modify/{item_id}")
def item_modify(item_id: str, item_model: ItemModel):
    result = item.update_board(item_id, 
                                item_model.name, 
                                item_model.price,
                                item_model.rate)
    return result








