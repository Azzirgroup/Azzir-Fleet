// Copyright (c) 2026, Azzir and contributors
// "Paid On Behalf Of Sister Company": filter the sister invoice pickers (Sales Invoice
// for Receive, Purchase Invoice for Pay) to only the chosen sister's invoices for this
// exact party that still have something outstanding, and auto-fill the paid amount
// from whichever invoice is picked -- instead of a plain unfiltered link field.
//
// Paid From/Paid To are left completely alone here -- the Payment Entry posts against
// the party's own normal account, same as any other payment. Two Journal Entries move
// the money into the clearing accounts afterward (see intercompany_payment.py).

// The header Cost Center never auto-refreshes to the current Company on its own --
// ERPNext's core Payment Entry JS has no Company trigger for it at all, so it's left
// at whatever it was (often a stale value carried over from copying/amending another
// Payment Entry). For the sister-pay flow specifically, force it back in sync with
// Company whenever that matters, instead of making the user clear/fix it by hand.
function sync_cost_center(frm) {
	if (!frm.doc.azzir_paid_on_behalf_of_sister || !frm.doc.company) return;
	frappe.call({
		method: "azzir_fleet.intercompany_payment.get_company_cost_center",
		args: { company: frm.doc.company },
		callback(r) {
			if (r.message) frm.set_value("cost_center", r.message);
		},
	});
}

frappe.ui.form.on("Payment Entry", {
	onload(frm) {
		sync_cost_center(frm);
		frm.set_query("azzir_sister_invoice", function () {
			return {
				filters: {
					company: frm.doc.azzir_sister_company || "",
					customer: frm.doc.party || "",
					docstatus: 1,
					outstanding_amount: [">", 0],
				},
			};
		});
		frm.set_query("azzir_sister_purchase_invoice", function () {
			return {
				filters: {
					company: frm.doc.azzir_sister_company || "",
					supplier: frm.doc.party || "",
					docstatus: 1,
					outstanding_amount: [">", 0],
				},
			};
		});
	},
	// The previously picked invoice may no longer belong to the new sister company.
	azzir_sister_company(frm) {
		["azzir_sister_invoice", "azzir_sister_purchase_invoice"].forEach((f) => {
			if (frm.doc[f]) frappe.model.set_value(frm.doctype, frm.docname, f, "");
		});
	},
	// Same if the party itself changes.
	party(frm) {
		if (!frm.doc.azzir_paid_on_behalf_of_sister) return;
		["azzir_sister_invoice", "azzir_sister_purchase_invoice"].forEach((f) => {
			if (frm.doc[f]) frappe.model.set_value(frm.doctype, frm.docname, f, "");
		});
	},
	company(frm) {
		sync_cost_center(frm);
		// Core only re-fetches Paid To/Paid From (the party's account) when Party or
		// Payment Type changes -- NOT when Company does. If Company gets set/changed
		// after Party is already picked (normal in this sister-pay flow, since the
		// paying company varies), Paid To/Paid From is left blank instead of being
		// re-derived for the new company. Re-run the same lookup core itself uses --
		// scoped to the sister-pay flow only (not every Payment Entry), since core's
		// own party() handler also clears the References table, which would be an
		// unwanted side effect on an ordinary payment that already has references.
		if (frm.doc.azzir_paid_on_behalf_of_sister && frm.doc.party) frm.events.party(frm);
	},
	// Switching Receive/Pay changes which invoice field is even relevant.
	payment_type(frm) {
		if (!frm.doc.azzir_paid_on_behalf_of_sister) return;
		["azzir_sister_invoice", "azzir_sister_purchase_invoice"].forEach((f) => {
			if (frm.doc[f]) frappe.model.set_value(frm.doctype, frm.docname, f, "");
		});
	},
	azzir_paid_on_behalf_of_sister(frm) {
		if (!frm.doc.azzir_paid_on_behalf_of_sister) {
			["azzir_sister_company", "azzir_sister_invoice", "azzir_sister_purchase_invoice"].forEach((f) => {
				frappe.model.set_value(frm.doctype, frm.docname, f, "");
			});
			return;
		}
		sync_cost_center(frm);
	},
	// Bring the paid/received amount down to match the picked invoice's own
	// outstanding balance -- the whole point of this invoice is to settle exactly it.
	azzir_sister_invoice(frm) {
		if (!frm.doc.azzir_sister_invoice) return;
		frappe.db.get_value("Sales Invoice", frm.doc.azzir_sister_invoice, "outstanding_amount").then((r) => {
			const outstanding = (r.message || {}).outstanding_amount;
			if (outstanding) {
				frm.set_value("paid_amount", outstanding);
				frm.set_value("received_amount", outstanding);
			}
		});
	},
	azzir_sister_purchase_invoice(frm) {
		if (!frm.doc.azzir_sister_purchase_invoice) return;
		frappe.db.get_value("Purchase Invoice", frm.doc.azzir_sister_purchase_invoice, "outstanding_amount").then((r) => {
			const outstanding = (r.message || {}).outstanding_amount;
			if (outstanding) {
				frm.set_value("paid_amount", outstanding);
				frm.set_value("received_amount", outstanding);
			}
		});
	},
});
