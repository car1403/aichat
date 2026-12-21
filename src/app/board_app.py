from fastapi import FastAPI
from src.model.BoardModel import BoardModel
import src.db.board as board

app = FastAPI(title="Board API Server")


# CRUD API Server 개발 한다
@app.get("/board/get/{board_id}")
def board_get(board_id: str):
    result = board.get_board(board_id)
    return result

@app.get("/board/getall")
def board_getall():
    result = board.list_boards()
    return result

@app.post("/board/create")
def board_create(board_model: BoardModel):
    result = board.create_board(board_model.title, board_model.content)
    return result

@app.delete("board/delete/{board_id}")
def board_delete(board_id: str):
    result = board.delete_board(board_id)
    return result

@app.put("board/modify/{board_id}")
def board_modify(board_id: str, board_model: BoardModel):
    result = board.update_board(board_id, 
                                board_model.title, 
                                board_model.content)
    return result








