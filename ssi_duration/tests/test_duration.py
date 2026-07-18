# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import datetime

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestDuration(YamlTransactionCase):
    def test_duration(self):
        self.run_yaml_scenario("test_data_duration.yaml")

    def test_get_duration_skips_weekend(self):
        """Positive: `get_duration()` counting 5 working days from a Monday
        lands on the following Monday, skipping Saturday/Sunday instead of
        counting them as working days.

        Python murni - pemicu P1 (L-01): `get_duration()` returns a plain
        `date`, not a stored field; `action: call` in YAML discards method
        return values entirely and has no `save_as`, so this return value
        can't be captured or asserted from YAML.
        """
        duration = self.env["duration"].create(
            {
                "name": "5 Working Days Skip Weekend",
                "code": "PYDUR001",
                "number_of_days": 5,
                "include_weekend": False,
                "include_public_holiday": False,
            }
        )

        result = duration.get_duration(date_value=datetime.date(2024, 1, 1))

        # 2024-01-01 is a Monday; 5 working days later skips the
        # 2024-01-06/07 weekend and lands on Monday 2024-01-08 - not on the
        # naive calendar-day count of 2024-01-06.
        self.assertEqual(result, datetime.date(2024, 1, 8))

    def test_get_duration_shifts_for_public_holiday(self):
        """Positive: `get_duration()` on a range that includes one
        registered public holiday shifts the result one day later than the
        same computation with `include_public_holiday` disabled.

        This proves the lookup to the renamed `public_holiday` model is
        actually wired after the legacy public holiday model was renamed
        to `public_holiday`.

        Python murni - pemicu P1 (L-01): sama seperti di atas, nilai balik
        `date` tak bisa di-assert dari YAML.
        """
        holiday_year = self.env["public_holiday"].create(
            {
                "year": 2024,
            }
        )
        self.env["public_holiday.line"].create(
            {
                "name": "Test National Holiday",
                "date": datetime.date(2024, 1, 2),
                "year_id": holiday_year.id,
            }
        )
        duration_without_holiday = self.env["duration"].create(
            {
                "name": "1 Working Day - No Holiday Lookup",
                "code": "PYDUR002",
                "number_of_days": 1,
                "include_weekend": False,
                "include_public_holiday": False,
            }
        )
        duration_with_holiday = self.env["duration"].create(
            {
                "name": "1 Working Day - With Holiday Lookup",
                "code": "PYDUR003",
                "number_of_days": 1,
                "include_weekend": False,
                "include_public_holiday": True,
            }
        )
        start_date = datetime.date(2024, 1, 1)  # Monday

        result_without_holiday = duration_without_holiday.get_duration(
            date_value=start_date
        )
        result_with_holiday = duration_with_holiday.get_duration(date_value=start_date)

        self.assertEqual(result_without_holiday, datetime.date(2024, 1, 2))
        self.assertEqual(result_with_holiday, datetime.date(2024, 1, 3))
        self.assertEqual(
            result_with_holiday, result_without_holiday + datetime.timedelta(days=1)
        )

    def test_get_duration_without_country_or_state_does_not_error(self):
        """Positive: `get_duration()` called without `country_id`/`state_id`
        does not error out, and public holiday lookup is simply a no-op
        when no holiday is registered for that range.

        Python murni - pemicu P1 (L-01): nilai balik `date` tak bisa
        di-assert dari YAML.
        """
        duration = self.env["duration"].create(
            {
                "name": "3 Working Days No Country",
                "code": "PYDUR004",
                "number_of_days": 3,
                "include_weekend": False,
                "include_public_holiday": True,
            }
        )

        result = duration.get_duration(date_value=datetime.date(2024, 6, 3))

        # 2024-06-03 is a Monday with no registered holiday in range, so
        # 3 working days later lands plainly on Thursday 2024-06-06.
        self.assertEqual(result, datetime.date(2024, 6, 6))
