# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from dateutil.rrule import rruleset

from odoo import fields, models


class FrequencyRuleSet(models.Model):
    """
    Groups several `frequency` rules into a single
    `dateutil.rrule.rruleset`. Rules that are not flagged `is_exclusive`
    contribute occurrence dates via `rruleset.rrule()`; rules flagged
    `is_exclusive` remove occurrence dates via `rruleset.exrule()`. Used to
    compute the concrete schedule dates of a combined recurrence
    configuration.
    """

    _name = "frequency_set"
    _description = "Frequency Rule Set"
    _inherit = ["mixin.master_data"]

    frequency_ids = fields.Many2many(
        "frequency",
        string="Frequency Rules",
        help="Frequency rules combined together to build this rule set's "
        "occurrence schedule. Rules flagged 'Exclusive Rule?' remove "
        "occurrence dates instead of adding them.",
    )
    schedule_days = fields.Integer(
        string="Days Ahead to Schedule",
        default=30,
        help="""The number of days from today that the scheduler
                will generate orders for this rule.""",
        tracking=True,
    )
    buffer_early = fields.Integer(
        string="Early Buffer",
        help="""The allowed number of days before the computed
                schedule date that an event can be done.""",
        tracking=True,
    )
    buffer_late = fields.Integer(
        string="Late Buffer",
        help="""The allowed number of days after the computed
              schedule date that an event can be done.""",
        tracking=True,
    )

    def _get_rruleset(self, dtstart=None, until=None):
        """Combine this set's frequency rules into a single `rruleset`.

        Non-exclusive rules are added via `rruleset.rrule()`; rules
        flagged `is_exclusive` are added via `rruleset.exrule()` so their
        occurrence dates are removed from the combined result. This
        relies on `frequency._get_rrule()` returning an actual `rrule`
        object rather than a generator, since `rruleset` iterates each
        rule more than once.
        """
        self.ensure_one()
        rset = rruleset()
        for rule in self.frequency_ids:
            if not rule.is_exclusive:
                rset.rrule(rule._get_rrule(dtstart, until))
            else:
                rset.exrule(rule._get_rrule(dtstart))
        return rset
