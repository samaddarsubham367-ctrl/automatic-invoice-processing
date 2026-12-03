from decimal import Decimal, ROUND_HALF_UP

PAISE = Decimal("0.01")


def money(value):
    return Decimal(str(value)).quantize(PAISE, rounding=ROUND_HALF_UP)


def calculate_invoice(items, supplier_state, customer_state):
    """items: list of dicts with name, quantity, price, gst_rate (percent).
    Returns a dict with line items and tax totals. GST is worked out per item."""
    same_state = supplier_state.strip().casefold() == customer_state.strip().casefold()
    subtotal = cgst = sgst = igst = Decimal("0.00")
    lines = []

    for it in items:
        qty = int(it["quantity"])
        price = money(it["price"])
        rate = Decimal(str(it["gst_rate"]))
        if qty <= 0 or price < 0 or rate < 0:
            raise ValueError("Quantity, price and GST rate must be valid numbers")

        base = money(price * qty)
        tax = money(base * rate / 100)
        subtotal += base

        if same_state:
            half = money(tax / 2)
            cgst += half
            sgst += tax - half
        else:
            igst += tax

        lines.append({
            "product_id": it.get("product_id"),
            "name": it["name"],
            "quantity": qty,
            "price": price,
            "gst_rate": rate,
            "line_total": base + tax,
        })

    total = subtotal + cgst + sgst + igst
    return {
        "lines": lines,
        "subtotal": money(subtotal),
        "cgst": money(cgst),
        "sgst": money(sgst),
        "igst": money(igst),
        "total": money(total),
        "same_state": same_state,
    }