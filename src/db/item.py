from src.api.db_api import *

def get_item(item_id):
    """  """
    try:
        result = get_client().table("item").select("*").eq("id", item_id).execute().data[0]
    except:
        raise Exception("ID 조회 문제 발생")
    return result

def create_item(name, price, rate):
    ""
    record = {
        "id": get_date_key(),
        "name": name,
        "price": price,
        "rate": rate
    }
    # [{}]
    try:
        result = get_client().table("item").insert(record).execute().data[0]
    except:
        raise Exception("입력시 문제 발생")
    return result


def list_items():
    ""
    # [{}]
    try:
        rows = get_client().table("item").select("*").execute().data
    except:
        raise Exception("조회시 오류")
    return rows

def update_item(item_id, name, price, rate):
    ""
    record = {
        "id": item_id,
        "name": name,
        "price": price,
        "rate": rate
    }
    try:
        result = get_client().table("item").update(record).execute().data[0]
    except:
        raise Exception("수정시 오류")
    return result


def delete_item(item_id):
    ""
    try:
        result = get_client().table("item").delete(item_id).execute().data
    except:
        raise Exception("삭제시 오류")
    return result[0]


