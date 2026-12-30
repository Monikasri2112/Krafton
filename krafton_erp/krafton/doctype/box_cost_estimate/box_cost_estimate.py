# Copyright (c) 2026, Monika and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint
from frappe.model.mapper import get_mapped_doc

class BoxCostEstimate(Document):

    def validate(self):

        req = frappe.get_doc("Box Requirement", self.box_requirement)

        if req.docstatus != 1:
            frappe.throw("Submit the requirement first")

        ply_count = cint(req.get("ply_count")) or 3

        if ply_count not in [3, 5, 7]:
            frappe.throw("Select 3, 5 or 7 plies")

        if len(self.plies) != ply_count:
            frappe.throw(f"Please add {ply_count} paper layers")

        for field in ["target_margin_percent", "discount_percent",
                      "wastage_percent"]:
            if not 0 <= flt(self.get(field)) < 100:
                frappe.throw(f"Invalid {field}")

        factors = {"A": 1.53, "B": 1.36, "C": 1.42, "E": 1.27}
        length = 2 * (req.length_mm + req.width_mm) + 30
        width = req.height_mm + req.width_mm + 10
        area = length * width / 1000000

        weight = paper_cost = 0
        for row in self.plies:

            item = frappe.get_doc("Item", row.paper_item)

            expected = "Liner" if row.idx % 2 else "Fluting"

            if not item.custom_is_paper_reel or item.custom_paper_type != expected:
                frappe.throw(f"Row {row.idx}: Select {expected} paper")

            if item.stock_uom != "Kg" or flt(row.rate_per_kg) <= 0:
                frappe.throw("Paper must be in Kg with a valid rate")

            if flt(item.custom_gsm) <= 0 or flt(item.custom_reel_widthmm) < width:
                frappe.throw("Invalid GSM or insufficient reel width")

            factor = factors[req.flute] if expected == "Fluting" else 1

            row.required_weight_kg = flt(
                area * flt(item.custom_gsm) * factor / 1000
                * req.quantity
                * (1 + flt(self.wastage_percent) / 100), 6
            )

            weight += row.required_weight_kg

            paper_cost += row.required_weight_kg * flt(row.rate_per_kg)

        self.total_paper_weight = flt(weight, 6)

        if not req.printing_required:
            self.printing_cost = 0

        if flt(self.conversion_cost) < 0 or flt(self.printing_cost) < 0:
            frappe.throw("Manufacturing costs cannot be negative")

        self.cost_per_box = flt(
            paper_cost / req.quantity
            + flt(self.conversion_cost)
            + flt(self.printing_cost), 2)

        self.suggested_price = flt(
            self.cost_per_box
            / (1 - flt(self.target_margin_percent) / 100), 2)

        self.final_selling_price = flt(
            self.suggested_price
            * (1 - flt(self.discount_percent) / 100), 2 )

        if self.final_selling_price <= 0:
            frappe.throw("Invalid selling price")

        self.actual_margin_percent = flt(
            (self.final_selling_price - self.cost_per_box)
            / self.final_selling_price * 100, 2)

        self.total_amount = flt(
            self.final_selling_price * req.quantity, 2)




@frappe.whitelist()
def make_quotation(source_name, target_doc=None):

    est = frappe.get_doc("Box Cost Estimate", source_name)
    est.check_permission("read")

    if est.docstatus != 1 or est.workflow_state != "Approved":
        frappe.throw("Approve the estimate first")

    # Prevent duplicate Quotation
    existing = frappe.db.get_value(
        "Quotation Item",
        {
            "custom_box_cost_estimate": est.name,
            "docstatus": ["in", [0, 1]]
        },
        "parent"
    )

    if existing:
        frappe.throw(f"Quotation {existing} already exists")

    req = frappe.get_doc("Box Requirement", est.box_requirement)

    quotation = get_mapped_doc(
        "Box Cost Estimate", source_name,
        {"Box Cost Estimate": {"doctype": "Quotation"}},
        target_doc
    )

    quotation.quotation_to = "Customer"
    quotation.party_name = req.customer
    quotation.company = req.company
    quotation.ignore_pricing_rule = 1

    item = frappe.get_doc(
        "Item",
        "BOX-PRINTED" if req.printing_required else "BOX-PLAIN"
    )

    quotation.append("items", {
        "item_code": item.name,
        "item_name": item.item_name,
        "description": item.item_name,
        "qty": req.quantity,
        "uom": item.stock_uom,
        "stock_uom": item.stock_uom,
        "conversion_factor": 1,
        "rate": est.final_selling_price,
        "price_list_rate": est.final_selling_price,
        "custom_box_cost_estimate": est.name
    })

    return quotation