from datetime import datetime
from storage.db import transaction
from services.customer_service_sqlite import CustomerService


class PaymentService:
    def __init__(self):
        self.customers = CustomerService()

    # ---------- CREATE PAYMENT ----------
    def record_payment(
        self,
        customer_id: int,
        amount: float,
        method: str,
        note: str = "",
    ) -> dict:
        if amount <= 0:
            raise ValueError("Payment amount must be positive")

        if not method.strip():
            raise ValueError("Payment method is required")

        with transaction() as conn:
            # validate customer
            customer = self.customers.get_customer(customer_id)

            if amount > customer.balance:
                raise ValueError("Payment exceeds customer balance")

            now = datetime.now().isoformat()

            # insert payment
            cur = conn.execute(
                """
                INSERT INTO payments
                (customer_id, amount, method, note, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    customer_id,
                    round(amount, 2),
                    method.strip(),
                    note.strip(),
                    now,
                ),
            )

            payment_id = cur.lastrowid

            # update customer balance
            conn.execute(
                """
                UPDATE customers
                SET balance = balance - ?
                WHERE id = ?
                """,
                (round(amount, 2), customer_id),
            )

            return {
                "payment_id": payment_id,
                "customer_id": customer_id,
                "amount": round(amount, 2),
                "method": method,
                "note": note,
                "created_at": now,
            }

    # ---------- READ ----------
    def get_payments_for_customer(self, customer_id: int) -> list[dict]:
        with transaction() as conn:
            rows = conn.execute(
                """
                SELECT *
                FROM payments
                WHERE customer_id = ?
                ORDER BY created_at DESC
                """,
                (customer_id,),
            ).fetchall()

            return [
                {
                    "payment_id": r["id"],
                    "customer_id": r["customer_id"],
                    "amount": r["amount"],
                    "method": r["method"],
                    "note": r["note"],
                    "created_at": r["created_at"],
                }
                for r in rows
            ]
