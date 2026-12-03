from decimal import Decimal, ROUND_HALF_UP

# Automatic Invoice Processing Demo
# GST rates and invoice details below are sample data for learning purposes.

PAISE = Decimal("0.01")
GST_RATE = Decimal("0.18")
HALF_GST_RATE = GST_RATE / 2


def money(value):
    """Round a monetary value to two decimal places."""
    return Decimal(str(value)).quantize(PAISE, rounding=ROUND_HALF_UP)


def process_invoice(invoice):
    print("\n========== INVOICE ==========")
    print("Invoice ID:", invoice["invoice_id"])
    print("Customer:", invoice["customer"])

    subtotal = Decimal("0.00")
    print("\nItems:")

    for item in invoice["items"]:
        name = item["name"]
        quantity = int(item["quantity"])
        price = money(item["price"])
        item_total = money(price * quantity)
        subtotal += item_total
        print(f"{name}: {quantity} x Rs.{price:.2f} = Rs.{item_total:.2f}")

    subtotal = money(subtotal)
    supplier_state = invoice["supplier_state"].strip().casefold()
    customer_state = invoice["customer_state"].strip().casefold()

    print("\n-----------------------------")
    print(f"Supplier State: {invoice['supplier_state']}")
    print(f"Customer State: {invoice['customer_state']}")
    print(f"Subtotal: Rs.{subtotal:.2f}")

    if supplier_state == customer_state:
        # Intra-state supply: split the total GST equally into CGST and SGST.
        cgst = money(subtotal * HALF_GST_RATE)
        sgst = money(subtotal * HALF_GST_RATE)
        total_tax = cgst + sgst

        print("Supply Type: Intra-state")
        print(f"CGST (9%): Rs.{cgst:.2f}")
        print(f"SGST (9%): Rs.{sgst:.2f}")
    else:
        # Inter-state supply: charge IGST instead of CGST + SGST.
        igst = money(subtotal * GST_RATE)
        total_tax = igst

        print("Supply Type: Inter-state")
        print(f"IGST (18%): Rs.{igst:.2f}")

    total = money(subtotal + total_tax)
    print(f"Total GST: Rs.{total_tax:.2f}")
    print(f"Grand Total: Rs.{total:.2f}")
    print("=============================")
    print("Invoice processed successfully!")

    return total


# Sample invoice: change the states to test both GST situations.
invoice = {
    "invoice_id": "INV-001",
    "customer": "ABC Company",
    "supplier_state": "West Bengal",
    "customer_state": "West Bengal",
    "items": [
        {"name": "Laptop", "quantity": 2, "price": 45000},
        {"name": "Mouse", "quantity": 3, "price": 500},
        {"name": "Keyboard", "quantity": 1, "price": 1200},
    ],
}


if __name__ == "__main__":
    process_invoice(invoice)
