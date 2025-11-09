import frappe

def execute():
    tickets = frappe.get_all("Airplane Ticket", fields=["name", "seat"])
    
    for ticket in tickets:
        # If seat already exists, skip
        if ticket.seat:
            continue

        # Fetch add_ons count
        add_ons_count = frappe.db.count("Airplane Ticket Add On Item",
                                        {"parent": ticket.name})

        # Rule: Base seat = 1, add-ons add +1
        seat_number = add_ons_count + 1

        # Update seat field
        frappe.db.set_value("Airplane Ticket", ticket.name, "seat", f"{seat_number}A")

    frappe.db.commit()
