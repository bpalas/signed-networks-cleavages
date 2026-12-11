from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from signed_roles.paths import RESULTS, ROOT


@dataclass
class Task:
    task_id: str
    network: str
    op: str
    params: dict = field(default_factory=dict)


@dataclass
class Batch:
    batch_id: str
    tasks: list[Task]

    @property
    def directory(self) -> Path:
        return RESULTS / self.batch_id

    @property
    def output(self) -> Path:
        return self.directory / "results.arrow"

    def write(self) -> Path:
        ids = [t.task_id for t in self.tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("task_id must be unique within a batch")
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / "manifest.json"
        payload = {
            "batch_id": self.batch_id,
            "output": self.output.relative_to(ROOT).as_posix(),
            "tasks": [asdict(t) for t in self.tasks],
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return path
