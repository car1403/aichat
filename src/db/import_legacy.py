"""Copy legacy Supabase board and item rows into new local JSON files."""

from postgrest.exceptions import APIError

from src.api.db_api import get_client
from src.db import board, item


def load_rows(client, table):
    rows = []
    while True:
        start = len(rows)
        page = client.table(table).select("*").order("id").range(start, start + 499).execute().data
        if not page:
            return rows
        rows.extend(page)


def main():
    client = get_client()
    for store in (board.store, item.store):
        try:
            rows = load_rows(client, store.name)
        except APIError as exc:
            if exc.code in {"42P01", "PGRST205"}:
                print(f"{store.name}: no legacy table")
                continue
            raise SystemExit(f"{store.name}: legacy query failed ({exc.code})") from None
        if store.initialize(rows):
            print(f"{store.name}: imported {len(rows)} rows")
        else:
            print(f"{store.name}: local file already exists")


if __name__ == "__main__":
    main()
