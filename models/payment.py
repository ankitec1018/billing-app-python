from datetime import datetime


class Payment:
    def __init__(
        self,
        payment_id: int,
        customer_id: int,
        amount: float,
        method: str,
        note: str = "",
        created_at: str | None = None,
    ) -> None:
        if amount <= 0:
            raise ValueError("Payment amount must be positive")

        self.payment_id = payment_id
        self.customer_id = customer_id
        self.amount = round(float(amount), 2)
        self.method = method
        self.note = note
        self.created_at = created_at or datetime.now().isoformat()

    def to_dict(self) -> dict:
        return {
            "payment_id": self.payment_id,
            "customer_id": self.customer_id,
            "amount": self.amount,
            "method": self.method,
            "note": self.note,
            "created_at": self.created_at,
        }
