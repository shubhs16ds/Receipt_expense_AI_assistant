from datetime import datetime, timezone
import uuid

def log_expense(expense, ledger):
    row = expense.model_dump(mode="json") if hasattr(expense, "model_dump") else dict(expense)
    row["id"] = row.get("id") or uuid.uuid4().hex
    row["created_at"] = datetime.now(timezone.utc).isoformat()
    ledger.append(row)
    return {"message":"Expense saved successfully.","record":row}
