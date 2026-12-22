from uuid import uuid4
from datetime import datetime, timezone

from src.api.db_api import execute_query, get_public_client, require_record


class SupabaseStore:
    def __init__(self, name):
        self.name = name

    def list(self):
        return execute_query(get_public_client().table(self.name).select("*").order("id"))

    def get(self, record_id):
        return require_record(execute_query(get_public_client().table(self.name).select("*").eq("id", record_id).limit(1)))

    def create(self, fields):
        return require_record(execute_query(get_public_client().table(self.name).insert({"id": str(uuid4()), "created_at": datetime.now(timezone.utc).isoformat(), **fields})))

    def update(self, record_id, fields):
        return require_record(execute_query(get_public_client().table(self.name).update(fields).eq("id", record_id)))

    def delete(self, record_id):
        return require_record(execute_query(get_public_client().table(self.name).delete().eq("id", record_id)))


store = SupabaseStore("board")
