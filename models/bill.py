from datetime import datetime


class Bill:
    def __init__(
        self,
        bill_id: int,
        customer_id: int,
        items: list,
        total_amount: float,
        gst_amount: float,
        grand_total: float,
        created_at: str | None = None,
    ) -> None:
        self.bill_id = bill_id
        self.customer_id = customer_id
        self.items = items
        self.total_amount = total_amount
        self.gst_amount = gst_amount
        self.grand_total = grand_total
        self.created_at = created_at or datetime.now().isoformat()
