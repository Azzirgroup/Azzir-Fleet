# Copyright (c) 2026, Azzir and contributors
# For license information, please see license.txt
"""Per-user maximum discount %, configured on the "Discount Limit" doctype
(one row per user, named by that user -- a user with no row is unrestricted).

A user may type whatever discount they like -- it's never blocked while
editing. flag_discount_exceeds_limit() just sets azzir_discount_exceeds_limit
(a hidden Check custom field) when the document's highest discount (any item
row, or the overall Additional Discount %) exceeds the document owner's own
limit. That flag drives the actual gate: a Workflow condition on Quotation /
Sales Order / Sales Invoice / POS Invoice routes a flagged document to
"Request Approval" instead of letting it go straight to Submit -- exactly
like the existing azzir_below_cost flag already does for the "Below Cost"
workflows. Only someone with the "Discount Approver" (or System Manager)
role can then Approve it (workflow transition), regardless of their own
personal limit -- the role is what grants the override.

This reuses -- extends, doesn't replace -- the existing "Below Cost"
Workflow-based approvals (Quotation Below Cost Approval / Sales Below Cost
Approval): same Draft -> Pending Approval -> Approved states, an extra
condition and an extra pair of Approve/Reject transition rows.

A Workflow only governs which ACTIONS are offered (get_transitions) -- it
does NOT stop a plain doc.submit() call (REST API, or the native Desk
Submit action) from going straight through for anyone who otherwise has
submit permission, regardless of workflow_state. check_discount_approval()
below is the hard backstop for that gap: it blocks submit unless the
document has actually been through the workflow's Approve transition
(workflow_state == "Approved") whenever it's flagged -- no role, including
System Manager, is exempt.
"""

import frappe
from frappe import _
from frappe.utils import flt


def _max_discount(user: str) -> float:
	return flt(frappe.get_cached_value("Discount Limit", user, "max_discount_percent"))


def _highest_discount(doc) -> float:
	highest = flt(doc.get("additional_discount_percentage"))
	for row in doc.get("items") or []:
		highest = max(highest, flt(row.get("discount_percentage")))
	return highest


def flag_discount_exceeds_limit(doc, method=None):
	limit = _max_discount(doc.owner)
	doc.azzir_discount_exceeds_limit = 1 if (limit and _highest_discount(doc) > limit) else 0


def check_discount_approval(doc, method=None):
	"""before_submit hard backstop -- see module docstring. Catches a direct
	doc.submit() that bypassed the Workflow's Approve transition."""
	if doc.get("azzir_discount_exceeds_limit") and doc.get("workflow_state") != "Approved":
		frappe.throw(
			_(
				"This document's discount exceeds the maximum allowed for {0}. It must go "
				"through the Discount Approval workflow (Request Approval, then Approve by a "
				"Discount Approver) before it can be submitted."
			).format(doc.owner),
			title=_("Discount Approval Required"),
		)
