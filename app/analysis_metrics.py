from collections import Counter
from statistics import mean, median

from app.analysis_numbers import round_half_up


def relevant_rows(rows: list[dict]) -> list[dict]:
    if any(row["source"] != "synthetic" for row in rows):
        return [row for row in rows if row["source"] != "synthetic"]
    return rows


def accepted_rows(rows: list[dict]) -> list[dict]:
    return [
        row
        for row in rows
        if row["salary_status"] == "accepted" and row["review_status"] == "accepted"
    ]


def salary_summary(included: list[dict]) -> dict:
    salaries = [row["salary_net_monthly"] for row in included]
    return {
        "average": round_half_up(mean(salaries)) if salaries else None,
        "median": round_half_up(median(salaries)) if salaries else None,
        "minimum": min(salaries) if salaries else None,
        "maximum": max(salaries) if salaries else None,
        "distribution": [
            {"id_vacancy": row["id_vacancy"], "company": row["company"], "salary": row["salary_net_monthly"]}
            for row in included
        ],
        "conditions": condition_counts(included),
    }


def condition_counts(included: list[dict]) -> list[dict]:
    counts = Counter()
    labels = {}
    for row in included:
        seen = set()
        for raw_condition in row["working_conditions"].split(","):
            name = " ".join(raw_condition.split())
            key = name.casefold()
            if not key or key in seen:
                continue
            seen.add(key)
            counts[key] += 1
            current = labels.get(key)
            if current is None or (current.islower() and name[:1].isupper()):
                labels[key] = name
    return [
        {"name": labels[key], "count": count}
        for key, count in counts.most_common()
    ]
