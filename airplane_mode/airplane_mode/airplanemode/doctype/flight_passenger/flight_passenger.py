# Copyright (c) 2025, Air and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class FlightPassenger(Document):
    def before_save(self):
        # Combine first_name and last_name into full_name before saving
        if self.first_name and self.last_name:
            self.full_name = f"{self.first_name} {self.last_name}"
