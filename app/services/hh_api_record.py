from datetime import date

from .hh_conditions import _conditions
from .hh_http import HHSourceError, canonical_vacancy_url
from .hh_salary import _currency_label, _publication_date, _schedule
from .hh_text import _description_text


def _record_from_api_item(item: dict) -> dict:
    salary = item.get("salary") or {}
    lower, upper = salary.get("from"), salary.get("to")
    if lower is not None and upper is not None and lower != upper:
        amount = f"от {_amount_text(lower)} до {_amount_text(upper)}"
    elif lower is not None:
        amount = f"от {_amount_text(lower)}"
    elif upper is not None:
        amount = f"до {_amount_text(upper)}"
    else:
        amount = ""
    unit = str(salary.get("unit", "MONTH")).upper()
    unit_label = {
        "MONTH": "руб./мес.",
        "HOUR": "руб./час",
        "DAY": "руб./день",
        "WEEK": "руб./неделю",
        "YEAR": "руб./год",
    }.get(unit, "руб.")
    currency_label = _currency_label(salary.get("currency"))
    salary_range = f"{amount} {currency_label}/{unit_label.removeprefix('руб./')}"
    contract_type = _contract_type(salary.get("gross"))
    employer = item.get("employer") or {}
    area = item.get("area") or {}
    schedule = item.get("schedule") or {}
    snippet = item.get("snippet") or {}
    description = item.get("description")
    description_text = (
        _description_text(description) if isinstance(description, str) else ""
    )
    extracted_schedule = _schedule(description_text, item)
    schedule_name = schedule.get("name", "") if isinstance(schedule, dict) else ""
    conditions = " ".join(str(value) for value in snippet.values() if isinstance(value, str))
    link, vacancy_id = _canonical_api_link(item.get("alternate_url", ""))
    return {
        "id_vacancy": vacancy_id,
        "source": "hh.ru",
        "company": employer.get("name") or "Не указано",
        "position": item.get("name", ""),
        "city": area.get("name", ""),
        "salary_range": salary_range,
        "contract_type": contract_type,
        "schedule_graph": extracted_schedule or schedule_name,
        "working_conditions": _conditions(conditions),
        "link": link,
        "fixation_date": date.today().isoformat(),
        "publication_date": _publication_date(item.get("published_at")),
    }


def _amount_text(amount: int | float) -> str:
    return f"{amount:,.0f}".replace(",", " ")


def _contract_type(gross: object) -> str:
    if gross is True:
        return "gross"
    if gross is False:
        return "net"
    return "unknown"


def _canonical_api_link(url: str) -> tuple[str, str]:
    try:
        canonical, vacancy_id, _ = canonical_vacancy_url(url)
    except HHSourceError as error:
        message = "HH API вернул вакансию без корректной ссылки."
        raise HHSourceError(message) from error
    return canonical, vacancy_id
