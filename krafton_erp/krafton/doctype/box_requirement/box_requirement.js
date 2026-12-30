// Copyright (c) 2026, Monika and contributors
// For license information, please see license.txt

frappe.ui.form.on("Box Requirement", {
    refresh(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button("Create Cost Estimate", () => {
                frappe.new_doc("Box Cost Estimate", {
                    box_requirement: frm.doc.name
                });
            });
        }
    }
}
)
