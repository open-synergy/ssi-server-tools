.. image:: https://img.shields.io/badge/licence-AGPL--3-blue.svg
   :target: http://www.gnu.org/licenses/agpl-3.0-standalone.html
   :alt: License: AGPL-3

==========
Import XML
==========

``ssi_import_xml`` adds an **Import XML** button to the backend control
panel. Clicking it opens a wizard where an administrator can upload an
``.xml`` file to bulk create or update records on the model currently
being viewed.

The XML file follows the same structure as regular Odoo data files:

.. code-block:: xml

    <?xml version="1.0" encoding="utf-8"?>
    <odoo>
        <data>
            <record id="contact_alice" model="res.partner">
                <field name="name">Alice</field>
                <field name="email">alice@example.com</field>
                <field name="is_company" eval="False"/>
            </record>
            <record id="contact_bob" model="res.partner">
                <field name="name">Bob</field>
                <field name="country_id" ref="base.id"/>
            </record>
        </data>
    </odoo>

Supported ``<record>`` attributes:

* **id** *(optional)* - identifier used to track the record through
  ``ir.model.data`` under the ``__export__`` module, so re-running the
  same file updates the record instead of duplicating it.
* **model** *(optional)* - overrides the model of the view the wizard
  was opened from for that particular record.

Supported ``<field>`` attributes:

* **name** *(required)* - technical field name on the target model.
  Unknown fields are ignored.
* *(text content)* - plain value, automatically coerced to
  integer/float/monetary/boolean/text/html based on the field type.
* **ref** - XML ID of a related record; resolved through ``env.ref()``
  and its database id used as the value (for Many2one fields).
* **eval** - a Python literal (parsed with ``ast.literal_eval``, never
  executed) used as the value.

Each ``<record>`` is imported inside its own savepoint, so a single
invalid row is reported as an error without preventing the rest of the
file from being imported.


Installation
============

To install this module, you need to:

1.  Clone the branch 19.0 of the repository https://github.com/open-synergy/ssi-server-tools
2.  Add the path to this repository in your configuration (addons-path)
3.  Update the module list (Must be on developer mode)
4.  Go to menu *Apps -> Apps -> Main Apps*
5.  Search For *Import XML*
6.  Install the module


Bug Tracker
===========

Bugs are tracked on `GitHub Issues
<https://github.com/open-synergy/ssi-server-tools/issues>`_. In case of trouble, please
check there if your issue has already been reported. If you spotted it first,
help us smash it by providing detailed and welcomed feedback.


Credits
=======

Contributors
------------

* Andhitia Rama <andhitia.r@gmail.com>

Maintainer
----------

.. image:: https://simetri-sinergi.id/logo.png
   :alt: PT. Simetri Sinergi Indonesia
   :target: https://simetri-sinergi.id

This module is maintained by the PT. Simetri Sinergi Indonesia.
