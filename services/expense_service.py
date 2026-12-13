#from services.llm_service import extract_structured_expenses
from tools.log_expense import log_expense
from tools.convert_currency import convert_currency

'''def extract_expense_from_text(text):
    return extract_structured_expenses(text, source="text_description")'''

def process_expense_request(action, **kwargs):
    if action == "log_expense": return log_expense(kwargs["expense"], kwargs["ledger"])
    if action == "convert_currency":
        return convert_currency(kwargs["amount"], kwargs["from_currency"], kwargs["to_currency"], kwargs["exchange_rate"])
    raise ValueError(f"Unsupported action: {action}")
