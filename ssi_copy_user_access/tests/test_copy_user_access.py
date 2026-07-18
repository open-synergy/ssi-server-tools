# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests import tagged
from odoo.tests.common import TransactionCase

# NOTE: this test suite is written in pure Python, not as an
# `odoo-yaml-test` scenario. It is exempt under criterion P1 (L-01):
# every assertion here targets a method *return value* — the
# `(arch, view)` tuple from `_get_view()` and the `ir.actions.*` dict
# from `copy_access_right()` — neither of which can be captured or
# asserted from YAML (`action: call` discards return values, and there
# is no `save_as` on `call`).


@tagged("post_install", "-at_install")
class TestCopyUserAccess(TransactionCase):
    def setUp(self):
        super().setUp()

        self.obj_res_users = self.env["res.users"]
        self.obj_wizard = self.env["copy_user_access"]

        self.group_partner_manager = self.env.ref("base.group_partner_manager")
        self.group_no_one = self.env.ref("base.group_no_one")

        self.source_user = self.obj_res_users.create(
            {
                "name": "Test Source User",
                "login": "test_source_user@example.com",
                "group_ids": [
                    (
                        6,
                        0,
                        [self.group_partner_manager.id, self.group_no_one.id],
                    )
                ],
            }
        )
        self.target_user = self.obj_res_users.create(
            {
                "name": "Test Target User",
                "login": "test_target_user@example.com",
            }
        )

    def test_get_view_domain_with_active_ids(self):
        """Positive: wizard opened with `active_ids` in context injects a
        domain restricting `user_id` to exclude the selected user(s).

        Python murni - pemicu P1 (L-01): `_get_view` mengembalikan tuple
        `(arch, view)` sebagai nilai balik, bukan efek samping pada
        record; YAML tidak punya cara meng-assert nilai balik method.
        """
        wizard = self.obj_wizard.with_context(active_ids=self.target_user.ids)
        arch, view = wizard._get_view(view_type="form")

        nodes = arch.xpath("//field[@name='user_id']")
        self.assertEqual(len(nodes), 1)
        domain = nodes[0].get("domain")
        expected_domain = str([("id", "not in", self.target_user.ids)])
        self.assertEqual(domain, expected_domain)

    def test_get_view_domain_without_active_ids(self):
        """Negative: wizard opened outside of a list selection (no
        `active_ids` in context) must not raise, and the injected domain
        must be the valid empty-list form, not the v14 bug of embedding
        `None` in the domain.

        Python murni - pemicu P1 (L-01): sama seperti di atas, nilai
        balik `_get_view` tak bisa diperiksa dari YAML.
        """
        arch, view = self.obj_wizard._get_view(view_type="form")

        nodes = arch.xpath("//field[@name='user_id']")
        self.assertEqual(len(nodes), 1)
        domain = nodes[0].get("domain")
        expected_domain = str([("id", "not in", [])])
        self.assertEqual(domain, expected_domain)

    def test_copy_access_right(self):
        """Positive: running the copy action makes the target user's
        `group_ids` match the source user's `group_ids` exactly, and the
        action returned closes the wizard window.

        Python murni - pemicu P1 (L-01): dict `ir.actions.act_window_close`
        adalah nilai balik `copy_access_right()`; `action: call` di YAML
        membuang nilai balik method sepenuhnya.
        """
        wizard = self.obj_wizard.with_context(active_ids=self.target_user.ids).create(
            {"user_id": self.source_user.id}
        )

        action = wizard.copy_access_right()

        self.assertEqual(action["type"], "ir.actions.act_window_close")
        self.assertEqual(
            set(self.target_user.group_ids.ids),
            set(self.source_user.group_ids.ids),
        )
