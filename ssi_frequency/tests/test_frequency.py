# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import datetime
import types

from dateutil.rrule import FR, MO
from dateutil.rrule import rrule as rrule_class
from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestFrequency(YamlTransactionCase):
    def test_frequency(self):
        self.run_yaml_scenario("test_data_frequency.yaml")

    def test_bymonth_returns_single_month_for_december(self):
        """Positive: `_bymonth()` on a rule with only December active
        returns `[12]`.

        Python murni - pemicu P1 (L-01): `_bymonth()` returns a plain
        `list`, not a stored field; `action: call` in YAML discards
        method return values entirely and has no `save_as`, so this
        return value can't be captured or asserted from YAML.

        This is also the regression test for bug 1: on the old code the
        December field's name did not match the month key `_bymonth()`
        looked up in `self[field]`, raising `KeyError` for every rule
        with `use_bymonth=True`.
        """
        rule = self.env["frequency"].create(
            {
                "name": "December Only",
                "code": "PYFREQ001",
                "interval": 1,
                "interval_type": "monthly",
                "use_bymonth": True,
                "dec": True,
            }
        )

        self.assertEqual(rule._bymonth(), [12])

    def test_bymonth_returns_multiple_months_sorted(self):
        """Positive: `_bymonth()` with January and July active returns
        `[1, 7]`, proving all twelve months are mapped to the correct
        index.

        Python murni - pemicu P1 (L-01): sama seperti di atas, nilai
        balik `list` tak bisa di-assert dari YAML.
        """
        rule = self.env["frequency"].create(
            {
                "name": "Jan and Jul",
                "code": "PYFREQ002",
                "interval": 1,
                "interval_type": "monthly",
                "use_bymonth": True,
                "jan": True,
                "jul": True,
            }
        )

        self.assertEqual(rule._bymonth(), [1, 7])

    def test_byweekday_returns_two_weekday_values(self):
        """Positive: `_byweekday()` with Monday and Friday active returns
        the two matching `dateutil.rrule` weekday values.

        Python murni - pemicu P1 (L-01): nilai balik `list` tak bisa
        di-assert dari YAML.
        """
        rule = self.env["frequency"].create(
            {
                "name": "Mon and Fri",
                "code": "PYFREQ003",
                "interval": 1,
                "interval_type": "weekly",
                "use_byweekday": True,
                "mo": True,
                "fr": True,
            }
        )

        self.assertEqual(rule._byweekday(), [MO, FR])

    def test_get_rrule_returns_reiterable_rrule_object(self):
        """Positive: `_get_rrule()` on a daily rule with `dtstart`/`until`
        returns a `dateutil.rrule.rrule` object that can be iterated more
        than once and yields the expected number of occurrences.

        Python murni - pemicu P1 (L-01): `_get_rrule()` returns an
        `rrule` object, not a record or stored field; YAML has no way to
        capture or assert it.

        This is also the regression test for bug 2: on the old code
        `_get_rrule()` returned a single-use generator with timezone
        normalization baked in, which raised an error as soon as
        `frequency_set._get_rruleset()` handed it to
        `rruleset.rrule()`/`rruleset.exrule()` (both iterate their rules
        more than once, which a generator can't support).
        """
        rule = self.env["frequency"].create(
            {
                "name": "Daily for rrule",
                "code": "PYFREQ004",
                "interval": 1,
                "interval_type": "daily",
            }
        )
        dtstart = datetime.datetime(2024, 1, 1)
        until = datetime.datetime(2024, 1, 10)

        result = rule._get_rrule(dtstart=dtstart, until=until)

        self.assertIsInstance(result, rrule_class)
        self.assertEqual(len(list(result)), 10)
        # Re-iterable: a generator would be exhausted after the first pass.
        self.assertEqual(len(list(result)), 10)

    def test_get_occurrences_returns_utc_naive_generator(self):
        """Positive: `_get_occurrences()` returns a generator of
        UTC-naive datetimes covering the same range as `_get_rrule()`.

        Python murni - pemicu P1 (L-01): the return value is a generator
        of plain `datetime` values, not a record or stored field.
        """
        rule = self.env["frequency"].create(
            {
                "name": "Daily for occurrences",
                "code": "PYFREQ005",
                "interval": 1,
                "interval_type": "daily",
            }
        )
        dtstart = datetime.datetime(2024, 1, 1)
        until = datetime.datetime(2024, 1, 10)

        result = rule._get_occurrences(dtstart=dtstart, until=until, tz="UTC")

        self.assertIsInstance(result, types.GeneratorType)
        occurrences = list(result)
        self.assertEqual(len(occurrences), 10)
        for occurrence in occurrences:
            self.assertIsNone(occurrence.tzinfo)
