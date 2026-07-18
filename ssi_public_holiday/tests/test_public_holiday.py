# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import datetime

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestPublicHoliday(YamlTransactionCase):
    def test_public_holiday(self):
        self.run_yaml_scenario("test_data_public_holiday.yaml")

    def test_get_holidays_list_returns_matching_lines(self):
        """Positive: `get_holidays_list(year=...)` on a year that has
        holiday lines returns a `public_holiday.line` recordset containing
        those lines.

        Python murni - pemicu P1 (L-01): `get_holidays_list` returns a
        recordset as its *return value*; `action: call` in YAML discards
        method return values entirely and has no `save_as`, so the
        returned recordset cannot be captured or asserted from YAML.
        """
        holiday = self.env["public_holiday"].create({"year": 2301})
        line = self.env["public_holiday.line"].create(
            {
                "name": "Test Holiday 2301",
                "date": datetime.date(2301, 1, 1),
                "year_id": holiday.id,
            }
        )

        result = self.env["public_holiday"].get_holidays_list(year=2301)

        self.assertIn(line, result)

    def test_is_public_holiday_true_for_registered_date(self):
        """Positive: `is_public_holiday(selected_date)` returns `True` for
        a date that is registered as a holiday line.

        Python murni - pemicu P1 (L-01): `is_public_holiday` returns a
        plain `bool`; YAML's `call` action discards it and there is no way
        to assert a bare boolean return value from a step.
        """
        holiday = self.env["public_holiday"].create({"year": 2302})
        self.env["public_holiday.line"].create(
            {
                "name": "Test Holiday 2302",
                "date": datetime.date(2302, 1, 1),
                "year_id": holiday.id,
            }
        )

        self.assertTrue(
            self.env["public_holiday"].is_public_holiday(datetime.date(2302, 1, 1))
        )

    def test_is_public_holiday_false_for_unregistered_date(self):
        """Negative: `is_public_holiday(selected_date)` returns `False`
        for a date that is not registered as a holiday line.

        Python murni - pemicu P1 (L-01): sama seperti di atas, nilai balik
        boolean tak bisa di-assert dari YAML.
        """
        holiday = self.env["public_holiday"].create({"year": 2303})
        self.env["public_holiday.line"].create(
            {
                "name": "Test Holiday 2303",
                "date": datetime.date(2303, 1, 1),
                "year_id": holiday.id,
            }
        )

        self.assertFalse(
            self.env["public_holiday"].is_public_holiday(datetime.date(2303, 6, 15))
        )
