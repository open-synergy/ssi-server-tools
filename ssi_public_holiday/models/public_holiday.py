# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import datetime
from datetime import date

from odoo import api, fields, models
from odoo.exceptions import UserError


class PublicHoliday(models.Model):
    """
    Represents the set of public holidays declared for a given calendar
    year, optionally scoped to a specific country. Each year/country
    combination owns a list of holiday dates (`public_holiday.line`) that
    other modules (e.g. attendance, timesheet, leave) can query through
    `get_holidays_list`/`is_public_holiday` to determine whether a given
    date is a public holiday.
    """

    _name = "public_holiday"
    _description = "Public Holiday"
    _rec_name = "year"
    _order = "year"

    display_name = fields.Char(
        string="Name",
        compute="_compute_display_name",
        readonly=True,
        store=True,
        compute_sudo=True,
        help="Computed label combining the calendar year and, when set, "
        "the country name.",
    )
    year = fields.Integer(
        string="Calendar Year",
        required=True,
        default=lambda self: date.today().year,
        help="Calendar year this set of public holidays applies to.",
    )
    line_ids = fields.One2many(
        string="Holiday Dates",
        comodel_name="public_holiday.line",
        inverse_name="year_id",
        help="Individual holiday dates that belong to this calendar year.",
    )
    country_id = fields.Many2one(
        string="Country",
        comodel_name="res.country",
        help="Country this set of public holidays applies to. Leave empty "
        "so it applies regardless of country.",
    )

    @api.constrains(
        "year",
        "country_id",
    )
    def _check_year(self):
        for record in self:
            if record.country_id:
                domain = [
                    ("year", "=", record.year),
                    ("country_id", "=", record.country_id.id),
                    ("id", "!=", record.id),
                ]
            else:
                domain = [
                    ("year", "=", record.year),
                    ("country_id", "=", False),
                    ("id", "!=", record.id),
                ]
            if record.search_count(domain):
                error_message = f"""
Context: Create/update public holiday
Database ID: {record.id}
Problem: Duplicate public holiday for the same year and/or country
Solution: Update the existing public holiday record for that year and \
country instead of creating a duplicate
"""
                raise UserError(error_message)

    @api.depends(
        "year",
        "country_id",
    )
    def _compute_display_name(self):
        for record in self:
            if record.country_id:
                record.display_name = f"{record.year} ({record.country_id.name})"
            else:
                record.display_name = str(record.year)

    def _get_domain_states_filter(self, pholidays, start_dt, end_dt, employee_id=None):
        employee = False
        if employee_id:
            employee = self.env["hr.employee"].browse(employee_id)
        states_filter = [("year_id", "in", pholidays.ids)]
        if employee and employee.address_id and employee.address_id.state_id:
            states_filter += [
                "|",
                ("state_ids", "=", False),
                ("state_ids", "=", employee.address_id.state_id.id),
            ]
        else:
            states_filter.append(("state_ids", "=", False))
        states_filter.append(("date", ">=", start_dt))
        states_filter.append(("date", "<=", end_dt))
        return states_filter

    @api.model
    def get_holidays_list(
        self, year=None, start_dt=None, end_dt=None, employee_id=None
    ):
        if not start_dt and not end_dt:
            start_dt = datetime.date(year, 1, 1)
            end_dt = datetime.date(year, 12, 31)

        years = list(range(start_dt.year, end_dt.year + 1))
        holidays_filter = [("year", "in", years)]
        employee = False
        if employee_id:
            employee = self.env["hr.employee"].browse(employee_id)
            if employee.address_id and employee.address_id.country_id:
                holidays_filter.append("|")
                holidays_filter.append(("country_id", "=", False))
                holidays_filter.append(
                    ("country_id", "=", employee.address_id.country_id.id)
                )
            else:
                holidays_filter.append(("country_id", "=", False))
        pholidays = self.search(holidays_filter)
        if not pholidays:
            return self.env["public_holiday.line"]

        states_filter = self._get_domain_states_filter(
            pholidays, start_dt, end_dt, employee_id
        )
        hhplo = self.env["public_holiday.line"]
        holidays_lines = hhplo.search(states_filter)
        return holidays_lines

    @api.model
    def is_public_holiday(self, selected_date, employee_id=None):
        holidays_lines = self.get_holidays_list(
            year=selected_date.year, employee_id=employee_id
        )
        if holidays_lines:
            hol_date = holidays_lines.filtered(
                lambda r: r.date == fields.Date.from_string(selected_date)
            )
            if hol_date.ids:
                return True
        return False
