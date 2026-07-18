# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
import pytz
from dateutil.rrule import (
    DAILY,
    FR,
    MO,
    MONTHLY,
    SA,
    SU,
    TH,
    TU,
    WE,
    WEEKLY,
    YEARLY,
    rrule,
)

from odoo import api, fields, models
from odoo.exceptions import UserError

WEEKDAYS = {
    "mo": MO,
    "tu": TU,
    "we": WE,
    "th": TH,
    "fr": FR,
    "sa": SA,
    "su": SU,
}
FREQUENCIES = {
    "yearly": YEARLY,
    "monthly": MONTHLY,
    "weekly": WEEKLY,
    "daily": DAILY,
}
MONTHS = [
    "jan",
    "feb",
    "mar",
    "apr",
    "may",
    "jun",
    "jul",
    "aug",
    "sep",
    "oct",
    "nov",
    "dec",
]


class FrequencyRule(models.Model):
    """
    Defines a single recurrence rule (repeat interval, weekday filter,
    month filter, day-of-month filter, and occurrence position filter)
    that can be turned into a `dateutil.rrule.rrule` object or a stream of
    concrete occurrence dates. `frequency_set` combines several of these
    rules into one `rruleset`, using `is_exclusive` to decide whether a
    rule adds or removes occurrence dates.
    """

    _name = "frequency"
    _description = "Frequency Rule"
    _inherit = ["mixin.master_data"]

    interval = fields.Integer(
        string="Repeat Every",
        help="The number of intervals between events.",
        default=1,
        required=True,
        tracking=True,
    )
    interval_type = fields.Selection(
        selection=[
            ("yearly", "Yearly"),
            ("monthly", "Monthly"),
            ("weekly", "Weekly"),
            ("daily", "Daily"),
        ],
        required=True,
        tracking=True,
        help="Unit of the repeat interval: yearly, monthly, weekly, or daily.",
    )
    is_exclusive = fields.Boolean(
        string="Exclusive Rule?",
        help="""Checking this box will make this an exclusive rule.
                Exclusive rules prevent the configured days
                from being a schedule option.""",
        default=False,
    )
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        help="Company this frequency rule belongs to. Leave empty to make "
        "it available to all companies.",
    )
    use_bymonthday = fields.Boolean(
        string="Use Day of Month",
        help="""When selected you will be able to specify
                which calendar day of the month the event occurs on.""",
    )
    month_day = fields.Integer(
        string="Day of Month",
        tracking=True,
        help="Calendar day of the month (1-31) the event occurs on. Only "
        "used when 'Use Day of Month' is checked.",
    )
    use_byweekday = fields.Boolean(
        string="Use Days of Week",
        help="""When selected you will be able to choose which days of the week
                the scheduler will include (or exclude if Exclusive rule).""",
    )
    mo = fields.Boolean(
        string="Monday",
        default=False,
        help="Include Monday. Only used when 'Use Days of Week' is checked.",
    )
    tu = fields.Boolean(
        string="Tuesday",
        default=False,
        help="Include Tuesday. Only used when 'Use Days of Week' is checked.",
    )
    we = fields.Boolean(
        string="Wednesday",
        default=False,
        help="Include Wednesday. Only used when 'Use Days of Week' is checked.",
    )
    th = fields.Boolean(
        string="Thursday",
        default=False,
        help="Include Thursday. Only used when 'Use Days of Week' is checked.",
    )
    fr = fields.Boolean(
        string="Friday",
        default=False,
        help="Include Friday. Only used when 'Use Days of Week' is checked.",
    )
    sa = fields.Boolean(
        string="Saturday",
        default=False,
        help="Include Saturday. Only used when 'Use Days of Week' is checked.",
    )
    su = fields.Boolean(
        string="Sunday",
        default=False,
        help="Include Sunday. Only used when 'Use Days of Week' is checked.",
    )
    use_bymonth = fields.Boolean(
        string="Use Months",
        help="""When selected you will be able to choose which months of the
                year the scheduler will include.""",
    )
    jan = fields.Boolean(
        string="January",
        default=False,
        help="Include January. Only used when 'Use Months' is checked.",
    )
    feb = fields.Boolean(
        string="February",
        default=False,
        help="Include February. Only used when 'Use Months' is checked.",
    )
    mar = fields.Boolean(
        string="March",
        default=False,
        help="Include March. Only used when 'Use Months' is checked.",
    )
    apr = fields.Boolean(
        string="April",
        default=False,
        help="Include April. Only used when 'Use Months' is checked.",
    )
    may = fields.Boolean(
        default=False,
        help="Include May. Only used when 'Use Months' is checked.",
    )
    jun = fields.Boolean(
        string="June",
        default=False,
        help="Include June. Only used when 'Use Months' is checked.",
    )
    jul = fields.Boolean(
        string="July",
        default=False,
        help="Include July. Only used when 'Use Months' is checked.",
    )
    aug = fields.Boolean(
        string="August",
        default=False,
        help="Include August. Only used when 'Use Months' is checked.",
    )
    sep = fields.Boolean(
        string="September",
        default=False,
        help="Include September. Only used when 'Use Months' is checked.",
    )
    oct = fields.Boolean(
        string="October",
        default=False,
        help="Include October. Only used when 'Use Months' is checked.",
    )
    nov = fields.Boolean(
        string="November",
        default=False,
        help="Include November. Only used when 'Use Months' is checked.",
    )
    dec = fields.Boolean(
        string="December",
        default=False,
        help="Include December. Only used when 'Use Months' is checked.",
    )
    use_setpos = fields.Boolean(
        string="Use Position",
        help="""When selected you will be able to specify the occurrence
                position filter ('By Position').""",
    )
    set_pos = fields.Integer(
        string="By Position",
        help="""Specify an occurrence number, positive or negative,
                corresponding to the nth occurrence of the rule inside
                the frequency period. For example, -1 if combined with
                a 'Monthly' frequency, and a weekday of
                (MO, TU, WE, TH, FR), will result in the last work day
                of every month.""",
    )

    @api.constrains(
        "set_pos",
    )
    def _check_set_pos(self):
        for document in self:
            if document.use_setpos:
                if not (-366 < document.set_pos < 366):
                    error_message = f"""
Context: Configure occurrence position filter
Database ID: {document.id}
Problem: Position must be between -366 and 366
Solution: Set a position value inside that range
"""
                    raise UserError(error_message)

    @api.constrains(
        "month_day",
    )
    def _check_month_day(self):
        for document in self:
            if document.use_bymonthday:
                if not (1 <= document.month_day <= 31):
                    error_message = f"""
Context: Configure day of month filter
Database ID: {document.id}
Problem: Day of Month must be between 1 and 31
Solution: Set a day of month value inside that range
"""
                    raise UserError(error_message)

    def _get_rrule(self, dtstart=None, until=None):
        """Build the `dateutil.rrule.rrule` object for this rule.

        Returns an actual `rrule` instance (not a generator), so it can be
        handed directly to `rruleset.rrule()` / `rruleset.exrule()`, which
        iterate their rules more than once and therefore require a
        re-iterable `rrule` object rather than a single-use generator.
        Timezone normalization of the resulting occurrences is a separate
        concern handled by `_get_occurrences()`.
        """
        self.ensure_one()
        freq = FREQUENCIES[self.interval_type]
        return rrule(
            freq,
            interval=self.interval,
            dtstart=dtstart,
            until=until,
            byweekday=self._byweekday(),
            bymonth=self._bymonth(),
            bymonthday=self._bymonthday(),
            bysetpos=self._bysetpos(),
        )

    def _get_occurrences(self, dtstart=None, until=None, tz=None):
        """Generate UTC-naive occurrence datetimes for this rule.

        `dtstart`/`until` are expected as UTC-naive datetimes. They are
        localized to `tz` (or the user's timezone) before being handed to
        `_get_rrule()`, and every resulting occurrence is normalized back
        to a UTC-naive datetime so callers never have to deal with
        timezone-aware values.
        """
        self.ensure_one()
        tz = pytz.timezone(
            tz or self._context.get("tz", None) or self.env.user.tz or "UTC"
        )

        if dtstart:
            dtstart = pytz.timezone("UTC").localize(dtstart).astimezone(tz)
        if until:
            until = pytz.timezone("UTC").localize(until).astimezone(tz)
            # We force until in the starting timezone to avoid incoherent results
            until = tz.normalize(until.replace(tzinfo=dtstart.tzinfo))

        for date in self._get_rrule(dtstart=dtstart, until=until):
            # Replace original timezone with current date timezone
            # without changing the time and force it back to UTC,
            # this will keep the same final time even in case of
            # daylight saving time change
            #
            # for instance recurring weekly
            # from 2022-03-21 15:00:00+01:00 to 2022-04-11 15:30:00+02:00
            # will give:
            #
            # utc naive -> datetime timezone aware
            # 2022-03-21 14:00:00 -> 2022-03-21 15:00:00+01:00
            # 2022-03-28 13:00:00 -> 2022-03-28 15:00:00+02:00
            yield (
                date.replace(tzinfo=tz.normalize(date).tzinfo)
                .astimezone(pytz.UTC)
                .replace(tzinfo=None)
            )

    def _byweekday(self):
        """
        Checks day of week booleans and builds the value for rrule parameter
        @returns: {list} byweekday: list of WEEKDAY values used for rrule
        """
        self.ensure_one()
        if not self.use_byweekday:
            return None
        weekdays = ["mo", "tu", "we", "th", "fr", "sa", "su"]
        byweekday = [WEEKDAYS[field] for field in weekdays if self[field]]
        return byweekday

    def _bymonth(self):
        """
        Checks month booleans and builds the value for rrule parameter
        @returns: {list} bymonth: list of integers used for rrule
        """
        self.ensure_one()
        if not self.use_bymonth:
            return None
        bymonth = [MONTHS.index(field) + 1 for field in MONTHS if self[field]]
        return bymonth

    def _bymonthday(self):
        self.ensure_one()
        if not self.use_bymonthday:
            return None
        return self.month_day

    def _bysetpos(self):
        self.ensure_one()
        if not self.use_setpos or self.set_pos == 0:
            return None
        return self.set_pos
