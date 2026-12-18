import unittest

from app.services.salary import normalize_salary


class NormalizeSalaryTests(unittest.TestCase):
    def test_gross_monthly_salary_is_converted_to_take_home(self):
        result = normalize_salary("80 000 руб./мес. до вычета")

        self.assertEqual(result["salary_net_monthly"], 69_600)
        self.assertEqual(result["salary_status"], "accepted")

    def test_net_range_uses_midpoint_without_another_tax_deduction(self):
        result = normalize_salary("от 55 000 до 65 000 руб./мес. на руки")

        self.assertEqual(result["salary_net_monthly"], 60_000)

    def test_hourly_and_shift_rates_use_documented_monthly_assumptions(self):
        hourly = normalize_salary("500 руб./час")
        shift = normalize_salary("2 500 руб./смена", "gross")
        observed_shift = normalize_salary("от 5 000 ₽/смена на руки", "net")

        self.assertEqual(hourly["salary_net_monthly"], 76_560)
        self.assertEqual(hourly["salary_unit"], "hour")
        self.assertEqual(shift["salary_net_monthly"], 47_850)
        self.assertEqual(shift["salary_unit"], "shift")
        self.assertEqual(observed_shift["salary_net_monthly"], 110_000)
        self.assertEqual(observed_shift["salary_unit"], "shift")

    def test_daily_weekly_and_yearly_rates_convert_to_monthly(self):
        daily = normalize_salary("5 000 ₽/день", "net")
        weekly = normalize_salary("60 000 ₽/неделю", "net")
        yearly = normalize_salary("1 200 000 ₽/год", "net")

        self.assertEqual(
            (daily["salary_net_monthly"], daily["salary_unit"]), (110_000, "day")
        )
        self.assertEqual(
            (weekly["salary_net_monthly"], weekly["salary_unit"]), (260_000, "week")
        )
        self.assertEqual(
            (yearly["salary_net_monthly"], yearly["salary_unit"]), (100_000, "year")
        )

    def test_non_ruble_currencies_require_manual_review(self):
        for currency in ("KZT", "USD", "EUR"):
            with self.subTest(currency=currency):
                result = normalize_salary(f"500 000 {currency}/мес.", "net")

                self.assertIsNone(result["salary_net_monthly"])
                self.assertEqual(result["salary_status"], "requires_review")
                self.assertIn(currency, result["salary_note"])

    def test_undisclosed_salary_is_never_imputed(self):
        result = normalize_salary("По договорённости")

        self.assertIsNone(result["salary_net_monthly"])
        self.assertEqual(result["salary_status"], "requires_review")

    def test_salary_without_explicit_tax_basis_is_flagged_as_an_assumption(self):
        result = normalize_salary("80 000 руб./мес.")

        self.assertIn("допущение", result["salary_note"])
        self.assertEqual(result["salary_net_monthly"], 69_600)

    def test_dot_and_comma_grouping_are_parsed_as_thousands(self):
        dotted = normalize_salary("80.000 руб. до вычета")
        comma = normalize_salary("80,000 руб. до вычета")

        self.assertEqual(dotted["salary_net_monthly"], 69_600)
        self.assertEqual(comma["salary_net_monthly"], 69_600)


if __name__ == "__main__":
    unittest.main()
