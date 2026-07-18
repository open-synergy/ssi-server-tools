# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase

from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestCustomSystemParameter(YamlTransactionCase):
    def test_custom_system_parameter(self):
        self.run_yaml_scenario("test_data_custom_system_parameter.yaml")

    def test_get_param_returns_value_set_by_set_param(self):
        """Python murni — pemicu P1 (L-01: `action: call` membuang nilai
        balik method; L-02: assert selalu berupa getattr pada record,
        tidak bisa meng-assert skalar bebas seperti return `get_param`).

        `set_param`/`get_param` tidak punya efek samping yang bisa
        di-assert lewat field record (get_param murni pembacaan), jadi
        nilai baliknya hanya bisa diverifikasi di Python.
        """
        model = self.env["custom_system_parameter"]
        model.set_param("test.param.key", "test_value")

        self.assertEqual(model.get_param("test.param.key"), "test_value")

    def test_get_param_returns_default_for_unknown_key(self):
        """Python murni — pemicu P1 (L-01/L-02, sama seperti di atas).

        Menguji nilai balik `get_param` untuk key yang tidak dikenal
        beserta parameter `default`.
        """
        model = self.env["custom_system_parameter"]

        self.assertEqual(
            model.get_param("unknown.key.not.set", default="fallback"),
            "fallback",
        )
        self.assertFalse(model.get_param("unknown.key.not.set"))
