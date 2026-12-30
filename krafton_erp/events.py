
import frappe
from frappe.utils import flt


def generate_bom(doc, method=None):

    frappe.db.get_value(
        "Sales Order",
        doc.name,
        "name",
        for_update=True
    )

    existing = frappe.db.get_value(
        "BOM",
        {
            "custom_sales_order": doc.name,
            "docstatus": ["in", [0, 1]]
        },
        "name",
        for_update=True
    )

    if existing:
        return

    for row in doc.items:

        if not row.custom_box_cost_estimate:
            continue

        est = frappe.get_doc(
            "Box Cost Estimate",
            row.custom_box_cost_estimate
        )

        est.check_permission("read")

        if est.docstatus != 1 or est.workflow_state != "Approved":
            frappe.throw("Approve the estimate first")

        req = frappe.get_doc(
            "Box Requirement",
            est.box_requirement
        )

        req.check_permission("read")

        item = "BOX-PRINTED" if req.printing_required else "BOX-PLAIN"

        if (
            doc.customer != req.customer
            or doc.company != req.company
            or row.item_code != item
            or flt(row.stock_qty) != flt(req.quantity)
        ):
            frappe.throw("Sales Order does not match estimate")

        bom = frappe.new_doc("BOM")

        bom.item = row.item_code
        bom.company = doc.company
        bom.quantity = row.stock_qty
        bom.is_default = 0

        bom.custom_box_cost_estimate = est.name
        bom.custom_sales_order = doc.name
        bom.custom_sales_order_row = row.name

        materials = {}

        for ply in est.plies:

            materials[ply.paper_item] = (
                materials.get(ply.paper_item, 0)
                + flt(ply.required_weight_kg)
            )

        for item_code, qty in materials.items():

            bom.append("items", {
                "item_code": item_code,
                "qty": qty,
                "uom": "Kg"
            })

        bom.insert()

        frappe.msgprint(f"BOM {bom.name} created")

        return


@frappe.whitelist()
def make_bom(sales_order):

    doc = frappe.get_doc("Sales Order", sales_order)

    doc.check_permission("read")

    if doc.docstatus != 1:
        frappe.throw("Submit the Sales Order first")

    generate_bom(doc)

    return frappe.get_list(
        "BOM",
        filters={
            "custom_sales_order": doc.name,
            "docstatus": ["in", [0, 1]]
        },
        pluck="name"
    )


def fetch_estimate(doc, method=None):

    for row in doc.items:

        if row.quotation_item:

            estimate = frappe.db.get_value(
                "Quotation Item",
                row.quotation_item,
                "custom_box_cost_estimate"
            )

            if estimate:
                row.custom_box_cost_estimate = estimate


def validate_sales_order(doc, method=None):

    estimate_rows = [
        row for row in doc.items
        if row.custom_box_cost_estimate
    ]

    if len(estimate_rows) > 1:
        frappe.throw("Only one customized box item is allowed per Sales Order")

    for row in estimate_rows:

        existing = frappe.db.get_value(
            "Sales Order Item",
            {
                "custom_box_cost_estimate": row.custom_box_cost_estimate,
                "docstatus": ["in", [0, 1]],
                "parent": ["!=", doc.name]
            },
            "parent"
        )

        if existing:
            frappe.throw(
                f"Sales Order {existing} already exists for this estimate"
            )