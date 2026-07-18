/** "Import XML" cog menu item.
 *
 * The button lives in the "cogMenu" registry - the same extension point
 * core itself uses to add "Import records" to every list/kanban view (see
 * `base_import/static/src/import_records/import_records.js`, a module this
 * one already depends on). Registering into `cogMenu` is what "mekanisme
 * ekstensi control panel 19.0" means in practice: the item then shows up
 * automatically in the control panel's Actions ("gear") dropdown of every
 * list, kanban, and form view - `web.ListView`, `web.KanbanView`, and
 * `web.FormView` all render `<CogMenu/>` in their
 * "control-panel-additional-actions" slot - without patching the shared
 * `ControlPanel` component itself.
 */
import {Component} from "@odoo/owl";
import {DropdownItem} from "@web/core/dropdown/dropdown_item";
import {STATIC_ACTIONS_GROUP_NUMBER} from "@web/search/action_menus/action_menus";
import {_t} from "@web/core/l10n/translation";
import {registry} from "@web/core/registry";
import {useService} from "@web/core/utils/hooks";
import {user} from "@web/core/user";

const cogMenuRegistry = registry.category("cogMenu");

export class ImportXmlMenu extends Component {
    static template = "ssi_import_xml.ImportXmlMenu";
    static components = {DropdownItem};
    static props = {};

    setup() {
        this.action = useService("action");
    }

    /**
     * Open the Import XML wizard as an ad-hoc act_window, targeting the
     * model of the view the item was clicked from. The active model is
     * read from the component environment (`env.searchModel`, populated
     * by `WithSearch` for every view), never from the URL hash like in
     * Odoo 14.
     */
    onClickImportXml() {
        const {resModel} = this.env.searchModel;
        this.action.doAction({
            type: "ir.actions.act_window",
            name: _t("Import XML"),
            res_model: "import_xml",
            view_mode: "form",
            views: [[false, "form"]],
            target: "new",
            context: {default_model_name: resModel},
        });
    }
}

export const importXmlMenuItem = {
    Component: ImportXmlMenu,
    groupNumber: STATIC_ACTIONS_GROUP_NUMBER,
    // Visibility is gated on the "Administration / Settings" access level
    // (base.group_system), read from the component environment - not from
    // the legacy session global (`session.is_admin`) used in Odoo 14.
    isDisplayed: () => user.isAdmin,
};

cogMenuRegistry.add("import-xml-menu", importXmlMenuItem, {sequence: 15});
