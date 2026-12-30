# Copyright (c) 2026, Monika and contributors
# For license information, please see license.txt
import frappe
from frappe.model.document import Document
from frappe.utils import flt
class BoxRequirement(Document):
    def before_validate(self):
        user = frappe.session.user
        if user == "Guest":
            frappe.throw("Please log in")

        if frappe.db.get_value("User", user, "user_type") == "Website User":

            customers = frappe.get_all(
                "Portal User",
                filters={
                    "user": user,
                    "parenttype": "Customer",
                    "parentfield": "portal_users"
                },
                pluck="parent"
            )

            if len(customers) != 1:
                frappe.throw("Customer account is not linked correctly")

            self.customer = customers[0]
            self.company = "KRAFTON"

    def validate(self):

        for field in ["length_mm", "width_mm", "height_mm", "quantity"]:

            if flt(self.get(field)) <= 0:
                frappe.throw(f"{field} must be greater than zero")