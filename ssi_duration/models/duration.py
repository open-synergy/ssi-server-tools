# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from dateutil.relativedelta import relativedelta
from dateutil.rrule import DAILY, FR, MO, SA, SU, TH, TU, WE, rrule

from odoo import fields, models


class Duration(models.Model):
    """
    Computes a target date from a given start date, optionally shifted by a
    `dateutil.relativedelta` offset and/or a number of working days.
    Working days can be configured to skip weekends and/or public holidays
    (looked up from the `public_holiday` model) when `number_of_days` is set.
    """

    _name = "duration"
    _inherit = [
        "mixin.master_data",
    ]
    _description = "Duration"

    relative_delta_year = fields.Integer(
        string="Year",
        default=0,
        help="Absolute year to set on the start date before computing the "
        "duration. Leave 0 to keep the start date's year.",
    )
    relative_delta_month = fields.Integer(
        string="Month",
        default=0,
        help="Absolute month to set on the start date before computing the "
        "duration. Leave 0 to keep the start date's month.",
    )
    relative_delta_day = fields.Integer(
        string="Day",
        default=0,
        help="Absolute day to set on the start date before computing the "
        "duration. Leave 0 to keep the start date's day.",
    )
    relative_delta_years = fields.Integer(
        string="Years",
        default=0,
        help="Number of years to add to (or subtract from) the start date.",
    )
    relative_delta_months = fields.Integer(
        string="Months",
        default=0,
        help="Number of months to add to (or subtract from) the start date.",
    )
    relative_delta_weeks = fields.Integer(
        string="Weeks",
        default=0,
        help="Number of weeks to add to (or subtract from) the start date.",
    )
    relative_delta_days = fields.Integer(
        string="Days",
        default=0,
        help="Number of days to add to (or subtract from) the start date.",
    )
    relative_delta_weekday = fields.Integer(
        string="Weekday",
        default=0,
        help="Weekday offset (`dateutil.relativedelta` weekday convention) "
        "applied to the start date.",
    )
    number_of_days = fields.Integer(
        string="Number of Days",
        required=True,
        default=0,
        help="Number of working days to add on top of the relative delta "
        "result. Leave 0 to skip this step.",
    )
    include_weekend = fields.Boolean(
        default=False,
        help="Check to count Saturday and Sunday as working days when "
        "computing the number of days above.",
    )
    include_public_holiday = fields.Boolean(
        default=True,
        help="Check to count public holidays as working days instead of "
        "skipping them when computing the number of days above.",
    )

    def get_duration(self, date_value=False, country_id=False, state_id=False):
        def _get_rrule(dt_start, count, weekend):
            if weekend:
                byweekday = (MO, TU, WE, TH, FR, SA, SU)
            else:
                byweekday = (MO, TU, WE, TH, FR)
            return rrule(
                DAILY,
                dtstart=dt_start,
                byweekday=byweekday,
                count=count + 1,
            )

        self.ensure_one()
        date_value = date_value or fields.Date.context_today(self)
        params = {}
        if self.relative_delta_year:
            params["year"] = self.relative_delta_year
        if self.relative_delta_month:
            params["month"] = self.relative_delta_month
        if self.relative_delta_day:
            params["day"] = self.relative_delta_day
        if self.relative_delta_years:
            params["years"] = self.relative_delta_years
        if self.relative_delta_months:
            params["months"] = self.relative_delta_months
        if self.relative_delta_weeks:
            params["weeks"] = self.relative_delta_weeks
        if self.relative_delta_days:
            params["days"] = self.relative_delta_days
        if self.relative_delta_weekday:
            params["weekday"] = self.relative_delta_weekday
        if params:
            date_value = date_value + relativedelta(**params)
        result = fields.Date.from_string(date_value)

        if self.number_of_days > 0:
            dt_start = result
            count = self.number_of_days
            weekend = bool(self.include_weekend)

            rr_date = _get_rrule(dt_start, count, weekend)
            result = rr_date[-1].date()

            if self.include_public_holiday:
                obj_public_holiday = self.env["public_holiday"]
                for date in list(rr_date):
                    if obj_public_holiday.is_public_holiday(date):
                        count += 1
                rr_date = _get_rrule(dt_start, count, weekend)
                result = rr_date[-1].date()

        return result
