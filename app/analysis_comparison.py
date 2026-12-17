from statistics import mean

from app.analysis_numbers import round_half_up
from app.config import TARGET_EMPLOYER_NAME


def is_target_employer(company: str) -> bool:
    normalized = "".join(character for character in company.casefold() if character.isalnum())
    return "конфетки" in normalized and "бараночки" in normalized


def build_target_comparison(rows: list[dict], included: list[dict]) -> dict:
    target_rows = [row for row in rows if is_target_employer(row["company"])]
    target = [row for row in included if is_target_employer(row["company"])]
    market = [row for row in included if not is_target_employer(row["company"])]
    target_average = _average(target)
    market_average = _average(market)
    difference = _difference(target_average, market_average)
    reference = max(
        target,
        key=lambda row: row["publication_date"] or "",
        default=None,
    )
    return {
        "company": TARGET_EMPLOYER_NAME,
        "found": len(target_rows),
        "included": len(target),
        "market_count": len(market),
        "average_salary_net_monthly": target_average,
        "market_average_salary_net_monthly": market_average,
        "difference_net_monthly": difference,
        "difference_percent": _difference_percent(difference, market_average),
        "reference_link": reference["link"] if reference else None,
        "reference_salary_net_monthly": reference["salary_net_monthly"] if reference else None,
    }


def _average(rows: list[dict]) -> int | None:
    values = [row["salary_net_monthly"] for row in rows]
    return round_half_up(mean(values)) if values else None


def _difference(target: int | None, market: int | None) -> int | None:
    if target is None or market is None:
        return None
    return target - market


def _difference_percent(difference: int | None, market: int | None) -> int | None:
    if difference is None or not market:
        return None
    magnitude = round_half_up(abs(difference) / market * 100)
    return magnitude if difference >= 0 else -magnitude
