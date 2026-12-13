import re

ONES = {"zero":0,"one":1,"two":2,"three":3,"four":4,"five":5,"six":6,"seven":7,"eight":8,"nine":9,"ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,"sixteen":16,"seventeen":17,"eighteen":18,"nineteen":19}
TENS = {"twenty":20,"thirty":30,"forty":40,"fifty":50,"sixty":60,"seventy":70,"eighty":80,"ninety":90}
NUMBER_WORDS = list(ONES) + list(TENS) + ["hundred","thousand","lakh","lakhs","lac","lacs","crore","crores","and"]
WORD_START_WORDS = list(ONES) + list(TENS)
WORD_AMOUNT_PATTERN = re.compile(r"\b(?:" + "|".join(WORD_START_WORDS) + r")(?:[\s-]+(?:" + "|".join(NUMBER_WORDS) + r")){0,7}\b", re.I)
NUMERIC_AMOUNT_PATTERN = re.compile(r"(?<![\w])(?:₹\s*|Rs\.?\s*)?(\d[\d,]*(?:\.\d+)?)\s*(k|thousand|lakh|lakhs|lac|lacs|crore|crores|cr)?\b", re.I)

def words_to_number(text):
    total = current = 0
    for word in re.findall(r"[a-z]+", text.lower()):
        if word == "and": continue
        if word in ONES: current += ONES[word]
        elif word in TENS: current += TENS[word]
        elif word == "hundred": current = max(current, 1) * 100
        elif word == "thousand": total += max(current, 1) * 1000; current = 0
        elif word in ("lakh","lakhs","lac","lacs"): total += max(current, 1) * 100000; current = 0
        elif word in ("crore","crores"): total += max(current, 1) * 10000000; current = 0
    value = total + current
    return float(value) if value > 0 else None

def _multiplier(suffix):
    suffix = (suffix or "").lower()
    if suffix in ("k","thousand"): return 1000.0
    if suffix in ("lakh","lakhs","lac","lacs"): return 100000.0
    if suffix in ("crore","crores","cr"): return 10000000.0
    return 1.0

def find_amount_mentions(text):
    found = []
    for m in NUMERIC_AMOUNT_PATTERN.finditer(text):
        try: value = float(m.group(1).replace(",", "")) * _multiplier(m.group(2))
        except ValueError: continue
        if value > 0: found.append((m.start(), m.end(), round(value, 2)))
    for m in WORD_AMOUNT_PATTERN.finditer(text):
        value = words_to_number(m.group(0))
        if value and value > 0: found.append((m.start(), m.end(), round(value, 2)))
    found.sort()
    result, end = [], -1
    for start, stop, value in found:
        if start >= end:
            result.append(value)
            end = stop
    return result

def verify_extracted_amounts(detected, extracted):
    left, right = sorted(round(x, 2) for x in detected), sorted(round(x, 2) for x in extracted)
    if left != right:
        raise ValueError(f"Amount verification failed. Detected in text: {left}; AI extracted: {right}. Please clarify the statement.")
