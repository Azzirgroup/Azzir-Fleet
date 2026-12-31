import { call } from 'frappe-ui'

export const getList = (doctype, opts = {}) =>
  call('frappe.client.get_list', {
    doctype,
    fields: opts.fields || ['name'],
    filters: opts.filters || {},
    order_by: opts.order_by || 'modified desc',
    limit_page_length: opts.limit || 50,
    limit_start: opts.start || 0,
  })

export const getCount = (doctype, filters = {}) =>
  call('frappe.client.get_count', { doctype, filters })

// Sales lists are scoped server-side: a salesperson only sees the documents they
// created; holders of an overseer role see all. Same shape as getList.
export const salesList = (doctype, opts = {}) =>
  call('azzir_fleet.sales_api.sales_list', {
    doctype,
    fields: opts.fields || ['name'],
    filters: opts.filters || {},
    order_by: opts.order_by || 'modified desc',
    limit_page_length: opts.limit || 100,
    limit_start: opts.start || 0,
    part_number: opts.part_number || undefined,
  })

// Whether the current user may create a doctype (gates the frontend's New /
// create-next buttons, e.g. Delivery Note is permission-based).
export const canCreateDoc = (doctype) =>
  call('azzir_fleet.sales_api.can_create', { doctype })

// Edit/Cancel/Amend permissions on a specific document (ERPNext role permissions).
export const actionPerms = (doctype, name) =>
  call('azzir_fleet.sales_api.action_perms', { doctype, name })
export const cancelSalesDoc = (doctype, name) =>
  call('azzir_fleet.sales_api.cancel_sales_doc', { doctype, name })
export const amendSalesDoc = (doctype, name) =>
  call('azzir_fleet.sales_api.amend_sales_doc', { doctype, name })

export const getDoc = (doctype, name) =>
  call('frappe.client.get', { doctype, name })

export const insertDoc = (doc) => call('frappe.client.insert', { doc })

export const submitDoc = (doc) => call('frappe.client.submit', { doc })

// Submit a sales document THROUGH its workflow when one is active (so a below-cost
// sale routes to "Request Approval" instead of going straight out). Falls back to a
// plain submit when no workflow is active. Returns {name, docstatus, workflow_state,
// below_cost, message}.
export const submitSalesDoc = (doctype, name) =>
  call('azzir_fleet.sales_api.submit_sales_doc', { doctype, name })

// Workflow-aware actions for the view page: what the current user may do now
// (Approve / Reject / Submit / Request Approval) and applying one.
// Warehouses the current user may pick (cost-center scoped); null = unrestricted.
export const myAllowedWarehouses = (company) =>
  call('azzir_fleet.warehouse_cc.my_allowed_warehouses', { company })

// The warehouse to auto-fill for an item (the user's cost-centre warehouse that holds
// it); null when the user is unrestricted or has none.
export const userWarehouseForItem = (item_code, company) =>
  call('azzir_fleet.warehouse_cc.user_warehouse_for_item', { item_code, company })

// Broad item search for the "Add multiple" picker (code / name / description / old code).
export const itemMultiSearch = (txt, start = 0, page_len = 50) =>
  call('azzir_fleet.alias.item_multi_search', { txt, start, page_len })

// Customer edit (sales officers completing incomplete customers).
export const getCustomer = (name) => call('azzir_fleet.sales_api.get_customer', { name })
export const saveCustomer = (name, data) => call('azzir_fleet.sales_api.save_customer', { name, data })

export const workflowActions = (doctype, name) =>
  call('azzir_fleet.sales_api.workflow_actions', { doctype, name })
export const applyWorkflowAction = (doctype, name, action) =>
  call('azzir_fleet.sales_api.apply_workflow_action', { doctype, name, action })

// azzir_fleet backend helpers
export const stockTree = (item_code, groups_only = 0) =>
  call('azzir_fleet.stock_info.get_stock_tree', { item_code, exclude_invoice: '', groups_only })

export const salesDefaults = () => call('azzir_fleet.sales_api.get_defaults')
export const userCanBuySister = () => call('azzir_fleet.intercompany_sale.user_can_buy_from_sister')
// Default sister source for a 'From sister' line: the configured default company +
// the child warehouse (under the configured group) with the most stock of the item.
export const sisterDefaultForItem = (item_code) =>
  call('azzir_fleet.intercompany_sale.sister_default_for_item', { item_code })
// "All Warehouses" picker: pick one of our own company's GROUP warehouses; the backend
// resolves it to our concrete leaf (using a branch-matched sister that holds the stock).
export const resolveAllWarehouses = (item_code, group, company) =>
  call('azzir_fleet.intercompany_sale.resolve_all_warehouses', { item_code, group, company })
// The company's default 'All Warehouses' value (auto-selected + locked on the sales forms).
export const companyDefaultAllWh = (company) =>
  call('azzir_fleet.sales_api.company_default_all_warehouse', { company })
export const dashboardStats = () => call('azzir_fleet.sales_api.dashboard_stats')
export const itemDetails = (item_code, customer, company, price_list, qty = 1) =>
  call('azzir_fleet.sales_api.item_details', { item_code, customer, company, price_list, qty })
export const makeNext = (source_doctype, source_name, target) =>
  call('azzir_fleet.sales_api.make_next', { source_doctype, source_name, target })
// Current user's effective discount limit % (0 = unrestricted) -- powers the dialog's
// "Send for Approval" button preview only; the server is authoritative on save.
export const myDiscountLimit = (owner) =>
  call('azzir_fleet.discount_limits.my_discount_limit', { owner })
export const saveDoc = (doc) => call('frappe.client.save', { doc })

export const fmt = (n, currency) => {
  const v = Number(n || 0)
  const s = v.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
  return currency ? `${currency} ${s}` : s
}
