from services.llm_service import extract_structured_expense

def extract_expense_from_image(encoded_image, mime_type):
    data_url = f"data:{mime_type};base64,{encoded_image}"
    return extract_structured_expense("Extract all expenses from this receipt or invoice.", data_url, "receipt")
