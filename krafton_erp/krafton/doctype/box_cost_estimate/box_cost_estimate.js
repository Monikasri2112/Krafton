// Copyright (c) 2026, Monika and contributors
// For license information, please see license.txt

frappe.ui.form.on("Box Cost Estimate", {
    refresh(frm) {
        if (frm.doc.docstatus === 1 &&
            frm.doc.workflow_state === "Approved") {
            frm.add_custom_button("Create Quotation", () => {
                frappe.model.open_mapped_doc({
                    method: "krafton_erp.krafton.doctype.box_cost_estimate.box_cost_estimate.make_quotation",
                    frm: frm
                });
            });
        }
    }}
)
