from src.api.db_api import *

def create_chat(user_id, question, answer, model):
    ""
    record = {
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "model": model
    }
    result = get_client().table("aichat").insert(record).execute().data[0]
    return result


def list_chat( user_id, limit= 10 ):
    ""
    if user_id is None or user_id == "":
        result = get_client().table("aichat").select("*").order("created_at",desc=True).limit(limit).execute().data
    else:
        result = get_client().table("aichat").select("*").eq("user_id",user_id).order("created_at",desc=True).limit(limit).execute().data
    return result