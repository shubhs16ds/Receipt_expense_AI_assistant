import json, logging
from typing import Any
from openai import OpenAI
from config.settings import GROQ_API_KEY, GROQ_TEXT_MODEL, GROQ_VISION_MODEL, APP_LOG_PATH, DEFAULT_CURRENCY
from schemas.expense_schema import ExpenseBatch
from utils.amount_parser import find_amount_mentions, verify_extracted_amounts

logging.basicConfig(filename=str(APP_LOG_PATH), level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger(__name__)

def get_client() -> OpenAI:
    if not GROQ_API_KEY:
        raise RuntimeError("GROQ_API_KEY is missing. Add it to .env or Streamlit secrets.")
    return OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")

def _usage_dict(response: Any) -> dict:
    usage = getattr(response, "usage", None)
    if not usage: return {"input_tokens":0,"output_tokens":0,"total_tokens":0}
    inp = getattr(usage,"prompt_tokens",None) or getattr(usage,"input_tokens",0) or 0
    out = getattr(usage,"completion_tokens",None) or getattr(usage,"output_tokens",0) or 0
    total = getattr(usage,"total_tokens",None) or (inp + out)
    return {"input_tokens":int(inp),"output_tokens":int(out),"total_tokens":int(total)}

def _prompt(source, detected_amounts=None):
    amounts_note = ""
    if detected_amounts is not None:
        amounts_note = "\\nDetected amount mentions in original text: " + json.dumps(detected_amounts) + ". Include each actual transaction amount exactly once."
    return f"""
You are a careful expense extraction engine. Extract every distinct transaction.
Return ONLY JSON in this shape:
{{"expenses":[{{"merchant":null,"expense_date":null,"amount":123.45,"currency":"{DEFAULT_CURRENCY}","category":null,"payment_method":null,"tax":null,"description":null,"source":"{source}"}}]}}
Rules:
- Each separate payment/purchase is one expense. Never merge transactions.
- Do not invent amounts, merchants, dates, tax or payment methods.
- For receipts, amount is final payable total, not subtotal. Put tax separately only when clearly shown.
- Ignore invoice numbers, phone numbers, addresses, quantities and unit prices.
- For text, associate every amount with its correct recipient or purpose.
- For images, read visible merchant, date, total, currency, tax and payment method.
- Use null for unknown optional fields. Currency is a 3-letter code; default to {DEFAULT_CURRENCY} if absent.
- Normalize clear dates to YYYY-MM-DD; otherwise null.
- Do not create a separate expense for a receipt grand total in addition to its total transaction.
- Return no markdown or explanation.
{amounts_note}
"""

def _parse(content, source):
    try:
        data = json.loads(content)
        batch = ExpenseBatch.model_validate(data)
        for item in batch.expenses: item.source = source
        return batch
    except Exception as exc:
        logger.exception("Could not validate model response")
        raise ValueError("AI returned an invalid expense structure. Please retry with clearer input.") from exc

'''def extract_structured_expenses(user_text: str, source="text_description"):
    if not user_text or not user_text.strip(): raise ValueError("Please enter an expense description.")
    amounts = find_amount_mentions(user_text)
    if not amounts: raise ValueError("No recognizable positive expense amount found.")
    response = get_client().chat.completions.create(
        model=GROQ_TEXT_MODEL,
        messages=[{"role":"system","content":_prompt(source, amounts)},{"role":"user","content":user_text}],
        response_format={"type":"json_object"}, temperature=0, max_tokens=900,
    )
    content = response.choices[0].message.content
    if not content: raise ValueError("The AI returned an empty response.")
    batch = _parse(content, source)
    verify_extracted_amounts(amounts, [x.amount for x in batch.expenses])
    usage = _usage_dict(response)
    logger.info("Text extraction: %s records; %s tokens", len(batch.expenses), usage["total_tokens"])
    return batch, usage'''

def extract_structured_expense(user_text="Analyze this receipt image.", image_data_url=None, source="receipt"):
    '''if not image_data_url:
        return extract_structured_expenses(user_text, source="text_description")'''
    if not GROQ_VISION_MODEL:
        raise RuntimeError("GROQ_VISION_MODEL is empty. Configure a vision-capable model enabled in your Groq account.")
    content = [{"type":"text","text":_prompt("receipt")},{"type":"image_url","image_url":{"url":image_data_url}}]
    response = get_client().chat.completions.create(
        model=GROQ_VISION_MODEL,
        messages=[{"role":"user","content":content}],
        response_format={"type":"json_object"}, temperature=0, max_tokens=900,
    )
    result = response.choices[0].message.content
    if not result: raise ValueError("The vision model returned an empty response.")
    batch = _parse(result, "receipt")
    usage = _usage_dict(response)
    logger.info("Image extraction: %s records; %s tokens", len(batch.expenses), usage["total_tokens"])
    return batch, usage

def stream_confirmation(message: str):
    stream = get_client().chat.completions.create(
        model=GROQ_TEXT_MODEL,
        messages=[{"role":"system","content":"Be concise. Never claim an expense was saved unless the application confirms it."},{"role":"user","content":message}],
        stream=True, temperature=0, max_tokens=180,
    )
    for chunk in stream:
        delta = chunk.choices[0].delta.content
        if delta: yield delta
