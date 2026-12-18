import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

from pydantic import ValidationError

from app.models.vacancy import VacancyCreate
from app.store import prepare_vacancy

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SNAPSHOT = ROOT / "data" / "real_hh_snapshot.json"
QUALITY_FIELDS = (
    "salary_range",
    "schedule_graph",
    "working_conditions",
    "link",
    "publication_date",
)


def build_report(snapshot_path: Path) -> dict:
    content = snapshot_path.read_bytes()
    payload = json.loads(content)
    if not isinstance(payload, list):
        raise ValueError("Снимок должен содержать JSON-массив вакансий.")

    records = []
    invalid_rows = []
    for row_number, raw_record in enumerate(payload, start=1):
        try:
            vacancy = VacancyCreate.model_validate(raw_record)
        except ValidationError as error:
            first_error = error.errors(include_url=False)[0]
            invalid_rows.append(
                {
                    "row": row_number,
                    "id_vacancy": (
                        raw_record.get("id_vacancy")
                        if isinstance(raw_record, dict)
                        else None
                    ),
                    "field": ".".join(str(part) for part in first_error["loc"]),
                    "error": first_error["msg"],
                }
            )
            continue
        records.append(prepare_vacancy(vacancy))

    ids = [record["id_vacancy"] for record in records]
    duplicate_ids = sorted(
        vacancy_id
        for vacancy_id, count in Counter(ids).items()
        if count > 1
    )
    dates = sorted(
        record["publication_date"]
        for record in records
        if record["publication_date"]
    )
    fixation_dates = sorted(record["fixation_date"] for record in records)

    return {
        "report_version": 1,
        "snapshot_file": snapshot_path.name,
        "snapshot_sha256": hashlib.sha256(content).hexdigest(),
        "records": {
            "total": len(payload),
            "valid": len(records),
            "invalid": len(invalid_rows),
            "duplicate_ids": len(duplicate_ids),
            "by_source": dict(sorted(Counter(r["source"] for r in records).items())),
            "by_review_status": dict(
                sorted(Counter(r["review_status"] for r in records).items())
            ),
            "by_salary_status": dict(
                sorted(Counter(r["salary_status"] for r in records).items())
            ),
        },
        "field_coverage": {
            field: {
                "present": sum(bool(str(record.get(field) or "").strip()) for record in records),
                "missing": sum(not bool(str(record.get(field) or "").strip()) for record in records),
            }
            for field in QUALITY_FIELDS
        },
        "publication_date_range": {
            "from": dates[0] if dates else None,
            "to": dates[-1] if dates else None,
        },
        "latest_fixation_date": fixation_dates[-1] if fixation_dates else None,
        "invalid_rows": invalid_rows,
        "duplicate_id_values": duplicate_ids,
        "interpretation": (
            "Coverage counts field presence only; they do not prove that the "
            "source text was parsed correctly. Open source links for review."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Проверить структуру и полноту локального снимка вакансий."
    )
    parser.add_argument(
        "--file",
        type=Path,
        default=DEFAULT_SNAPSHOT,
        help="Путь к JSON-снимку (по умолчанию data/real_hh_snapshot.json).",
    )
    args = parser.parse_args()
    report = build_report(args.file)
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    return int(
        report["records"]["invalid"] > 0
        or report["records"]["duplicate_ids"] > 0
    )


if __name__ == "__main__":
    sys.exit(main())
