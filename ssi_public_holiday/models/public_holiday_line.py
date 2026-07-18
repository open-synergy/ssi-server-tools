# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models
from odoo.exceptions import UserError


class PublicHolidayLine(models.Model):
    """
    A single holiday date that belongs to a `public_holiday` calendar year.
    A line can optionally be restricted to one or more country states; a
    line without any state applies to the whole country (or the whole
    world, when the parent `public_holiday` has no `country_id`).
    """

    _name = "public_holiday.line"
    _description = "Public Holiday Line"
    _order = "date, name desc"

    name = fields.Char(
        required=True,
        help="Label of the holiday, e.g. the name of the observed event.",
    )
    date = fields.Date(
        required=True,
        help="Calendar date this holiday falls on.",
    )
    year_id = fields.Many2one(
        string="Calendar Year",
        comodel_name="public_holiday",
        required=True,
        help="Public holiday calendar year this line belongs to.",
    )
    variable = fields.Boolean(
        string="Date may change",
        help="Check if this holiday's date is not fixed and may change "
        "from year to year (e.g. holidays following a lunar calendar).",
    )
    state_ids = fields.Many2many(
        string="Related States",
        comodel_name="res.country.state",
        column1="line_id",
        column2="state_id",
        help="Country states this holiday applies to. Leave empty so it "
        "applies to every state of the parent holiday's country.",
    )

    @api.constrains(
        "date",
        "year_id",
    )
    def _check_date_header(self):
        for record in self:
            if fields.Date.from_string(record.date).year != record.year_id.year:
                error_message = f"""
Context: Create/update public holiday line
Database ID: {record.id}
Problem: Holiday date {record.date} is not in the same year as the \
calendar year {record.year_id.year} it is assigned to
Solution: Pick a date within the calendar year, or assign this line to \
the matching calendar year
"""
                raise UserError(error_message)

    @api.constrains(
        "date",
        "year_id",
        "state_ids",
    )
    def _check_date_line_no_state(self):
        for record in self:
            domain = [
                ("date", "=", record.date),
                ("year_id", "=", record.year_id.id),
                ("state_ids", "=", False),
            ]
            if self.search_count(domain) > 1:
                error_message = f"""
Context: Create/update public holiday line
Database ID: {record.id}
Problem: Duplicate public holiday for date {record.date} without any \
related state
Solution: Update the existing line for that date instead of creating a \
duplicate
"""
                raise UserError(error_message)

    @api.constrains(
        "date",
        "year_id",
        "state_ids",
    )
    def _check_date_line_with_state(self):
        for record in self:
            domain = [
                ("date", "=", record.date),
                ("year_id", "=", record.year_id.id),
                ("state_ids", "!=", False),
                ("id", "!=", record.id),
            ]
            holidays = self.search(domain)
            for holiday in holidays:
                if record.state_ids & holiday.state_ids:
                    error_message = f"""
Context: Create/update public holiday line
Database ID: {record.id}
Problem: Duplicate public holiday for date {record.date} and one of the \
related country states
Solution: Update the existing line for that date and state instead of \
creating a duplicate
"""
                    raise UserError(error_message)
