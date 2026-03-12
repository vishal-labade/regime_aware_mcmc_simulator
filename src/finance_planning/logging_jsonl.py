import json

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional
import os
import time


def utc_ts() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

def write_line(file_path: Path, line: str ):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(file_path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
    try:
        os.write(fd, (line + "\n").encode("utf-8"))
    finally:
        os.close(fd)


@dataclass
class json_logger:
    file_path: Path
    experiment_id: str

    def log(self, event_data: Dict[str, Any], run_id: int):
        payload = {}
        payload['experiment_id'] = self.experiment_id
        payload['run_id'] = run_id
        payload['ts_utc'] = utc_ts()
        payload.update(dict(event_data))
        write_line(self.file_path, json.dumps(payload, ensure_ascii=False))