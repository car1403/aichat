from src.api.db_api import *

def create_chat(user_id, question, answer, model):
    ""
    record = {
        "id": get_date_key(),
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "model": model
    }
    result = get_client().table("aichat").insert(record).execute().data[0]
    return result


def list_chat(limit= 10):
    ""
    result = get_client().table("aichat").select("*").order("created_at",desc=True).limit(limit).execute().data
    return result