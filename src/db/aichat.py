from src.api.db_api import *

def create_chat():
    ""

def list_chat(limit= 10):
    ""
    return get_client().table("aichat").select("*").order("created_at",desc=True).limit(limit).execute().data