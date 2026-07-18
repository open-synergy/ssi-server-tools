# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "Import XML",
    "version": "19.0.1.0.0",
    "website": "https://simetri-sinergi.id",
    "author": "OpenSynergy Indonesia, PT. Simetri Sinergi Indonesia",
    "license": "AGPL-3",
    "installable": True,
    "depends": [
        "base_import",
        "web",
    ],
    "data": [
        "security/ir.model.access.csv",
        "wizards/import_xml_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "ssi_import_xml/static/src/import_xml_menu/*",
        ],
    },
}
