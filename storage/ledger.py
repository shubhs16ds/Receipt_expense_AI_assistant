import json
from pathlib import Path
import pandas as pd
from config.settings import EXPENSES_JSON_PATH

class ExpenseLedger:
    def __init__(self, path=EXPENSES_JSON_PATH):
        self.path = Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        if not self.path.exists(): self.path.write_text("[]",encoding="utf-8")
    
    def read_all(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data,list) else []
        except (json.JSONDecodeError,OSError): return []
    
    def append(self, record):
        rows = self.read_all(); rows.append(record)
        self.path.write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
    
    
    def export_csv_bytes(self):
        return pd.DataFrame(self.read_all()).to_csv(index=False).encode("utf-8-sig")
