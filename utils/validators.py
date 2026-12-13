from schemas.expense_schema import ExpenseData, ExpenseBatch

def validate_expense(data):
    return data if isinstance(data, ExpenseData) else ExpenseData.model_validate(data)

def validate_expense_batch(data):
    batch = data if isinstance(data, ExpenseBatch) else ExpenseBatch.model_validate(data if isinstance(data, dict) else {"expenses": data})
    return batch.expenses
