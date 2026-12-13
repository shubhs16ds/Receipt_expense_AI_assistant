import json
from pathlib import Path
from config.settings import USAGE_JSON_PATH


class CostTracker:
    """Track token usage and actual API charges for the current free-tier setup."""

    def __init__(self, path=USAGE_JSON_PATH, model="llama-3.3-70b-versatile"):
        self.path, self.model = Path(path), model
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def read_all(self):
        try:
            rows = json.loads(self.path.read_text(encoding="utf-8"))
            if not isinstance(rows, list):
                return []
            # Keep older usage records compatible with the current dashboard.
            for row in rows:
                row.pop("estimated_cost_usd", None)
                row.setdefault("actual_api_cost_usd", 0.0)
            return rows
        except (json.JSONDecodeError, OSError):
            return []

    def record(self, request_id, operation, usage):
        inp = int(usage.get("input_tokens", 0))
        out = int(usage.get("output_tokens", 0))
        row = {
            "request_id": request_id,
            "operation": operation,
            "model": self.model,
            "input_tokens": inp,
            "output_tokens": out,
            "total_tokens": int(usage.get("total_tokens", inp + out)),
            "actual_api_cost_usd": 0.0,
        }
        rows = self.read_all()
        rows.append(row)
        self.path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
        return row

    def get_summary(self):
        rows = self.read_all()
        return {
            "input_tokens": sum(x.get("input_tokens", 0) for x in rows),
            "output_tokens": sum(x.get("output_tokens", 0) for x in rows),
            "total_tokens": sum(x.get("total_tokens", 0) for x in rows),
            "actual_api_cost_usd": sum(x.get("actual_api_cost_usd", 0.0) for x in rows),
        }
