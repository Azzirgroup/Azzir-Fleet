# Copyright (c) 2026, Azzir and contributors
# For license information, please see license.txt
"""Reorder Level Cumulative Report — same idea as Reorder Level Report, but the
stock figure is the item's TOTAL across EVERY warehouse, with no per-warehouse
breakdown: one row per item, not one row per item/warehouse.

It is also not scoped to one company by default — the total is summed across
ALL companies' warehouses. Company is only an OPTIONAL filter, for narrowing
to one company when that's what's needed; leave it blank for the true global
picture across the whole business.

A Below-Minimum item drops off once there's an open PURCHASE ORDER for it
(not a Purchase Invoice — simply having ordered it is enough here, before it's
even been received or billed), within the Reordered-Within window.

The Item filter is alias-aware: type a current OR an alternative (old) part
number and it resolves to the live item (via azzir_fleet.alias)."""

import frappe
from frappe import _
from frappe.utils import add_days, flt, strip_html, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	return get_columns(), get_rows(filters)


def _item_filter(filters):
	"""The chosen items (alias-aware): each picked value is already a live Item
	code, but we also resolve anything that is an old/alternative code, just in
	case."""
	raw = filters.get("items")
	if isinstance(raw, str):
		raw = frappe.parse_json(raw) if raw.strip().startswith("[") else [raw]
	codes = []
	from azzir_fleet.alias import resolve_code

	for c in raw or []:
		if not c:
			continue
		hit = resolve_code(c)
		codes.append(hit["item"] if hit else c)
	return list(dict.fromkeys(codes))


def get_rows(filters):
	# 1) Items with a Minimum or Maximum Order Qty configured (optionally the ones
	#    picked in the Item filter).
	item_conds = {"disabled": 0, "is_stock_item": 1}
	picked = _item_filter(filters)
	if picked:
		item_conds["name"] = ["in", picked]
	items = frappe.get_all(
		"Item",
		filters=item_conds,
		fields=["name", "item_name", "description", "min_order_qty", "max_order_qty"],
	)
	if not items:
		return []
	meta = {i.name: i for i in items}
	codes = list(meta)

	# 1b) Selling price per item — the rate on the default Selling Price List, falling
	#     back to the item's Standard Selling Rate. Shown as a reference column.
	selling_price = {}
	spl = frappe.db.get_single_value("Selling Settings", "selling_price_list")
	if spl:
		for p in frappe.get_all(
			"Item Price",
			filters={"price_list": spl, "item_code": ["in", codes]},
			fields=["item_code", "price_list_rate"],
		):
			if flt(p.price_list_rate):
				selling_price.setdefault(p.item_code, flt(p.price_list_rate))
	missing = [c for c in codes if c not in selling_price]
	if missing:
		for it in frappe.get_all("Item", filters={"name": ["in", missing]}, fields=["name", "standard_rate"]):
			if flt(it.standard_rate):
				selling_price[it.name] = flt(it.standard_rate)

	# 2) Stock per item, summed across EVERY warehouse of EVERY company — a single
	#    global total per item. Company/warehouse filters are optional narrowing,
	#    not the default scope.
	conds = ["b.item_code in %(codes)s", "w.is_group = 0", "w.disabled = 0"]
	vals = {"codes": tuple(codes)}
	if filters.get("warehouse"):
		conds.append("b.warehouse = %(wh)s")
		vals["wh"] = filters.warehouse
	if filters.get("company"):
		conds.append("w.company = %(co)s")
		vals["co"] = filters.company
	bins = frappe.db.sql(
		"""select b.item_code, sum(b.actual_qty) q
		   from `tabBin` b join `tabWarehouse` w on w.name = b.warehouse
		   where {c} group by b.item_code""".format(c=" and ".join(conds)),
		vals,
		as_dict=True,
	)
	total_qty = {b.item_code: flt(b.q) for b in bins}

	# 3) Economy stock per item = on submitted, not-yet-received POs, same scope
	#    as the stock total above.
	eco_conds = [
		"poi.item_code in %(codes)s",
		"po.docstatus = 1",
		"po.status not in ('Closed', 'Completed', 'Delivered')",
	]
	eco_vals = {"codes": tuple(codes)}
	if filters.get("warehouse"):
		eco_conds.append("poi.warehouse = %(wh)s")
		eco_vals["wh"] = filters.warehouse
	if filters.get("company"):
		eco_conds.append("po.company = %(co)s")
		eco_vals["co"] = filters.company
	economy = {}
	for e in frappe.db.sql(
		"""select poi.item_code, sum(greatest(0, poi.qty - poi.received_qty)) as on_order
		   from `tabPurchase Order Item` poi
		   join `tabPurchase Order` po on po.name = poi.parent
		   where {c} group by poi.item_code""".format(c=" and ".join(eco_conds)),
		eco_vals,
		as_dict=True,
	):
		economy[e.item_code] = flt(e.on_order)

	# 4) Below-Minimum items drop off once a PURCHASE ORDER has been raised for them —
	#    ordering it is enough here, it doesn't need to have been received or billed
	#    yet. Scoped to the same optional company filter as the stock total; with no
	#    company filter, an open PO in ANY company clears it. 0 days = any open PO ever.
	reordered = set()
	if not filters.get("show_reordered"):
		days = int(filters.get("reordered_within_days") or 0)
		po_conds = ["po.docstatus in (0, 1)"]
		po_vals = {"codes": tuple(codes)}
		if days > 0:
			po_conds.append("po.transaction_date >= %(cutoff)s")
			po_vals["cutoff"] = add_days(today(), -days)
		if filters.get("company"):
			po_conds.append("po.company = %(co)s")
			po_vals["co"] = filters.company
		reordered = {
			r.item_code
			for r in frappe.db.sql(
				"""select distinct poi.item_code from `tabPurchase Order Item` poi
				   join `tabPurchase Order` po on po.name = poi.parent
				   where poi.item_code in %(codes)s and {c}""".format(c=" and ".join(po_conds)),
				po_vals,
				as_dict=True,
			)
		}

	below_label, above_label = _("Below Minimum"), _("Above Maximum")

	# 5) One row per item — an item with no Bin rows anywhere (never
	#    received/issued) naturally totals 0.0 here, so it's already covered
	#    without the separate "zero stock" pass the per-warehouse report needs.
	rows = []
	for item_code in codes:
		im = meta[item_code]
		mn, mx = flt(im.min_order_qty), flt(im.max_order_qty)
		total = flt(total_qty.get(item_code, 0.0))
		below = (total < mn) if mn > 0 else (total <= 0)
		above = mx > 0 and total > mx
		if not (below or above):
			continue  # overall stock is within the [min, max] band — fine
		if below and not above and item_code in reordered:
			continue  # already has an open Purchase Order
		rows.append(
			{
				"item_code": item_code,
				"part_number": item_code,
				"item_name": im.item_name,
				"description": (strip_html(im.description or "").strip() or im.item_name),
				"min_order_qty": mn,
				"max_order_qty": mx,
				"total_qty": total,
				"selling_price": selling_price.get(item_code, 0.0),
				"economy_stock": economy.get(item_code, 0.0),
				"status": below_label if below else above_label,
				"variance": (mn - total) if below else (total - mx),
			}
		)

	# 6) Below-minimum first, largest shortfall/excess first.
	rows.sort(key=lambda x: (x["status"] != below_label, -x["variance"]))
	return rows


def get_columns():
	return [
		{"label": _("Part Number"), "fieldname": "part_number", "fieldtype": "Data", "width": 150},
		{"label": _("Item Name"), "fieldname": "item_name", "fieldtype": "Data", "width": 200},
		{"label": _("Description"), "fieldname": "description", "fieldtype": "Data", "width": 260},
		{"label": _("Min Order Qty"), "fieldname": "min_order_qty", "fieldtype": "Float", "width": 110},
		{"label": _("Max Order Qty"), "fieldname": "max_order_qty", "fieldtype": "Float", "width": 110},
		{"label": _("Total Qty (All Warehouses)"), "fieldname": "total_qty", "fieldtype": "Float", "width": 170},
		{"label": _("Selling Price"), "fieldname": "selling_price", "fieldtype": "Currency", "width": 120},
		{"label": _("Economy Stock"), "fieldname": "economy_stock", "fieldtype": "Float", "width": 120},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 150},
		{"label": _("Variance"), "fieldname": "variance", "fieldtype": "Float", "width": 100},
	]
