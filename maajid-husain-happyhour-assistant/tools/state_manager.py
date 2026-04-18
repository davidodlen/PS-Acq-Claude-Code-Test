import json
from datetime import datetime
from pathlib import Path


class StateManager:
    def __init__(self, path: str = "state.json"):
        self.path = Path(path)
        if not self.path.exists():
            self._write({"step": "START", "created_at": datetime.now().isoformat()})

    def _write(self, data: dict):
        with open(self.path, "w") as f:
            json.dump(data, f, indent=2)

    def _read(self) -> dict:
        with open(self.path) as f:
            return json.load(f)

    def get_all(self) -> dict:
        return self._read()

    def get(self, key: str, default=None):
        return self._read().get(key, default)

    def update(self, updates: dict):
        data = self._read()
        data.update(updates)
        data["updated_at"] = datetime.now().isoformat()
        self._write(data)

    def reset(self):
        self._write({"step": "START", "created_at": datetime.now().isoformat()})
        print("State reset to START.")
