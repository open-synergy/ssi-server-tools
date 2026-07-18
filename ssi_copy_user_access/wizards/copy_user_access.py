# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class CopyUserAccess(models.TransientModel):
    """
    Wizard that copies the full set of access groups from one user
    (the source) onto every user selected in the Users list, so an
    administrator does not have to configure each new user by hand.
    """

    _name = "copy_user_access"
    _description = "Wizard Copy User Access"

    user_id = fields.Many2one(
        string="User",
        comodel_name="res.users",
        required=True,
        help="Source user whose access groups will be copied to the "
        "users selected in the list.",
    )

    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        arch, view = super()._get_view(view_id=view_id, view_type=view_type, **options)
        active_ids = self.env.context.get("active_ids") or []
        for node in arch.xpath("//field[@name='user_id']"):
            node.set("domain", str([("id", "not in", active_ids)]))
        return arch, view

    def copy_access_right(self):
        self.ensure_one()

        active_ids = self.env.context.get("active_ids") or []
        obj_user = self.env["res.users"]

        group_ids = self.user_id.group_ids.ids

        for data in active_ids:
            user_id = obj_user.browse(data)
            vals = {
                "group_ids": [(6, 0, group_ids)],
            }
            user_id.write(vals)

        return {"type": "ir.actions.act_window_close"}
