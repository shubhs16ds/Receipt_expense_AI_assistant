from services.currency_service import convert_amount

def convert_currency(amount, from_currency, to_currency, exchange_rate):
    source, target = from_currency.strip().upper(), to_currency.strip().upper()
    if len(source) != 3 or len(target) != 3: raise ValueError("Use three-letter currency codes, e.g. USD and INR.")
    return {"original_amount":float(amount),"from_currency":source,"converted_amount":convert_amount(float(amount),float(exchange_rate)),"to_currency":target,"exchange_rate":float(exchange_rate)}
