# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, fields, models
from odoo.tools import ormcache


class CustomSystemParameter(models.Model):
    """
    Stores custom key/value configuration parameters, similar in spirit to
    Odoo's built-in ir.config_parameter but kept as an independent model so
    other SSI modules can read/write application-specific settings without
    depending on core system parameters.
    """

    _name = "custom_system_parameter"
    _description = "Custom System Parameter"
    _rec_name = "key"
    _order = "key"

    _key_uniq = models.Constraint(
        "unique (key)",
        "Key must be unique.",
    )

    key = fields.Char(
        required=True,
        index=True,
        help="Unique identifier used to look up this parameter's value.",
    )
    value = fields.Text(
        string="Text",
        required=True,
        help="Value stored for this parameter's key.",
    )

    @api.model
    def get_param(self, key, default=False):
        return self._get_param(key) or default

    @api.model
    @ormcache(
        "self.env.uid",
        "self.env.su",
        "key",
    )
    def _get_param(self, key):
        params = self.search_read([("key", "=", key)], fields=["value"], limit=1)
        return params[0]["value"] if params else None

    @api.model
    def set_param(self, key, value):
        param = self.search([("key", "=", key)])
        if param:
            old = param.value
            if value is not False and value is not None:
                if str(value) != old:
                    param.write({"value": value})
            else:
                param.unlink()
            return old
        else:
            if value is not False and value is not None:
                self.create({"key": key, "value": value})
            return False

    @api.model_create_multi
    def create(self, vals_list):
        self.env.registry.clear_cache()
        return super().create(vals_list)

    def write(self, vals):
        self.env.registry.clear_cache()
        return super().write(vals)

    def unlink(self):
        self.env.registry.clear_cache()
        return super().unlink()
