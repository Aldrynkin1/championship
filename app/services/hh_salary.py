import re
from datetime import date

from app.services.salary_parsing import _numbers


def _currency_label(currency: object) -> str:
    code = str(currency or "RUB").upper()
    return "₽" if code in {"RUB", "RUR"} else code


def _amount_text(amount: int | float) -> str:
    return f"{amount:,.0f}".replace(",", " ")


def _salary_from_job_posting(job: dict, visible_text: str) -> tuple[str, str]:
    base_salary = job.get("baseSalary")
    if not isinstance(base_salary, dict):
        return "", "unknown"
    value = base_salary.get("value", {})
    if not isinstance(value, dict):
        return "", "unknown"
    lower, upper = value.get("minValue"), value.get("maxValue")
    if lower is None and upper is None:
        return "", "unknown"
    if lower is not None and upper is not None and lower != upper:
        amount = f"от {_amount_text(lower)} до {_amount_text(upper)}"
    elif lower is not None:
        amount = f"от {_amount_text(lower)}"
    else:
        amount = f"до {_amount_text(upper)}"
    unit = (
        "SHIFT"
        if _is_shift_salary(visible_text, (lower, upper))
        else str(value.get("unitText", "MONTH")).upper()
    )
    unit_label = {
        "MONTH": "руб./мес.",
        "HOUR": "руб./час",
        "DAY": "руб./день",
        "SHIFT": "руб./смена",
        "WEEK": "руб./неделю",
        "YEAR": "руб./год",
    }.get(unit, "руб.")
    currency_label = _currency_label(base_salary.get("currency"))
    salary_range = f"{amount} {currency_label}/{unit_label.removeprefix('руб./')}"
    return _salary_basis(salary_range, lower, upper, visible_text)


def _salary_from_text(text: str) -> tuple[str, str]:
    amount_pattern = r"\d(?:[\d \u00a0\u202f.,]*\d)?"
    match = re.search(
        rf"(?:(?P<prefix>от|до)\s+)?(?P<lower>{amount_pattern})"
        rf"(?:\s*(?:-|–|—|до)\s*(?P<upper>{amount_pattern}))?"
        r"\s*(?P<currency>₽|руб(?:\.|ля|лей)?|RUB|RUR)",
        text,
        re.IGNORECASE,
    )
    if not match:
        return "", "unknown"
    lower_values = _parse_amount(match.group("lower"))
    upper_values = _parse_amount(match.group("upper")) if match.group("upper") else []
    if not lower_values or (match.group("upper") and not upper_values):
        return "", "unknown"

    lower = lower_values[0]
    upper = upper_values[0] if upper_values else None
    prefix = (match.group("prefix") or "").casefold()
    if upper is not None:
        amount = f"от {_amount_text(lower)} до {_amount_text(upper)}"
    elif prefix:
        amount = f"{prefix} {_amount_text(lower)}"
    else:
        amount = _amount_text(lower)

    unit_text = text[match.end() :].casefold()
    unit = "SHIFT" if _is_shift_salary(text, (lower, upper)) else "MONTH"
    if unit != "SHIFT":
        for marker, candidate in (
            ("час", "HOUR"),
            ("день", "DAY"),
            ("дня", "DAY"),
            ("дней", "DAY"),
            ("недел", "WEEK"),
            ("год", "YEAR"),
        ):
            if marker in unit_text[:50]:
                unit = candidate
                break
    unit_label = {
        "MONTH": "руб./мес.",
        "HOUR": "руб./час",
        "DAY": "руб./день",
        "SHIFT": "руб./смена",
        "WEEK": "руб./неделю",
        "YEAR": "руб./год",
    }[unit]
    currency_label = _currency_label(match.group("currency"))
    salary_range = f"{amount} {currency_label}/{unit_label.removeprefix('руб./')}"
    return _salary_basis(salary_range, lower, upper, text)


def _parse_amount(value: str) -> list[float]:
    return _numbers(value)


def _is_shift_salary(
    visible_text: str, amounts: tuple[int | float | None, ...]
) -> bool:
    text = visible_text.casefold()
    shift_pattern = re.compile(
        r"(?:\bза\s+(?:(?:\d+|одну)\s+)?смен\w*|/\s*смен\w*)"
    )
    return any(
        shift_pattern.search(text[max(0, position - 40) : position + 80])
        for position in _amount_positions(text, amounts)
    )


def _salary_basis(
    salary_range: str,
    lower: int | float | None,
    upper: int | float | None,
    visible_text: str,
) -> tuple[str, str]:
    text = visible_text.casefold()
    positions = _amount_positions(text, (lower, upper))
    basis = re.compile(r"до\s+вычета(?:\s+налогов)?|на\s+руки")
    nearby = [
        match
        for position in positions
        if (match := basis.search(text[position : position + 80])) is not None
    ]
    if not nearby:
        return salary_range, "unknown"
    label = min(nearby, key=lambda match: match.start()).group()
    if label.startswith("до вычета"):
        return f"{salary_range} до вычета налогов", "gross"
    return f"{salary_range} на руки", "net"


def _amount_positions(text: str, amounts: tuple[int | float | None, ...]) -> list[int]:
    positions: list[int] = []
    for amount in amounts:
        if amount is None:
            continue
        groups = f"{amount:,.0f}".split(",")
        pattern = r"[\s\u00a0\u202f.,]*".join(re.escape(group) for group in groups)
        positions.extend(
            match.end() for match in re.finditer(rf"(?<!\d){pattern}(?!\d)", text)
        )
    return positions


def _publication_date(value: object) -> str | None:
    if not isinstance(value, str) or len(value) < 10:
        return None
    try:
        return date.fromisoformat(value[:10]).isoformat()
    except ValueError:
        return None


def _schedule(text: str, job: dict) -> str:
    hours = job.get("workHours")
    if isinstance(hours, str) and hours.strip():
        return hours.strip()
    match = re.search(
        r"(?:график(?: работы)?|режим работы)"
        r"(?:\s*[—–:-]\s*|\s+(?="
        r"\d{1,2}\s*/\s*\d{1,2}|сменн\w*|гибк\w*|"
        r"полный\s+день|неполный\s+день|вахт\w*|индивидуальн\w*"
        r"))([^\n.;]{1,120})",
        text,
        re.IGNORECASE,
    )
    schedule = match.group(1).strip(" ,") if match else ""
    if not schedule:
        return ""
    working_hours = re.search(
        r"рабочие часы\s*[—–:-]\s*(\d+(?:[.,]\d+)?)",
        text,
        re.IGNORECASE,
    )
    if working_hours and not re.search(r"\d\s*(?:ч\b|час)", schedule, re.IGNORECASE):
        return f"{schedule}, {working_hours.group(1)} ч/день"
    return schedule
