# Copyright 2026 OpenSynergy Indonesia
# Copyright 2026 PT. Simetri Sinergi Indonesia
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import ast
import base64

from lxml import etree

from odoo import fields, models


class ImportXml(models.TransientModel):
    """
    Wizard that imports records from an uploaded XML file into an
    arbitrary target model. The file follows the same structure as
    regular Odoo data files (root <odoo>/<data> element, or bare
    <record> elements) and supports the "ref" and "eval" attributes on
    <field> elements, exactly like Odoo data file loading does.

    Records that declare an "id" attribute are tracked through
    ir.model.data under the "__export__" module: re-importing the same
    file updates the previously created record instead of duplicating
    it. Each <record> is processed inside its own savepoint so a single
    invalid row does not prevent the rest of the file from being
    imported.
    """

    _name = "import_xml"
    _description = "Import Data from XML"

    model_name = fields.Char(
        string="Model",
        readonly=True,
        help="Technical name of the target model the uploaded XML file "
        "will be imported into. Filled automatically from the list/form "
        "view the wizard was opened from.",
    )
    file_data = fields.Binary(
        string="XML File",
        required=True,
        attachment=False,
        help="XML file to import. Must contain <record> elements, either "
        "wrapped in <odoo>/<data> or as bare elements.",
    )
    file_name = fields.Char(
        help="Original name of the uploaded XML file, kept so the "
        "binary widget can offer it back for download.",
    )
    error_message = fields.Text(
        string="Messages",
        readonly=True,
        help="Report produced after running the import: number of "
        "records created/updated, and one line per row that failed.",
    )

    def action_import(self):
        self.ensure_one()
        model_name = self.model_name or self.env.context.get("active_model")

        if not model_name:
            self.error_message = self.env._(
                "Target model is unknown. Please reload and try again."
            )
            return self._reopen()

        if model_name not in self.env:
            self.error_message = self.env._(
                "Model '%(model)s' not found.", model=model_name
            )
            return self._reopen()

        try:
            xml_bytes = base64.b64decode(self.file_data)
            # Strip UTF-8 BOM and leading whitespace - lxml requires the
            # XML declaration (if any) to start at byte 0.
            xml_bytes = xml_bytes.lstrip(b"\xef\xbb\xbf").lstrip()
            root = etree.fromstring(xml_bytes)
        except Exception as e:
            self.error_message = self.env._(
                "Error parsing XML file: %(error)s", error=str(e)
            )
            return self._reopen()

        success_count, update_count, errors = self._process_records(model_name, root)

        msg_parts = [
            self.env._(
                "Created: %(created)s record(s). Updated: %(updated)s record(s).",
                created=success_count,
                updated=update_count,
            )
        ]
        if errors:
            msg_parts.append(self.env._("Errors encountered:"))
            msg_parts.extend(errors)

        self.error_message = "\n".join(msg_parts)
        return self._reopen()

    def _process_records(self, model_name, root):
        """Process all <record> elements found under the XML root."""
        success_count = 0
        update_count = 0
        errors = []

        # Support both <odoo><data><record ...></data></odoo> and bare
        # <record> elements sitting directly under the root.
        if root.tag in ("odoo", "openerp"):
            data_nodes = root.findall("data") or [root]
            record_elems = []
            for data_node in data_nodes:
                record_elems.extend(data_node.findall("record"))
        elif root.tag == "data":
            record_elems = root.findall("record")
        else:
            # Fallback: treat the root itself as a container of <record>
            # elements.
            record_elems = root.findall("record")

        for i, record_elem in enumerate(record_elems, start=1):
            record_model = record_elem.get("model") or model_name
            result = self._process_record(record_model, record_elem, i)
            success_count += result.get("success", 0)
            update_count += result.get("update", 0)
            errors.extend(result.get("errors", []))

        return success_count, update_count, errors

    def _process_record(self, model_name, record_elem, row_num):
        """Process a single <record> element."""
        if model_name not in self.env:
            return {
                "errors": [
                    self.env._(
                        "Row %(row)s: model '%(model)s' not found.",
                        row=row_num,
                        model=model_name,
                    )
                ]
            }

        # The id attribute (if any) becomes the xml_id under the
        # __export__ module, used to upsert on re-import.
        id_attr = (record_elem.get("id") or "").strip()

        vals = {}
        errors = []

        target_model = self.env[model_name]

        for field_elem in record_elem.findall("field"):
            errors.extend(self._process_field(target_model, field_elem, row_num, vals))

        try:
            with self.env.cr.savepoint():
                success, update = self._import_or_update_record(
                    model_name, target_model, vals, id_attr
                )
            return {
                "success": 1 if success else 0,
                "update": 1 if update else 0,
                "errors": errors,
            }
        except Exception as e:
            errors.append(
                self.env._("Row %(row)s: %(error)s", row=row_num, error=str(e))
            )
            return {"errors": errors}

    def _process_field(self, target_model, field_elem, row_num, vals):
        """Process a single <field> element and populate the vals dict."""
        errors = []
        field_name = field_elem.get("name")
        if not field_name or field_name not in target_model._fields:
            return errors

        field = target_model._fields[field_name]
        ref_attr = field_elem.get("ref")
        eval_attr = field_elem.get("eval")

        if ref_attr:
            # Resolve an XML ID reference to a record id.
            try:
                vals[field_name] = self.env.ref(ref_attr).id
            except Exception:
                errors.append(
                    self.env._(
                        "Row %(row)s, field '%(field)s': ref '%(ref)s' not found.",
                        row=row_num,
                        field=field_name,
                        ref=ref_attr,
                    )
                )
        elif eval_attr is not None:
            # Parse the eval expression using ast.literal_eval only -
            # never safe_eval - so an imported file can never run
            # arbitrary code, only literal Python values.
            try:
                vals[field_name] = ast.literal_eval(eval_attr)
            except (ValueError, SyntaxError) as e:
                errors.append(
                    self.env._(
                        "Row %(row)s, field '%(field)s': eval error: %(error)s",
                        row=row_num,
                        field=field_name,
                        error=str(e),
                    )
                )
        else:
            raw_text = field_elem.text or ""
            text = raw_text.strip()
            if field.type == "integer":
                try:
                    vals[field_name] = int(text) if text else 0
                except ValueError:
                    vals[field_name] = 0
            elif field.type in ("float", "monetary"):
                try:
                    vals[field_name] = float(text) if text else 0.0
                except ValueError:
                    vals[field_name] = 0.0
            elif field.type == "boolean":
                vals[field_name] = text.lower() in ("1", "true", "yes")
            elif field.type in ("text", "html"):
                # Preserve internal whitespace/indentation (e.g. CDATA
                # code blocks).
                vals[field_name] = raw_text.strip("\n")
            else:
                vals[field_name] = text

        return errors

    def _import_or_update_record(self, model_name, target_model, vals, id_attr):
        """Create or update a record based on id_attr (xml_id).

        Returns a tuple (success_flag, update_flag).
        """
        IrModelData = self.env["ir.model.data"]

        if id_attr:
            existing = self.env.ref(f"__export__.{id_attr}", raise_if_not_found=False)
            if existing:
                existing.write(vals)
                return False, True
            new_record = target_model.create(vals)
            IrModelData.create(
                {
                    "module": "__export__",
                    "name": id_attr,
                    "model": model_name,
                    "res_id": new_record.id,
                    "noupdate": False,
                }
            )
            return True, False

        target_model.create(vals)
        return True, False

    def _reopen(self):
        return {
            "type": "ir.actions.act_window",
            "res_model": self._name,
            "res_id": self.id,
            "view_mode": "form",
            "target": "new",
        }
