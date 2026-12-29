app_name = "azzir_fleet"
app_title = "Azzir Fleet"
app_publisher = "Azzir"
app_description = "Item code change tool with alias-aware search"
app_email = "azzirgrouplimited@gmail.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []



# Each item in the list will be shown as an app in the apps page / app switcher.
# This is what makes the Azzir Fleet workspaces (Sales, Procurement, HR,
# Accounting, Director) appear in the desk sidebar.
# The Azzir Sales frappe-ui frontend (/sales), shown as its own app with a logo
# on the apps screen / desktop.
add_to_apps_screen = [
	{
		"name": "azzir_fleet",
		"logo": "/assets/azzir_fleet/frontend/logo.svg",
		"title": "Azzir Sales",
		"route": "/sales",
		"has_permission": "azzir_fleet.sales_api.has_app_permission",
	}
]

# Every path under /sales renders the SPA shell; the Vue router takes over.
website_route_rules = [
	{"from_route": "/sales/<path:app_path>", "to_route": "sales"},
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/azzir_fleet/css/azzir_fleet.css"
# One content-hashed bundle (see public/js/azzir_fleet.bundle.js) so the desk
# scripts cache-bust on every build instead of going stale per device.
app_include_js = ["azzir_fleet.bundle.js"]

# include js, css files in header of web template
# web_include_css = "/assets/azzir_fleet/css/azzir_fleet.css"
# web_include_js = "/assets/azzir_fleet/js/azzir_fleet.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "azzir_fleet/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
	"Item": "public/js/item_codes.js",
	"Quotation": "public/js/quotation.js",
	"Sales Invoice": "public/js/sales_invoice.js",
	"Stock Entry": "public/js/stock_entry.js",
	"Delivery Note": "public/js/delivery_note.js",
	"Purchase Receipt": "public/js/purchase_receipt.js",
	"Purchase Invoice": "public/js/purchase_invoice.js",
	"Payment Entry": "public/js/payment_entry.js",
	"Expense Entry": "public/js/expense_entry.js",
	"Company": "public/js/company.js",
	"Warehouse": "public/js/warehouse.js",
	"User": "public/js/user.js",
}
doctype_list_js = {
	"Sales Invoice": "public/js/sales_invoice_list.js",
	"Delivery Note": "public/js/delivery_note_list.js",
}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "azzir_fleet/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
jinja = {
	"methods": [
		"azzir_fleet.alias.get_item_old_codes",
		"azzir_fleet.alias.get_item_previous_code",
		"azzir_fleet.alias.description_for_print",
		"azzir_fleet.stock_info.get_stock_tree",
		"azzir_fleet.stock_info.get_stock_branch",
	],
}

# Session
# ----------
# Cap concurrent logins per user (phone + desktop). Must NOT use System Settings
# .deny_multiple_sessions — that force-clears ALL other sessions.
on_session_creation = [
	"azzir_fleet.session.enforce_session_limit",
	# Route 'Sales Portal' users to /sales on login; others go to the desk.
	"azzir_fleet.session.route_portal_users_on_login",
]

# Adds a Description column to the standard Stock Balance report for everyone
# (monkey-patch applied once per worker, not a per-session cost).
boot_session = ["azzir_fleet.report_overrides.ensure_patched"]

# Installation
# ------------

# before_install = "azzir_fleet.install.before_install"
after_install = "azzir_fleet.setup.after_install"
after_migrate = "azzir_fleet.setup.after_migrate"

# Declarative desk sidebars (one desktop icon + own menu each): Sales,
# Procurement, HR, Accounting, Director. Shipped as JSON fixtures so they deploy
# reliably (imported on every migrate) instead of being created by runtime code.
fixtures = [
	{
		# Discount-limit approval gate: extends the existing Below Cost workflows
		# (Quotation / Sales Invoice) with a Discount Approver role + condition,
		# and ships two new workflows for Sales Order / POS Invoice. Shipped as
		# data so a fresh/live site gets the same workflow definitions on migrate.
		"dt": "Workflow",
		"filters": [
			[
				"name",
				"in",
				[
					"Quotation Below Cost Approval",
					"Sales Below Cost Approval",
					"Sales Order Discount Approval",
					"POS Invoice Discount Approval",
				],
			]
		],
	},
	{
		# Buy-from-sister custom fields shipped as data (JSON) so they deploy
		# reliably on every site — the runtime create_custom_fields step could
		# silently skip a doctype's batch, leaving the Supply Company / Supply
		# Warehouse fields missing on live. Covers the header + per-row fields on
		# Quotation / Sales Invoice and the intercompany link fields.
		"dt": "Custom Field",
		"filters": [
			[
				"name",
				"in",
				[
					"Quotation Item-azzir_row_from_sister",
					"Quotation Item-azzir_supply_company",
					"Quotation Item-azzir_supply_warehouse",
					"Sales Invoice-azzir_intercompany_delivery_note",
					"Sales Invoice-azzir_intercompany_sister_invoice",
					"Sales Invoice-azzir_intercompany_purchase_invoice",
					"Sales Invoice-azzir_intercompany_done",
					"Sales Invoice-azzir_intercompany_refs",
					"Sales Invoice Item-azzir_row_from_sister",
					"Sales Invoice Item-azzir_supply_company",
					"Sales Invoice Item-azzir_supply_warehouse",
					"Sales Invoice Item-azzir_sister_delivery_note",
					"Quotation-azzir_hide_part_no",
					"Sales Invoice-azzir_hide_part_no",
					"Purchase Order Item-azzir_row_to_target",
					"Purchase Order Item-azzir_target_company",
					"Purchase Order Item-azzir_target_warehouse",
					"Purchase Receipt-azzir_target_done",
					"Purchase Receipt-azzir_target_refs",
					"Purchase Receipt Item-azzir_row_to_target",
					"Purchase Receipt Item-azzir_target_company",
					"Purchase Receipt Item-azzir_target_warehouse",
					"Purchase Invoice-azzir_target_done",
					"Purchase Invoice-azzir_target_refs",
					"Purchase Invoice Item-azzir_row_to_target",
					"Purchase Invoice Item-azzir_target_company",
					"Purchase Invoice Item-azzir_target_warehouse",
					# Remark on the purchase docs (shipped as JSON so it deploys reliably).
					"Purchase Order-azzir_remark",
					"Purchase Receipt-azzir_remark",
					"Purchase Invoice-azzir_remark",
					# Stock Entry group-warehouse defaults.
					"Stock Entry-azzir_group_source_warehouse",
					"Stock Entry-azzir_group_target_warehouse",
					# Free-text Comments on the sales docs.
					"Quotation-azzir_comments",
					"Sales Invoice-azzir_comments",
					"Delivery Note-azzir_comments",
					# Hide-a-company-everywhere checkbox.
					"Company-azzir_hidden",
					# Sales Invoice delivery progress (top of form + list view).
					"Sales Invoice-azzir_delivery_status",
					"Sales Invoice-azzir_per_delivered",
					# Employee: receives sales-approval requests on WhatsApp.
					"Employee-azzir_approval_recipient",
					# Company: default 'All Warehouses' for the sales forms.
					"Company-azzir_default_all_warehouse",
					# Auto Email Report: per-report send time.
					"Auto Email Report-azzir_send_time",
					"Auto Email Report-azzir_last_sent_date",
					# User: home group warehouse -> auto-selects Stock Entry's group source.
					"User-azzir_home_group_warehouse",
					# Company: separate one-directional sister-supply flag.
					"Company-azzir_sister_supply_enabled",
					# Intercompany payment settlement.
					"Company-azzir_intercompany_clearing_account",
					"Payment Entry-azzir_paid_on_behalf_of_sister",
					"Payment Entry-azzir_sister_company",
					"Payment Entry-azzir_sister_invoice",
					"Payment Entry-azzir_sister_purchase_invoice",
					"Payment Entry-azzir_settlement_journal_entry",
					# Auto Buy For Sister Company on Purchase Orders.
					"Company-azzir_auto_buy_for_sister",
					# Cost Center opt-out of the warehouse_cc.py lock for Stock Entry.
					"Cost Center-azzir_permit_stock_entry",
					# Payment Type (Cash/Credit) on Sales Invoice -> auto-picks the
					# matching Payment Terms Template (due date).
					"Sales Invoice-payment_type",
					# Discount-exceeds-limit flag (discount_limits.py), drives the
					# Below Cost / Discount Approval Workflow's Request Approval gate.
					"Quotation-azzir_discount_exceeds_limit",
					"Sales Order-azzir_discount_exceeds_limit",
					"Sales Invoice-azzir_discount_exceeds_limit",
					"POS Invoice-azzir_discount_exceeds_limit",
				],
			]
		],
	},
	{
		# Exempt the auto-filled line cost_center from User Permission enforcement,
		# shipped as data so it deploys on every migrate (the after_migrate step can
		# be skipped on Frappe Cloud). Without this, a cost-centre-scoped sales user
		# can't submit an invoice whose line cost_center (e.g. 'ARUSHA - HPL') falls
		# outside their allowed set.
		"dt": "Property Setter",
		"filters": [
			[
				"name",
				"in",
				[
					"Quotation Item-cost_center-ignore_user_permissions",
					"Sales Invoice Item-cost_center-ignore_user_permissions",
					"Delivery Note Item-cost_center-ignore_user_permissions",
					# Editable, sticky Customer Name (drop fetch_from so a manual edit
					# survives; make it writable).
					"Quotation-customer_name-read_only",
					"Quotation-customer_name-fetch_from",
					"Sales Invoice-customer_name-read_only",
					"Sales Invoice-customer_name-fetch_from",
					"Delivery Note-customer_name-read_only",
					"Delivery Note-customer_name-fetch_from",
					# Per-row Source/Target Warehouse locked on Stock Entry items.
					"Stock Entry Detail-s_warehouse-read_only",
					"Stock Entry Detail-t_warehouse-read_only",
					"Stock Entry Detail-s_warehouse-read_only_depends_on",
					"Stock Entry Detail-t_warehouse-read_only_depends_on",
					# Group-warehouse Stock Entry: hide the default source/target, Item first.
					"Stock Entry-from_warehouse-hidden",
					"Stock Entry-to_warehouse-hidden",
					"Stock Entry Detail-main-field_order",
				],
			]
		],
	},
	{
		# Pickup Slip print format shipped as data so it always deploys — the code
		# path (setup_print_formats on migrate) can abort on an earlier format and
		# skip it. Fixtures import before after_migrate, so the new HTML lands
		# regardless.
		"dt": "Print Format",
		"filters": [["name", "in", ["Pickup Slip"]]],
	},
	{
		# Role home dashboards, shipped as data (JSON) — synced BEFORE the sidebars
		# so the sidebar 'Home' links resolve. Only names that don't clash with
		# ERPNext/HRMS defaults (Accounting/HR reuse those existing workspaces).
		"dt": "Workspace",
		"filters": [["name", "in", ["Sales", "Procurement", "Director", "Warehouse Ops"]]],
	},
	{
		# "Azzir Fleet" is a hidden suppressor (only a section break, so it doesn't
		# render) — it stops Frappe from auto-generating a cluttered module sidebar,
		# leaving ONLY the 5 icons. Each role sidebar carries a 'Home' link to its
		# workspace.
		"dt": "Workspace Sidebar",
		"filters": [["name", "in", ["Sales", "Procurement", "HR", "Accounting", "Director", "Warehouse", "Azzir Fleet"]]],
	},
]

# Uninstallation
# ------------

# before_uninstall = "azzir_fleet.uninstall.before_uninstall"
# after_uninstall = "azzir_fleet.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "azzir_fleet.utils.before_app_install"
# after_app_install = "azzir_fleet.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "azzir_fleet.utils.before_app_uninstall"
# after_app_uninstall = "azzir_fleet.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "azzir_fleet.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# Procurement users see only the documents they created; the 'Azzir Procurement
# Overseer' role (or Purchase Manager / System Manager) sees all.
permission_query_conditions = {
	dt: "azzir_fleet.procurement.get_permission_query_conditions"
	for dt in (
		"Material Request",
		"Request for Quotation",
		"Supplier Quotation",
		"Purchase Order",
		"Purchase Receipt",
		"Purchase Invoice",
	)
}
# Owner-scoping for sales documents, opt-in via the 'Document Creator' role:
# a holder sees ONLY the Quotations / Sales Invoices / Delivery Notes they
# created (desk list views, reports, and opening a doc by URL) — the same rule
# the /sales portal applies. 'Azzir Sales Overseer' / 'System Manager' override
# it and still see everything.
permission_query_conditions["Quotation"] = "azzir_fleet.sales_api.get_permission_query_conditions"
# Sales Invoice / Delivery Note also let a Document Creator see intercompany (sister)
# documents raised to an internal customer, so a branch's staff can see the invoices /
# delivery notes auto-created for their branch.
permission_query_conditions["Sales Invoice"] = "azzir_fleet.sales_api.get_permission_query_conditions_sales"
permission_query_conditions["Delivery Note"] = "azzir_fleet.sales_api.get_permission_query_conditions_sales"
# A Company ticked `azzir_hidden` is removed from every Company list / link field /
# report filter (System Managers still see it, to un-hide it).
permission_query_conditions["Company"] = "azzir_fleet.company_visibility.get_permission_query_conditions"

has_permission = {
	dt: "azzir_fleet.procurement.has_permission"
	for dt in (
		"Material Request",
		"Request for Quotation",
		"Supplier Quotation",
		"Purchase Order",
		"Purchase Receipt",
		"Purchase Invoice",
	)
}
has_permission.update(
	{
		dt: "azzir_fleet.sales_api.has_permission"
		for dt in ("Quotation", "Sales Invoice", "Delivery Note")
	}
)

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Item": {
		"validate": "azzir_fleet.item_codes.validate",
		"on_update": "azzir_fleet.item_codes.on_update",
		"after_rename": "azzir_fleet.item_codes.after_rename",
	},
	# A user's Company field (azzir_company) becomes their default company, so new
	# Quotations / Sales Invoices auto-fill it (desk + /sales portal).
	"User": {
		"on_update": "azzir_fleet.company_default.sync_user_company",
	},
	# Mirror the Employee 'Cost Centers' table into User Permissions so the
	# linked user only sees data for their cost center(s); none = sees all.
	"Employee": {
		"on_update": [
			"azzir_fleet.employee_permissions.sync_cost_center_permissions",
			# Linked user's default company = the employee's company (auto-fills
			# Quotation / Sales Invoice).
			"azzir_fleet.company_default.sync_employee_company",
		],
		"on_trash": "azzir_fleet.employee_permissions.clear_cost_center_permissions",
	},
	# Maker-checker: the creator of a Stock Entry draft cannot submit it.
	"Stock Entry": {
		"validate": "azzir_fleet.warehouse_cc.enforce_warehouse_selection",
		"before_submit": [
			"azzir_fleet.stock_entry_approval.block_self_submit",
			"azzir_fleet.stock_entry_approval.block_transit_self_receive",
		]
	},
	# Maximum Order Qty — buying documents
	"Material Request": {"validate": "azzir_fleet.qty_limits.validate_buying"},
	"Purchase Order": {
		"validate": [
			"azzir_fleet.qty_limits.validate_buying",
			"azzir_fleet.purchase_cycle.auto_target_from_sister",
			"azzir_fleet.purchase_cycle.default_target_rows",
			# Below Minimum Order Qty -> flag (drives the approval workflow).
			"azzir_fleet.qty_limits.flag_below_min_qty",
		]
	},
	"Purchase Invoice": {
		"before_validate": "azzir_fleet.intercompany.apply_intercompany_discount",
		"validate": [
			"azzir_fleet.qty_limits.validate_buying",
			"azzir_fleet.purchase_invoice.validate_unique_bill_no",
			"azzir_fleet.purchase_cycle.default_target_rows",
		],
		# Buy-for-another-company: transfer received stock to the target company
		# (only when Update Stock is on — checked inside the handler).
		"on_submit": "azzir_fleet.purchase_cycle.process_target_transfer",
	},
	"Purchase Receipt": {
		"before_validate": "azzir_fleet.intercompany.apply_intercompany_discount",
		"validate": [
			"azzir_fleet.warehouse_cc.enforce_warehouse_selection",
			"azzir_fleet.qty_limits.validate_buying",
			"azzir_fleet.purchase_cycle.default_target_rows",
		],
		"on_submit": "azzir_fleet.purchase_cycle.process_target_transfer",
	},
	# Maximum Sales Qty — selling documents.
	# apply_vat_option runs LAST on validate (after ERPNext re-applies default taxes).
	"Quotation": {
		"before_validate": "azzir_fleet.customer_name.capture_override",
		"validate": [
			# Warehouse selection scoped to the user's cost centre (server guarantee).
			"azzir_fleet.warehouse_cc.enforce_warehouse_selection",
			# Buy-from-sister: default the row supply company/warehouse from the header
			# and point each row at its sister's landing warehouse (same as Sales Invoice),
			# so the Quotation shows the landing warehouse too.
			"azzir_fleet.intercompany_sale.set_landing_warehouse",
			"azzir_fleet.warehouse.require_warehouse_for_stock",
			"azzir_fleet.qty_limits.validate_selling",
			"azzir_fleet.discount_limits.flag_discount_exceeds_limit",
			"azzir_fleet.discount_limits.enforce_approver_scope",
			"azzir_fleet.quotation.set_quotation_validity",
			"azzir_fleet.vat.apply_vat_option",
			"azzir_fleet.below_cost.flag_below_cost",
			"azzir_fleet.below_cost.set_previous_price",
			"azzir_fleet.customer_name.restore_override",
		],
		"before_submit": "azzir_fleet.discount_limits.check_discount_approval",
		# Sent-for-approval -> WhatsApp the approval recipients (desk + /sales).
		"on_update": "azzir_fleet.approval_notify.notify_pending_approval",
	},
	"Supplier Quotation": {
		"validate": [
			"azzir_fleet.qty_limits.validate_buying",
			"azzir_fleet.quotation.set_quotation_validity",
		]
	},
	"Sales Order": {
		"validate": [
			"azzir_fleet.qty_limits.validate_selling",
			"azzir_fleet.discount_limits.flag_discount_exceeds_limit",
			"azzir_fleet.discount_limits.enforce_approver_scope",
			"azzir_fleet.vat.apply_vat_option",
		],
		"before_submit": "azzir_fleet.discount_limits.check_discount_approval",
	},
	"Delivery Note": {
		"before_validate": "azzir_fleet.customer_name.capture_override",
		"validate": [
			"azzir_fleet.warehouse_cc.enforce_warehouse_selection",
			"azzir_fleet.qty_limits.validate_selling",
			"azzir_fleet.vat.apply_vat_option",
			"azzir_fleet.customer_name.restore_override",
			"azzir_fleet.warehouse.require_warehouse_for_stock",
		],
		# Refresh the linked Sales Invoice's delivery % / status after a delivery.
		# A RETURN delivery note is the point the physical stock is actually back --
		# that's when a sister-sourced sale's transfer gets reversed (not on the
		# Credit Note's own submit, which has no physical stock to send back yet).
		"on_submit": [
			"azzir_fleet.delivery_status.refresh_from_delivery_note",
			"azzir_fleet.intercompany_sale.process_sister_return_delivery",
		],
		"on_cancel": "azzir_fleet.delivery_status.refresh_from_delivery_note",
		# Sent-for-approval -> WhatsApp the approval recipients (desk + /sales).
		"on_update": "azzir_fleet.approval_notify.notify_pending_approval",
	},
	"Sales Invoice": {
		"before_insert": "azzir_fleet.sales_invoice.set_naming_series_by_company",
		"before_validate": [
			"azzir_fleet.customer_name.capture_override",
			# Payment Type (Cash/Credit) -> matching Payment Terms Template, before
			# ERPNext's own validate() builds the Payment Schedule from it.
			"azzir_fleet.payment_type.set_payment_terms_from_type",
		],
		"validate": [
			"azzir_fleet.warehouse_cc.enforce_warehouse_selection",
			# Auto buy-from-sister (only at submit): if a line's warehouse is short and
			# the company opted in, flag the row from a branch-matched sister BEFORE the
			# landing warehouse is assigned below.
			"azzir_fleet.auto_sister.auto_source_from_sister",
			"azzir_fleet.intercompany_sale.set_landing_warehouse",
			# Header Cost Center, when not already set: from the first item row's
			# FINAL warehouse (after the sister routing above has resolved it — a
			# manual pick, the 'All Warehouses' resolver, or an auto-purchase landing
			# warehouse all land here the same way), walking up its parent chain until
			# one carries a cost centre.
			"azzir_fleet.warehouse_cc.set_header_cost_center_from_first_item",
			# Keep every item row's Cost Center forced to match the header, on EVERY
			# save — not a one-time fill.
			"azzir_fleet.warehouse_cc.sync_item_cost_centers_to_header",
			# Same for every Taxes and Charges row — a blank one otherwise gets
			# defaulted to the company's own Cost Center instead of the invoice's.
			"azzir_fleet.warehouse_cc.sync_tax_cost_centers_to_header",
			"azzir_fleet.warehouse.require_warehouse_for_stock",
			"azzir_fleet.qty_limits.validate_selling",
			"azzir_fleet.qty_limits.validate_sales_stock",
			"azzir_fleet.discount_limits.flag_discount_exceeds_limit",
			"azzir_fleet.discount_limits.enforce_approver_scope",
			"azzir_fleet.vat.apply_vat_option",
			"azzir_fleet.below_cost.flag_below_cost",
			"azzir_fleet.below_cost.set_previous_price",
			"azzir_fleet.customer_name.restore_override",
			"azzir_fleet.delivery_status.apply",
			"azzir_fleet.sales_invoice_filters.sync_is_sales_invoice",
		],
		"before_submit": [
			"azzir_fleet.intercompany_sale.process_sister_purchase",
			"azzir_fleet.stock_reservation.check_stock_reservation",
			"azzir_fleet.discount_limits.check_discount_approval",
		],
		"on_submit": [
			"azzir_fleet.sales_invoice.mark_quotation_invoiced",
			# A return Credit Note against a sister-sourced sale is itself the
			# complete trigger to reverse the sister transfer -- no separate
			# Delivery Note step. No-ops for a non-return / non-sister invoice.
			"azzir_fleet.intercompany_sale.process_sister_return_credit_note",
		],
		"before_cancel": "azzir_fleet.intercompany_sale.process_sister_sale_cancel_predelete",
		"on_cancel": [
			"azzir_fleet.sales_invoice.unmark_quotation_invoiced",
			"azzir_fleet.intercompany_sale.process_sister_sale_cancel",
		],
		# Sent-for-approval -> WhatsApp the approval recipients (desk + /sales).
		"on_update": "azzir_fleet.approval_notify.notify_pending_approval",
	},
	"POS Invoice": {
		"validate": [
			"azzir_fleet.qty_limits.validate_selling",
			"azzir_fleet.discount_limits.flag_discount_exceeds_limit",
			"azzir_fleet.discount_limits.enforce_approver_scope",
		],
		"before_submit": "azzir_fleet.discount_limits.check_discount_approval",
	},
	# Paid On Behalf Of Sister Company: redirect the cash to the Intercompany Clearing
	# Account, then settle the sister's real invoice with a Journal Entry on submit.
	"Payment Entry": {
		"before_validate": "azzir_fleet.intercompany_payment.before_validate",
		"on_submit": "azzir_fleet.intercompany_payment.on_submit",
		"on_cancel": "azzir_fleet.intercompany_payment.on_cancel",
	},
	# Monthly Budget control (Warn/Stop). JE covers Expense Entry too.
	"Journal Entry": {
		"validate": [
			"azzir_fleet.azzir_fleet.doctype.monthly_budget.monthly_budget.check_journal_entry_budget",
			"azzir_fleet.tax_calc.compute_journal_entry_tax",
		]
	},
	"Expense Entry": {
		"before_validate": "azzir_fleet.intercompany_expense.before_validate",
		"validate": "azzir_fleet.tax_calc.compute_expense_entry_tax",
		"on_submit": "azzir_fleet.intercompany_expense.on_submit",
		"on_cancel": "azzir_fleet.intercompany_expense.on_cancel",
	},
}

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"azzir_fleet.tasks.all"
# 	],
# 	"daily": [
# 		"azzir_fleet.tasks.daily"
# 	],
# 	"hourly": [
# 		"azzir_fleet.tasks.hourly"
# 	],
# 	"weekly": [
# 		"azzir_fleet.tasks.weekly"
# 	],
# 	"monthly": [
# 		"azzir_fleet.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "azzir_fleet.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "azzir_fleet.custom.task.CustomTaskMixin"
# }

# Keep Product Bundle components on the Sales Invoice even when Update Stock is OFF.
override_doctype_class = {
	"Sales Invoice": "azzir_fleet.overrides.AzzirSalesInvoice",
	# Allow ordering below Minimum Order Qty (flagged + approval workflow instead).
	"Purchase Order": "azzir_fleet.overrides.AzzirPurchaseOrder",
	# Per-report Send At time (honoured by the scheduler below).
	"Auto Email Report": "azzir_fleet.auto_email_time.AzzirAutoEmailReport",
}

# Send time-scheduled Auto Email Reports close to their chosen time (every 15 minutes).
scheduler_events = {
	"cron": {
		"*/15 * * * *": ["azzir_fleet.auto_email_time.send_timed_reports"],
	},
}

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
	"frappe.desk.search.search_link": "azzir_fleet.alias.search_link",
	"erpnext.selling.page.point_of_sale.point_of_sale.get_items": "azzir_fleet.pos.get_items",
	"frappe.desk.reportview.get": "azzir_fleet.listview.get",
	"frappe.desk.reportview.get_list": "azzir_fleet.listview.get_list",
	"frappe.desk.reportview.get_count": "azzir_fleet.listview.get_count",
	"erpnext.controllers.queries.item_query": "azzir_fleet.alias.item_query",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
#
# A Purchase Receipt must not be raised straight off a Purchase Order. The toolbar
# button is removed client-side (public/js/azzir_purchase.js); this shuts the OTHER
# path — the '+' the Connections section renders next to each linked doctype.
override_doctype_dashboards = {
	"Purchase Order": "azzir_fleet.purchase_cycle.purchase_order_dashboard",
}

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# Server-side, bulletproof redirect of Sales Portal users off the desk (/app) to
# /sales — runs before any desk page renders, so it works regardless of login path
# (fresh login, Frappe Cloud SSO landing on /app, bookmark, or a stale desk shell).
before_request = ["azzir_fleet.session.redirect_portal_users_off_desk"]
# after_request = ["azzir_fleet.utils.after_request"]

# Job Events
# ----------
# before_job = ["azzir_fleet.utils.before_job"]
# after_job = ["azzir_fleet.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"azzir_fleet.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
export_python_type_annotations = True

# Require all whitelisted methods to have type annotations
require_type_annotated_api_methods = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

