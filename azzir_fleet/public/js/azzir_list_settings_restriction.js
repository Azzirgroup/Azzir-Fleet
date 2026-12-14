// Copyright (c) 2026, Azzir and contributors
// Only "List Settings Manager" may reorder/hide/add columns via "List Settings"
// (core Frappe labels this "List Settings" or "Settings - {doctype}" depending on
// version) across the full sales and procurement cycle. Core otherwise exposes
// that menu item to any System Manager; Administrator implicitly holds EVERY
// role Frappe has (frappe.get_roles special-cases it), so it's blocked by name,
// not just by missing the role.
//
// This is global (app_include_js via the azzir_fleet bundle), not a per-doctype
// doctype_list_js file: it patches the shared ListView prototype's
// get_menu_items() once, at script-load time. That patch must land before the
// menu array is built -- which happens during the list view's own
// constructor/setup, well before settings.onload ever fires for whichever
// doctype's list the user opens first.
(function () {
	const LIST_SETTINGS_ROLE = "List Settings Manager";
	const RESTRICTED_DOCTYPES = new Set([
		// Sales cycle
		"Sales Order",
		"Delivery Note",
		"Sales Invoice",
		// Procurement cycle
		"Purchase Order",
		"Purchase Receipt",
		"Purchase Invoice",
		// Stock
		"Stock Entry",
	]);

	const ListView = frappe.views && frappe.views.ListView;
	if (!ListView || ListView.prototype.__azzir_list_settings_patched) return;

	const original_get_menu_items = ListView.prototype.get_menu_items;
	ListView.prototype.get_menu_items = function () {
		const items = (original_get_menu_items ? original_get_menu_items.call(this) : []) || [];
		if (!RESTRICTED_DOCTYPES.has(this.doctype) || !this.get_view_settings) return items;
		const allowed = frappe.session.user !== "Administrator" && frappe.user.has_role(LIST_SETTINGS_ROLE);
		if (allowed) return items;
		// Drop whichever entry get_view_settings() would have produced -- matched
		// by label (not position/reference) so this survives core renaming it.
		const blocked = this.get_view_settings();
		return items.filter((item) => !(blocked && item && item.label === blocked.label));
	};
	ListView.prototype.__azzir_list_settings_patched = true;
})();
