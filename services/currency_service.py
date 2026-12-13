def convert_amount(amount, exchange_rate):
    if amount <= 0: raise ValueError("Amount must be greater than zero.")
    if exchange_rate <= 0: raise ValueError("Exchange rate must be greater than zero.")
    return round(amount * exchange_rate, 2)
