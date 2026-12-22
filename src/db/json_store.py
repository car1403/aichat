import json
import logging
import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4

from fastapi import HTTPException

if os.name == "nt":
    import msvcrt
else:
    import fcntl

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
logger = logging.getLogger(__name__)


class JsonStore:
    def __init__(self, name):
        self.name = name

    @contextmanager
    def locked_path(self):
        path = DATA_DIR / f"{self.name}.json"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            # Lock a stable file because the JSON file is replaced on every write.
            with path.with_suffix(".lock").open("a+b") as lock:
                if os.name == "nt":
                    lock.seek(0)
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
                yield path
        except (OSError, ValueError) as exc:
            logger.warning("JSON store %s unavailable: %s", self.name, type(exc).__name__)
            raise HTTPException(503, "파일 저장소를 읽거나 저장할 수 없습니다.") from None

    def read(self, path):
        if not path.exists():
            return {}
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, dict):
            raise ValueError("Expected a JSON object keyed by record ID.")
        return records

    def write(self, path, records):
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=path.parent, suffix=".tmp", delete=False,
            ) as file:
                temporary = Path(file.name)
                json.dump(records, file, ensure_ascii=False, indent=2, allow_nan=False)
                file.write("\n")
                file.flush()
                os.fsync(file.fileno())
            temporary.replace(path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    def initialize(self, rows):
        """Copy an existing dataset once, preserving any records already stored locally."""
        records = {}
        for row in rows:
            record_id = str(row["id"])
            if record_id in records:
                raise ValueError(f"Duplicate record ID in {self.name} import.")
            records[record_id] = {**row, "id": record_id}
        with self.locked_path() as path:
            if path.exists():
                return False
            self.write(path, records)
            return True

    def list(self):
        with self.locked_path() as path:
            return list(reversed(self.read(path).values()))

    def get(self, record_id):
        with self.locked_path() as path:
            return self.find(self.read(path), record_id)

    def create(self, fields):
        record_id = str(uuid4())
        record = {**fields, "id": record_id}
        with self.locked_path() as path:
            records = self.read(path)
            records[record_id] = record
            self.write(path, records)
        return record

    def update(self, record_id, fields):
        with self.locked_path() as path:
            records = self.read(path)
            record = {**self.find(records, record_id), **fields, "id": record_id}
            records[record_id] = record
            self.write(path, records)
            return record

    def delete(self, record_id):
        with self.locked_path() as path:
            records = self.read(path)
            record = self.find(records, record_id)
            del records[record_id]
            self.write(path, records)
            return record

    @staticmethod
    def find(records, record_id):
        try:
            return records[record_id]
        except KeyError:
            raise HTTPException(404, "요청한 데이터를 찾을 수 없습니다.") from None
