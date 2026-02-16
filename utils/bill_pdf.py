from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from models.bill import Bill


def generate_bill_pdf(bill: Bill, filename: str) -> None:
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    x = 40
    y = height - 40

    c.setFont("Helvetica-Bold", 16)
    c.drawString(x, y, "TAX INVOICE")

    y -= 30
    c.setFont("Helvetica", 10)
    c.drawString(x, y, f"Bill ID: {bill.bill_id}")
    y -= 15
    c.drawString(x, y, f"Customer ID: {bill.customer_id}")
    y -= 15
    c.drawString(x, y, f"Date: {bill.created_at}")

    y -= 30
    c.setFont("Helvetica-Bold", 10)
    c.drawString(x, y, "Item")
    c.drawString(x + 200, y, "Qty")
    c.drawString(x + 250, y, "Price")
    c.drawString(x + 320, y, "Total")

    y -= 15
    c.line(x, y, width - 40, y)

    c.setFont("Helvetica", 10)
    for item in bill.items:
        y -= 15
        c.drawString(x, y, item["item_name"])
        c.drawString(x + 200, y, str(item["quantity"]))
        c.drawString(x + 250, y, f"{item['unit_price']:.2f}")
        c.drawString(x + 320, y, f"{item['total']:.2f}")

    y -= 30
    c.line(x, y, width - 40, y)

    y -= 20
    c.drawString(x + 250, y, "Subtotal:")
    c.drawString(x + 320, y, f"{bill.total_amount:.2f}")

    y -= 15
    c.drawString(x + 250, y, "GST:")
    c.drawString(x + 320, y, f"{bill.gst_amount:.2f}")

    y -= 20
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x + 250, y, "Grand Total:")
    c.drawString(x + 320, y, f"{bill.grand_total:.2f}")

    c.showPage()
    c.save()
