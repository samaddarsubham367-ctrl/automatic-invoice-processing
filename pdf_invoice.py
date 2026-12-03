import io
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def build_invoice_pdf(inv, items):
    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    y = h - 50
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, f"TAX INVOICE  {inv['invoice_no']}")
    c.setFont("Helvetica", 10)
    y -= 25
    c.drawString(50, y, f"Date: {inv['invoice_date']}")
    y -= 15
    c.drawString(50, y, f"Customer: {inv['party_name']} ({inv['party_state']})  GSTIN: {inv['gstin'] or '-'}")
    y -= 15
    c.drawString(50, y, f"Supplier State: {inv['supplier_state']}")
    y -= 30

    c.setFont("Helvetica-Bold", 10)
    for x, t in zip((50, 250, 300, 370, 440), ("Item", "Qty", "Price", "GST %", "Total")):
        c.drawString(x, y, t)
    c.setFont("Helvetica", 10)
    y -= 18
    for it in items:
        c.drawString(50, y, str(it["name"]))
        c.drawString(250, y, str(it["quantity"]))
        c.drawString(300, y, str(it["price"]))
        c.drawString(370, y, str(it["gst_rate"]))
        c.drawString(440, y, str(it["line_total"]))
        y -= 16

    y -= 15
    c.drawString(50, y, f"Subtotal: Rs. {inv['subtotal']}")
    y -= 15
    if inv["igst"] != "0.00":
        c.drawString(50, y, f"IGST: Rs. {inv['igst']}")
        y -= 15
    else:
        c.drawString(50, y, f"CGST: Rs. {inv['cgst']}")
        y -= 15
        c.drawString(50, y, f"SGST: Rs. {inv['sgst']}")
        y -= 15
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y - 5, f"Grand Total: Rs. {inv['total']}")
    c.save()
    buf.seek(0)
    return buf