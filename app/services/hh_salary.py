import re
from datetime import date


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
    unit = str(value.get("unitText", "MONTH")).upper()
    unit_label = {
        "MONTH": "руб./мес.",
        "HOUR": "руб./час",
        "DAY": "руб./день",
        "WEEK": "руб./неделю",
        "YEAR": "руб./год",
    }.get(unit, "руб.")
    currency_label = _currency_label(base_salary.get("currency"))
    salary_range = f"{amount} {currency_label}/{unit_label.removeprefix('руб./')}"
    return _salary_basis(salary_range, lower, upper, visible_text)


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
        r"(?:график(?: работы)?|режим работы)\s*[—–:-]\s*([^\n.;]{1,120})",
        text,
        re.IGNORECASE,
    )
    return match.group(1).strip(" ,") if match else ""
