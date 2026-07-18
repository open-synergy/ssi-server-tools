# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import datetime

from dateutil.rrule import rruleset
from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestFrequencySet(YamlTransactionCase):
    def test_frequency_set(self):
        self.run_yaml_scenario("test_data_frequency_set.yaml")

    def test_get_rruleset_excludes_dates_from_exclusive_rule(self):
        """Positive: `_get_rruleset()` on a set combining one inclusive
        and one exclusive rule returns an iterable `rruleset` whose
        result excludes the exclusive rule's dates.

        Python murni - pemicu P1 (L-01): `_get_rruleset()` returns a
        `dateutil.rrule.rruleset` object, not a record or stored field;
        YAML's `call` action discards return values and there is no
        `save_as` to capture them.

        This is also the regression test for bug 2: on the old code
        `frequency._get_rrule()` returned a generator instead of an
        `rrule` object, so handing it to `rruleset.rrule()`/
        `rruleset.exrule()` (both of which iterate their rules more than
        once) raised an error as soon as the combined set was iterated -
        this method had zero test coverage before this fix.
        """
        inclusive_rule = self.env["frequency"].create(
            {
                "name": "Daily inclusive",
                "code": "PYFSETFREQ001",
                "interval": 1,
                "interval_type": "daily",
            }
        )
        exclusive_rule = self.env["frequency"].create(
            {
                "name": "Friday exclusive",
                "code": "PYFSETFREQ002",
                "interval": 1,
                "interval_type": "weekly",
                "is_exclusive": True,
                "use_byweekday": True,
                "fr": True,
            }
        )
        frequency_set = self.env["frequency_set"].create(
            {
                "name": "Daily minus Friday",
                "code": "PYFSET001",
                "frequency_ids": [
                    (6, 0, [inclusive_rule.id, exclusive_rule.id]),
                ],
            }
        )
        dtstart = datetime.datetime(2024, 1, 1)  # Monday
        until = datetime.datetime(2024, 1, 10)  # spans 2 Fridays

        result = frequency_set._get_rruleset(dtstart=dtstart, until=until)

        self.assertIsInstance(result, rruleset)
        occurrences = list(result)
        self.assertNotIn(datetime.datetime(2024, 1, 5), occurrences)  # Friday
        self.assertIn(datetime.datetime(2024, 1, 1), occurrences)  # Monday
        self.assertIn(datetime.datetime(2024, 1, 4), occurrences)  # Thursday
        # Re-iterable: a generator-backed rule would break on the 2nd pass.
        self.assertEqual(len(list(result)), len(occurrences))
