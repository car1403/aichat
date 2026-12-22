from src.api.db_api import execute_query, require_record


def create_chat(client, user_id, question, answer, model):
    record = {
        "user_id": user_id,
        "question": question,
        "answer": answer,
        "model": model,
    }
    return require_record(execute_query(client.table("aichat").insert(record)))


def list_chat(client, user_id, limit=10):
    query = client.table("aichat").select("question,answer").eq("user_id", user_id)
    return execute_query(query.order("created_at", desc=True).order("id", desc=True).limit(limit))
