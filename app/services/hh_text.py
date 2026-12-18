import json

from .hh_http import HHSourceError
from .hh_parsers import _JsonLdParser, _TextParser, _VacancyFactsParser


def _html_text(html: str) -> str:
    parser = _TextParser()
    parser.feed(html)
    return " ".join(" ".join(parser.parts).split())


def _description_text(description: str) -> str:
    parser = _TextParser()
    parser.feed(description)
    return "\n".join(
        line.strip()
        for line in "".join(parser.parts).splitlines()
        if line.strip()
    )


def _html_vacancy_facts(html: str) -> dict[str, str]:
    parser = _VacancyFactsParser()
    parser.feed(html)
    return parser.fields


def _json_ld_job_posting(html: str) -> dict:
    parser = _JsonLdParser()
    parser.feed(html)
    for block in parser.blocks:
        try:
            value = json.loads(block)
        except json.JSONDecodeError:
            continue
        candidates = value if isinstance(value, list) else [value]
        for candidate in candidates:
            if isinstance(candidate, dict) and candidate.get("@type") == "JobPosting":
                return candidate
    raise HHSourceError("Вакансия не содержит доступных структурированных данных.")
