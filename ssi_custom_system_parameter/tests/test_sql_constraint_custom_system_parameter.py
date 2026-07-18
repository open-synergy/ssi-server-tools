# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo_yaml_test import YamlTransactionCase
from psycopg2 import IntegrityError

from odoo.tests import tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestSqlConstraintCustomSystemParameter(YamlTransactionCase):
    def test_duplicate_key_is_rejected_by_unique_constraint(self):
        """Python murni — pemicu P5 (L-22: `expect_error.type` di
        `odoo-yaml-test` terbatas 12 nama hard-coded dan tidak termasuk
        `psycopg2.IntegrityError`; constraint unik DB-level seperti
        `models.Constraint` tak bisa diuji dari YAML).

        Membuktikan `_key_uniq = models.Constraint(...)` benar-benar aktif
        di level database: dua record dengan `key` yang sama harus ditolak.
        """
        model = self.env["custom_system_parameter"]
        model.create({"key": "test.duplicate.key", "value": "v1"})

        with self.assertRaises(IntegrityError), mute_logger("odoo.sql_db"):
            model.create({"key": "test.duplicate.key", "value": "v2"})
            self.env.cr.flush()
