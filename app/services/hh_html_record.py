from datetime import date

from .hh_conditions import _conditions
from .hh_salary import (
    _publication_date,
    _salary_from_job_posting,
    _salary_from_text,
    _schedule,
)
from .hh_http import HHSourceError
from .hh_text import (
    _description_text,
    _html_text,
    _html_vacancy_facts,
    _json_ld_job_posting,
)


def _record_from_job_posting(
    job: dict, html: str, canonical_url: str, vacancy_id: str
) -> dict:
    title = job.get("title")
    if not isinstance(title, str) or not title.strip():
        raise HHSourceError("В объявлении не указана должность.")
    employer = job.get("hiringOrganization")
    company = employer.get("name", "") if isinstance(employer, dict) else ""
    location = job.get("jobLocation")
    if isinstance(location, list):
        location = location[0] if location else {}
    address = location.get("address", {}) if isinstance(location, dict) else {}
    city = address.get("addressLocality", "") if isinstance(address, dict) else ""
    description = job.get("description", "")
    description_text = _description_text(description) if isinstance(description, str) else ""
    visible_text = _html_text(html)
    facts = _html_vacancy_facts(html)
    salary_text = facts.get("vacancy-salary", "") or visible_text
    salary_range, contract_type = _salary_from_job_posting(job, salary_text)
    if not salary_range:
        salary_range, contract_type = _salary_from_text(salary_text)
    schedule_text = "\n".join(
        part
        for part in (
            description_text,
            facts.get("work-schedule-by-days-text", ""),
            facts.get("working-hours-text", ""),
        )
        if part
    )
    return {
        "id_vacancy": vacancy_id,
        "source": "hh.ru",
        "company": company or "Не указано",
        "position": title.strip(),
        "city": city.strip(),
        "salary_range": salary_range,
        "contract_type": contract_type,
        "schedule_graph": _schedule(schedule_text, job),
        "working_conditions": _conditions(description_text),
        "link": canonical_url,
        "fixation_date": date.today().isoformat(),
        "publication_date": _publication_date(job.get("datePosted")),
    }


def _record_from_html_page(html: str, canonical_url: str, vacancy_id: str) -> dict:
    job = _json_ld_job_posting(html)
    return _record_from_job_posting(job, html, canonical_url, vacancy_id)
