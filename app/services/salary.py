import re

NUMBER_PATTERN = re.compile(
    r"(?<!\d)(\d{1,3}(?:(?:[ \u00a0.,])\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)(?!\d)"
)
REVIEW_STATUS = "requires_review"
ACCEPTED_STATUS = "accepted"
NDFL_RATE = 0.13
HOURS_PER_MONTH = 176
SHIFTS_PER_MONTH = 22


def _round_half_up(value: float) -> int:
    return int(value + 0.5)


def _numbers(text: str) -> list[float]:
    values: list[float] = []
    for match in NUMBER_PATTERN.findall(text):
        compact = match.replace("\u00a0", "").replace(" ", "")
        separators = [index for index, char in enumerate(compact) if char in ".,"]
        if not separators:
            normalized = compact
        elif "." in compact and "," in compact:
            decimal_index = max(separators)
            normalized = (
                compact[:decimal_index].replace(".", "").replace(",", "")
                + "."
                + compact[decimal_index + 1 :]
            )
        elif len(separators) > 1 or len(compact) - separators[-1] - 1 == 3:
            normalized = compact.replace(".", "").replace(",", "")
        else:
            normalized = compact.replace(",", ".")
        try:
            value = float(normalized)
        except ValueError:
            continue
        if value > 0:
            values.append(value)
    return values


def normalize_salary(salary_range: str, contract_type: str = "unknown") -> dict:
    text = salary_range.strip()
    values = _numbers(text)
    if not values:
        return {
            "salary_net_monthly": None,
            "salary_status": REVIEW_STATUS,
            "salary_note": "Сумма не распознана; требуется ручная проверка.",
            "salary_unit": None,
        }

    low, high = values[0], values[1] if len(values) > 1 else values[0]
    amount = (low + high) / 2
    lower_text = text.casefold()
    if "час" in lower_text or "/ч" in lower_text or "hour" in lower_text:
        unit = "hour"
        amount *= HOURS_PER_MONTH
        unit_note = "месячный эквивалент: 176 часов"
    elif "смен" in lower_text or "shift" in lower_text:
        unit = "shift"
        amount *= SHIFTS_PER_MONTH
        unit_note = "месячный эквивалент: 22 смены"
    else:
        unit = "month"
        unit_note = "месячная сумма"

    if "на руки" in lower_text or contract_type == "net":
        tax_note = "Исходная сумма указана на руки; НДФЛ повторно не удерживался."
    elif "до вычета" in lower_text or contract_type == "gross":
        amount *= 1 - NDFL_RATE
        tax_note = "Из суммы до вычета удержано 13% НДФЛ."
    else:
        amount *= 1 - NDFL_RATE
        tax_note = "Принято допущение «до вычета»: удержано 13%; проверьте по объявлению."

    return {
        "salary_net_monthly": _round_half_up(amount),
        "salary_status": ACCEPTED_STATUS,
        "salary_note": f"{tax_note} {unit_note}.",
        "salary_unit": unit,
    }
