import frappe
import random
from frappe.model.document import Document

class AirplaneTicket(Document):

    def before_insert(self):
        """Set random seat only if seat is not already assigned"""
        if not self.seat:
            number = random.randint(1, 99)
            letter = random.choice(['A', 'B', 'C', 'D', 'E'])
            self.seat = f"{number}{letter}"

        # Capacity validation during insert
        self._check_capacity_limit()

    def validate(self):
        self.remove_duplicate_addons()
        self.calculate_total_amount()

        # Capacity validation during edit/save
        self._check_capacity_limit()

    def before_submit(self):
        """Prevent submission if status is not 'Boarded'"""
        if self.status != "Boarded":
            frappe.throw("You can only submit the Airplane Ticket when the status is 'Boarded'.")

    # -----------------------------------------------------
    # Capacity checker (shared by before_insert + validate)
    # -----------------------------------------------------
    def _check_capacity_limit(self):
        if not self.flight:
            return

        # 1. Get airplane from the flight
        airplane = frappe.db.get_value("Airplane Flight", self.flight, "airplane")

        # 2. Get capacity
        capacity = frappe.db.get_value("Airplane", airplane, "capacity") or 0

        # 3. Count existing tickets EXCEPT this one
        existing_count = frappe.db.count(
            "Airplane Ticket",
            filters={
                "flight": self.flight,
                "name": ["!=", self.name]
            }
        )

        # 4. Throw error if exceeding capacity
        if existing_count + 1 > capacity:
            frappe.throw(
                f"Cannot create ticket. Flight is fully booked. "
                f"Capacity: {capacity}, Already booked: {existing_count}"
            )

    # -----------------------------------------------------
    # Add-on cleanup + total calculation
    # -----------------------------------------------------
    def remove_duplicate_addons(self):
        """Remove duplicate add-ons from the child table"""
        unique_addons = []
        seen_items = set()

        for d in self.add_ons:
            if d.item not in seen_items:
                unique_addons.append(d)
                seen_items.add(d.item)

        self.add_ons = unique_addons

    def calculate_total_amount(self):
        """Calculate total as flight price + all add-on prices"""
        total = self.flight_price or 0

        for d in self.add_ons:
            if d.item:
                addon_amount = frappe.db.get_value(
                    "Airplane Ticket Add-on Type",
                    d.item,
                    "amount"
                ) or 0
                total += addon_amount

        self.total_amount = total
