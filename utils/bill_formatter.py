def format_bill_text(bill: dict) -> str:
    lines = []

    lines.append(f"Bill ID     : {bill['bill_id']}")
    lines.append(f"Customer ID : {bill['customer_id']}")
    lines.append(f"Date        : {bill['created_at']}")
    lines.append("-" * 40)

    for item in bill["items"]:
        lines.append(
            f"{item['item_name']}  x{item['quantity']}  = {item['total']:.2f}"
        )

    lines.append("-" * 40)
    lines.append(f"GST         : {bill['gst_amount']:.2f}")
    lines.append(f"Grand Total : {bill['grand_total']:.2f}")

    return "\n".join(lines)


# save text bill to file

def save_bill_text(bill: dict, filename: str) -> None:
    content = format_bill_text(bill)
    with open(filename, "w", encoding="utf-8") as file:
        file.write(content)
