from src.api.db_api import *

def get_board(board_id):
    """  """
    try:
        board = get_client().table("board").select("*").eq("id", board_id).execute().data[0]
    except:
        raise Exception("ID 조회 문제 발생")
    return board

def create_board(title, content):
    ""
    record = {
        "id": get_date_key(),
        "title": title,
        "content": content
    }
    # [{}]
    try:
        result = get_client().table("board").insert(record).execute().data[0]
    except:
        raise Exception("입력시 문제 발생")
    return result


def list_boards():
    ""
    # [{}]
    try:
        rows = get_client().table("board").select("*").execute().data
    except:
        raise Exception("조회시 오류")
    return rows

def update_board(board_id, title, content):
    ""
    record = {
        "id": board_id,
        "title": title,
        "content": content
    }
    try:
        board = get_client().table("board").update(record).execute().data[0]
    except:
        raise Exception("수정시 오류")
    return board


def delete_board(board_id):
    ""
    try:
        board = get_client().table("board").delete(board_id).execute().data
    except:
        raise Exception("삭제시 오류")
    return board[0]


