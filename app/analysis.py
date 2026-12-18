from datetime import date

from app.analysis_comparison import build_target_comparison
from app.analysis_draft import build_draft
from app.analysis_metrics import accepted_rows, relevant_rows, salary_summary
from app.store import draft_key, drafts, selected_vacancies


def build_analysis(
    position: str,
    city: str,
    date_from: date | None = None,
    date_to: date | None = None,
) -> dict:
    rows = selected_vacancies(position, city, date_from, date_to)
    analysis_rows = relevant_rows(rows)
    included = accepted_rows(analysis_rows)
    summary = salary_summary(included)
    comparison = build_target_comparison(analysis_rows, included)
    draft = build_draft(position, city, rows, analysis_rows, included, summary, comparison)
    key = draft_key(position, city, date_from, date_to)
    draft_state = drafts.get(key, {"text": draft, "decision": "pending"})
    return {
        "position": position,
        "city": city,
        "date_from": date_from.isoformat() if date_from else None,
        "date_to": date_to.isoformat() if date_to else None,
        "total": len(analysis_rows),
        "included": len(included),
        "requires_review": sum(
            row["review_status"] == "requires_review" for row in analysis_rows
        ),
        "average_salary_net_monthly": summary["average"],
        "median_salary_net_monthly": summary["median"],
        "min_salary_net_monthly": summary["minimum"],
        "max_salary_net_monthly": summary["maximum"],
        "target_comparison": comparison,
        "conditions": summary["conditions"],
        "salary_distribution": summary["distribution"],
        "draft": draft_state,
        "assumptions": {
            "ndfl_rate": 0.13,
            "hours_per_month": 176,
            "shifts_per_month": 22,
            "days_per_month": 22,
            "weeks_per_year": 52,
            "months_per_year": 12,
        },
    }
