frappe.ui.form.on("Sales Order", {

    refresh(frm) {

        if (frm.doc.docstatus === 1 &&
            frm.doc.items.some(row => row.custom_box_cost_estimate)) {

            frm.add_custom_button("Generate BOM", function () {

                frappe.call({

                    method: "krafton_erp.events.make_bom",

                    args: {
                        sales_order: frm.doc.name
                    },

                    freeze: true,

                    callback(r) {

                        if (r.message && r.message.length) {

                            frappe.set_route(
                                "Form", "BOM", r.message[0]
                            );

                        }
                    }
                });
            });
        }
    }
})



