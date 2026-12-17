from app.services.salary_parsing import _foreign_currency, _numbers

REVIEW_STATUS = "requires_review"
ACCEPTED_STATUS = "accepted"
NDFL_RATE = 0.13
HOURS_PER_MONTH = 176
SHIFTS_PER_MONTH = 22
DAYS_PER_MONTH = 22
WEEKS_PER_YEAR = 52
MONTHS_PER_YEAR = 12


def _round_half_up(value: float) -> int:
    return int(value + 0.5)


def normalize_salary(salary_range: str, contract_type: str = "unknown") -> dict:
    text = salary_range.strip()
    foreign_currency = _foreign_currency(text)
    if foreign_currency:
        return {
            "salary_net_monthly": None,
            "salary_status": REVIEW_STATUS,
            "salary_note": (
                f"Валюта {foreign_currency} не пересчитывается "
                "в рубли; требуется ручная проверка."
            ),
            "salary_unit": None,
        }
    values = _numbers(text)
    if not values:
        return {
            "salary_net_monthly": None,
            "salary_status": REVIEW_STATUS,
            "salary_note": (
                "Сумма не распознана; требуется ручная проверка."
            ),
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
    elif any(
        marker in lower_text for marker in ("день", "дня", "дней", "днев", "day")
    ):
        unit = "day"
        amount *= DAYS_PER_MONTH
        unit_note = "месячный эквивалент: 22 рабочих дня"
    elif "недел" in lower_text or "week" in lower_text:
        unit = "week"
        amount *= WEEKS_PER_YEAR / MONTHS_PER_YEAR
        unit_note = "месячный эквивалент: 52/12 недели"
    elif "год" in lower_text or "year" in lower_text or "annual" in lower_text:
        unit = "year"
        amount /= MONTHS_PER_YEAR
        unit_note = (
            "месячный эквивалент: годовая сумма разделена на 12"
        )
    else:
        unit = "month"
        unit_note = "месячная сумма"

    if "на руки" in lower_text or contract_type == "net":
        tax_note = (
            "Исходная сумма указана на руки; НДФЛ повторно не удерживался."
        )
    elif "до вычета" in lower_text or contract_type == "gross":
        amount *= 1 - NDFL_RATE
        tax_note = "Из суммы до вычета удержано 13% НДФЛ."
    else:
        amount *= 1 - NDFL_RATE
        tax_note = (
            "Принято допущение «до вычета»: удержано 13%; "
            "проверьте по объявлению."
        )

    return {
        "salary_net_monthly": _round_half_up(amount),
        "salary_status": ACCEPTED_STATUS,
        "salary_note": f"{tax_note} {unit_note}.",
        "salary_unit": unit,
    }
