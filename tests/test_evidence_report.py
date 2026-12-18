import json
from pathlib import Path
import tempfile
import unittest

from scripts.report_data_quality import build_report


class EvidenceReportTests(unittest.TestCase):
    def test_report_counts_coverage_and_rejects_invalid_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            snapshot = Path(directory) / "snapshot.json"
            snapshot.write_text(
                json.dumps(
                    [
                        {
                            "id_vacancy": "valid-1",
                            "source": "manual",
                            "company": "Пример",
                            "position": "Кассир",
                            "city": "Волгоград",
                            "salary_range": "50 000 руб./мес. на руки",
                            "schedule_graph": "2/2",
                            "working_conditions": "",
                            "link": "https://example.org/vacancy/1",
                            "publication_date": "2026-12-01",
                        },
                        {
                            "id_vacancy": "invalid-1",
                            "source": "manual",
                            "position": " ",
                            "city": "Волгоград",
                        },
                    ],
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            report = build_report(snapshot)

        self.assertEqual(report["records"]["total"], 2)
        self.assertEqual(report["records"]["valid"], 1)
        self.assertEqual(report["records"]["invalid"], 1)
        self.assertEqual(report["field_coverage"]["schedule_graph"]["present"], 1)
        self.assertEqual(report["field_coverage"]["working_conditions"]["missing"], 1)
        self.assertEqual(report["invalid_rows"][0]["field"], "position")
