# Copyright (c) 2026, Azzir and contributors
# For license information, please see license.txt
"""Per-user maximum discount %, configured on the "Discount Limit" doctype
(one row per user, named by that user -- a user with no row is unrestricted).

A user may type whatever discount they like -- it's never blocked while
editing. flag_discount_exceeds_limit() just sets azzir_discount_exceeds_limit
(a hidden Check custom field) when the document's highest discount (any item
row, or the overall Additional Discount %) exceeds EITHER the document
owner's limit OR the limit of whoever is currently saving it -- whichever of
the two is tighter (_effective_discount_limit()). That way a second user who
edits/grants a discount on someone else's document is held to their own
limit too, not just whatever the original owner was allowed. That flag
drives the actual gate: a Workflow condition on Quotation /
Sales Order / Sales Invoice / POS Invoice routes a flagged document to
"Request Approval" instead of letting it go straight to Submit -- exactly
like the existing azzir_below_cost flag already does for the "Below Cost"
workflows. Only someone with the "Discount Approver" role can then Approve
it (workflow transition).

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

Holding the "Discount Approver" role grants the ABILITY to approve, but not
unconditionally -- each approver may have their own ceiling, configured on
"Discount Approver Setting" (one row per approver, named by that user):

  * max_approve_percent -- they may only Approve a document whose discount
    is at or below this %. Above it, the document needs a Super Approver.
  * warehouses -- they may only Approve a document whose warehouse(s) fall
    under one of these, including every warehouse nested under a Group
    warehouse listed here, however deep (Warehouse's own lft/rgt tree).
  * super_approver -- no limit, no warehouse restriction at all.

No "Discount Approver Setting" row for a user = unrestricted (so the
feature stays opt-in; today's approver keeps working with zero config).
enforce_approver_scope() is the validate-time hook that enforces this at
the moment a document actually transitions INTO "Approved".
"""

import frappe
from frappe import _
from frappe.utils import flt


def _max_discount(user: str) -> float:
	return flt(frappe.get_cached_value("Discount Limit", user, "max_discount_percent"))


def _highest_discount(doc) -> float:
	"""Highest discount on the document, as a %% -- whichever way it was entered.
	A flat discount_amount (doc- or row-level) is converted to its equivalent %% so
	someone can't dodge their limit by typing an amount instead of a percentage."""
	highest = flt(doc.get("additional_discount_percentage"))
	highest = max(highest, _doc_discount_amount_pct(doc))
	for row in doc.get("items") or []:
		pct = flt(row.get("discount_percentage"))
		plr = flt(row.get("price_list_rate"))
		amt = flt(row.get("discount_amount"))
		if amt and plr and not pct:
			pct = (amt / plr) * 100
		highest = max(highest, pct)
	return highest


def _doc_discount_amount_pct(doc) -> float:
	"""The document's flat discount_amount as a %% of the total it was taken off of
	(before that discount) -- same meaning as additional_discount_percentage, for
	whichever base apply_discount_on names. 0 if there's no flat amount, or no
	percentage was set (i.e. additional_discount_percentage already covers it)."""
	amt = flt(doc.get("discount_amount"))
	if not amt or flt(doc.get("additional_discount_percentage")):
		return 0
	post = flt(doc.get("net_total")) if doc.get("apply_discount_on") == "Net Total" else flt(doc.get("grand_total"))
	base = post + amt
	return (amt / base) * 100 if base else 0


def _effective_discount_limit(doc) -> float:
	"""The tighter of the document OWNER's limit and whoever is CURRENTLY saving it
	(frappe.session.user) -- 0 means unrestricted on that side. Checking both means
	a second user editing/granting a discount on someone else's document is held to
	their own limit too, not just whatever the original owner was allowed."""
	limits = [l for l in (_max_discount(doc.owner), _max_discount(frappe.session.user)) if l]
	return min(limits) if limits else 0


def flag_discount_exceeds_limit(doc, method=None):
	limit = _effective_discount_limit(doc)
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


@frappe.whitelist()
def my_discount_limit(owner: str | None = None) -> float:
	"""Effective discount limit (%) for the CURRENT session user, for a document owned
	by `owner` (omitted when creating a new one -- owner == session user then) -- same
	rule as _effective_discount_limit(), the tighter of the two, 0 = unrestricted.
	Powers the /sales SPA's 'Send for Approval' button preview only -- the server
	remains authoritative on save (flag_discount_exceeds_limit / check_discount_approval
	above don't call this; they always use the real saved document)."""
	owner = owner or frappe.session.user
	limits = [l for l in (_max_discount(owner), _max_discount(frappe.session.user)) if l]
	return min(limits) if limits else 0


def _approver_setting(user: str) -> dict | None:
	if not frappe.db.exists("Discount Approver Setting", user):
		return None
	return frappe.get_cached_doc("Discount Approver Setting", user).as_dict()


def _doc_warehouses(doc) -> set:
	whs = {row.get("warehouse") for row in (doc.get("items") or []) if row.get("warehouse")}
	if doc.get("set_warehouse"):
		whs.add(doc.get("set_warehouse"))
	return whs


def _warehouse_in_scope(warehouse: str, allowed: list) -> bool:
	"""True if `warehouse` is one of `allowed`, or nested (any depth) under one of
	them, using Warehouse's own lft/rgt tree -- same approach as warehouse_cc.py."""
	if not allowed:
		return False
	lft_rgt = frappe.db.get_value("Warehouse", warehouse, ["lft", "rgt"])
	if not lft_rgt or lft_rgt[0] is None:
		return False
	lft, rgt = lft_rgt
	for w in allowed:
		b = frappe.db.get_value("Warehouse", w, ["lft", "rgt"])
		if b and b[0] is not None and lft >= b[0] and rgt <= b[1]:
			return True
	return False


def enforce_approver_scope(doc, method=None):
	"""validate hook: the moment a discount-flagged document transitions INTO
	"Approved", check the APPROVING user's own Discount Approver Setting (max %
	and warehouse scope) -- unless they're a Super Approver, or have no setting
	row at all (unrestricted). See module docstring."""
	if not doc.get("azzir_discount_exceeds_limit") or doc.get("workflow_state") != "Approved":
		return
	before = doc.get_doc_before_save() if not doc.is_new() else None
	if before and before.get("workflow_state") == "Approved":
		return  # already approved earlier -- not this transition

	setting = _approver_setting(frappe.session.user)
	if not setting or setting.get("super_approver"):
		return

	reasons = []

	limit = flt(setting.get("max_approve_percent"))
	highest = _highest_discount(doc)
	if highest > limit:
		reasons.append(
			_("Your approval limit is {0}%. This document's discount of {1}% needs a Super Approver.")
			.format(limit, highest)
		)

	allowed = [r.get("warehouse") for r in (setting.get("warehouses") or []) if r.get("warehouse")]
	doc_whs = _doc_warehouses(doc)
	out_of_scope = {w for w in doc_whs if not _warehouse_in_scope(w, allowed)}
	if out_of_scope:
		reasons.append(
			_("You are not assigned to approve warehouse(s): {0}.").format(", ".join(sorted(out_of_scope)))
		)

	if reasons:
		frappe.throw("<br>".join(reasons), title=_("Approval Not Allowed"))
