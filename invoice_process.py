
from decimal import Decimal

# Automatic Invoice Processing Demo
# Beginner-friendly Python portfolio project


def process_invoice(invoice):
    print("\n========== INVOICE ==========")

    print("Invoice ID:", invoice["invoice_id"])
    print("Customer:", invoice["customer"])

    subtotal = Decimal("0.00")

    print("\nItems:")

    for item in invoice["items"]:
        name = item["name"]
        quantity = item["quantity"]
        price = Decimal(str(item["price"]))

        item_total = price * quantity
        subtotal += item_total

        print(f"{name}: {quantity} x Rs.{price} = Rs.{item_total}")

    gst_rate = Decimal("0.18")
    gst_amount = subtotal * gst_rate
    total = subtotal + gst_amount

    print("\n-----------------------------")
    print("Subtotal: Rs.", subtotal)
    print("GST (18%): Rs.", gst_amount)
    print("Total Amount: Rs.", total)
    print("=============================")

    return total


# Sample Invoice Data

invoice = {
    "invoice_id": "INV-001",
    "customer": "ABC Company",
    "items": [
        {
            "name": "Laptop",
            "quantity": 2,
            "price": 45000
        },
        {
            "name": "Mouse",
            "quantity": 3,
            "price": 500
        },
        {
            "name": "Keyboard",
            "quantity": 1,
            "price": 1200
        }
    ]
}


# Run Invoice Processing

if __name__ == "__main__":
    total_amount = process_invoice(invoice)

    print("\nInvoice processed successfully!")
    print("Final Amount: Rs.", total_amount)
