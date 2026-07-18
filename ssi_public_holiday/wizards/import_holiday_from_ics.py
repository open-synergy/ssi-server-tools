# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import base64
import logging
import re
from datetime import timedelta

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools import DEFAULT_SERVER_DATE_FORMAT as DF

_logger = logging.getLogger(__name__)
try:
    from icalendar import Calendar
except ImportError:
    _logger.debug("icalendar library missing. Install it via 'pip install icalendar'")


class ImportHolidayFromIcs(models.TransientModel):
    """
    Wizard that reads an uploaded ``.ics`` calendar file and appends its
    events as holiday lines (`public_holiday.line`) of the `public_holiday`
    record it was opened from.
    """

    _name = "import_holiday_from_ics"
    _description = "Import Holiday From ICS"

    ics_file = fields.Binary(
        string="Selected file",
        required=True,
        help="ICS (iCalendar) file whose events will be imported as holiday lines.",
    )
    ics_file_name = fields.Char(
        string="File Name",
        help="Original file name of the uploaded ICS file, used to "
        "validate its extension.",
    )

    def import_ics(self):
        ics = base64.b64decode(self.ics_file)
        lines = []
        for event in Calendar.from_ical(ics).walk("vevent"):
            dtend = event.get("dtend").dt
            dtstart = event.get("dtstart").dt
            day_count = (dtend - dtstart).days
            if day_count > 1:
                for dt in (dtstart + timedelta(n) for n in range(day_count)):
                    extra = {
                        "name": event.get("summary"),
                        "date": dt.strftime(DF),
                    }
                    lines.extend([(0, 0, extra)])
            else:
                extra = {
                    "name": event.get("summary"),
                    "date": dtstart.strftime(DF),
                }
                lines.extend([(0, 0, extra)])
        if lines:
            holidays = self.env["public_holiday"].browse(
                self._context.get("active_id", [])
            )
            holidays.write({"line_ids": lines})
        return {"type": "ir.actions.act_window_close"}

    @api.onchange(
        "ics_file_name",
    )
    def _onchange_ics_file_name(self):
        if self.ics_file_name:
            if not re.match(r".*\.ics$", self.ics_file_name):
                error_message = f"""
Context: Import holidays from ICS file
Database ID: {self.id}
Problem: Selected file "{self.ics_file_name}" does not have the .ics \
extension
Solution: Select a valid *.ics file
"""
                raise UserError(error_message)
