# Copyright (c) 2026, Azzir and contributors
# For license information, please see license.txt
"""Sales Invoice 'Payment Type' (Cash/Credit) -> its matching Payment Terms
Template, so the invoice's due date follows the agreed terms:
Cash = 100% due 7 days after posting; Credit = 100% due 30 days after posting."""

import frappe

CREDIT_DAYS = {"Cash": 7, "Credit": 30}


def _ensure_template(payment_type: str) -> str:
	"""The Payment Terms Template for this Payment Type, creating it (one term,
	100% due N days after the invoice date) the first time it's needed."""
	if not frappe.db.exists("Payment Terms Template", payment_type):
		frappe.get_doc({
			"doctype": "Payment Terms Template",
			"template_name": payment_type,
			"terms": [{
				"invoice_portion": 100,
				"due_date_based_on": "Day(s) after invoice date",
				"credit_days": CREDIT_DAYS[payment_type],
			}],
		}).insert(ignore_permissions=True)
	return payment_type


def set_payment_terms_from_type(doc, method=None):
	"""Sales Invoice before_validate. Skipped for returns/POS (ERPNext itself
	clears payment_terms_template for those)."""
	if doc.is_return or doc.is_pos:
		return
	payment_type = doc.get("payment_type")
	if payment_type not in CREDIT_DAYS:
		return
	template = _ensure_template(payment_type)
	if doc.payment_terms_template == template:
		return
	doc.payment_terms_template = template
	# Drop the (now stale) schedule so ERPNext's set_payment_schedule() rebuilds
	# it from the new template instead of keeping the old due date.
	doc.set("payment_schedule", [])
