# Copyright (c) 2026, Azzir and contributors
# For license information, please see license.txt
"""Per-user maximum discount %, configured on the "Discount Limit" doctype
(one row per user, named by that user -- a user with no row is unrestricted).
Enforced on every item row's Discount (%) and on the document's own Additional
Discount % across the sales cycle (Quotation, Sales Order, Sales Invoice,
POS Invoice)."""

import frappe
from frappe import _
from frappe.utils import flt


def _max_discount(user: str) -> float:
	return flt(frappe.get_cached_value("Discount Limit", user, "max_discount_percent"))


def validate_discount(doc, method=None):
	limit = _max_discount(frappe.session.user)
	if not limit:
		return  # no row configured for this user -> unrestricted

	for row in doc.get("items") or []:
		pct = flt(row.get("discount_percentage"))
		if pct > limit:
			frappe.throw(
				_("Row {0}: discount of {1}% exceeds your maximum allowed discount of {2}%.").format(
					row.idx, pct, limit
				),
				title=_("Discount Limit Exceeded"),
			)

	additional = flt(doc.get("additional_discount_percentage"))
	if additional > limit:
		frappe.throw(
			_("Additional Discount of {0}% exceeds your maximum allowed discount of {1}%.").format(
				additional, limit
			),
			title=_("Discount Limit Exceeded"),
		)
