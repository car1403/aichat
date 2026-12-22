"""Copy local board and item data to Supabase without overwriting existing IDs."""
import json
from datetime import datetime, timezone
from pathlib import Path
from src.api.db_api import get_client

def main():
    client = get_client()
    root = Path(__file__).resolve().parents[2]
    for name in ("board", "item"):
        path = root / "data" / f"{name}.json"
        if not path.exists():
            continue
        records = json.loads(path.read_text(encoding="utf-8"))
        rows = [dict(row) for row in records.values()]
        for row in rows:
            row.setdefault("created_at", datetime.now(timezone.utc).isoformat())
        if rows:
            client.table(name).upsert(rows, on_conflict="id", ignore_duplicates=True).execute()
        for row in rows:
            stored = client.table(name).select("*").eq("id", row["id"]).single().execute().data
            if any(stored.get(key) != value for key, value in row.items() if key != "created_at"):
                raise RuntimeError(f"{name}: existing record differs, ID {row['id']}")
        print(f"{name}: verified {len(rows)} rows")

if __name__ == "__main__":
    main()
