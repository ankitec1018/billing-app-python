from datetime import datetime
from storage.db import transaction
from services.inventory_service_sqlite import InventoryService
from services.customer_service_sqlite import CustomerService


class BillingService:
    def __init__(self):
        self.inventory = InventoryService()
        self.customers = CustomerService()

    # ---------- CREATE BILL ----------
    def generate_bill(self, customer_id: int, items: list[dict]) -> dict:
        if not items:
            raise ValueError("Bill must contain items")

        with transaction() as conn:
            # validate customer
            customer = self.customers.get_customer(customer_id)

            total = 0.0
            gst_total = 0.0
            bill_items = []

            # ---------- validate & calculate ----------
            for entry in items:
                item = self.inventory.get_item(entry["item_id"])
                qty = entry["quantity"]

                if qty <= 0:
                    raise ValueError("Quantity must be positive")

                if item.current_stock < qty:
                    raise ValueError(f"Insufficient stock for {item.item_name}")

                base = item.sales_price * qty
                gst = base * (item.gst_percentage / 100)

                total += base
                gst_total += gst

                bill_items.append({
                    "item_id": item.unique_id,
                    "quantity": qty,
                    "unit_price": item.sales_price,
                    "gst_percent": item.gst_percentage,
                    "total": base + gst,
                })

            grand_total = round(total + gst_total, 2)
            now = datetime.now().isoformat()

            # ---------- insert bill ----------
            cur = conn.execute(
                """
                INSERT INTO bills (customer_id, total, gst, grand_total, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (customer_id, round(total, 2), round(gst_total, 2), grand_total, now),
            )

            bill_id = cur.lastrowid

            # ---------- insert bill items ----------
            for bi in bill_items:
                conn.execute(
                    """
                    INSERT INTO bill_items
                    (bill_id, item_id, quantity, unit_price, gst_percent, total)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bill_id,
                        bi["item_id"],
                        bi["quantity"],
                        bi["unit_price"],
                        bi["gst_percent"],
                        bi["total"],
                    ),
                )

                # decrease stock
                conn.execute(
                    "UPDATE items SET stock = stock - ? WHERE id = ?",
                    (bi["quantity"], bi["item_id"]),
                )

            # ---------- update customer balance ----------
            conn.execute(
                "UPDATE customers SET balance = balance + ? WHERE id = ?",
                (grand_total, customer_id),
            )

            return self._get_bill_with_conn(conn, bill_id)


    # ---------- READ ----------
    def get_bill(self, bill_id: int) -> dict:
        with transaction() as conn:
            bill = conn.execute(
                "SELECT * FROM bills WHERE id = ?",
                (bill_id,),
            ).fetchone()

            if not bill:
                raise ValueError("Bill not found")

            items = conn.execute(
                """
                SELECT bi.*, i.name
                FROM bill_items bi
                JOIN items i ON bi.item_id = i.id
                WHERE bi.bill_id = ?
                """,
                (bill_id,),
            ).fetchall()

            return {
                "bill_id": bill["id"],
                "customer_id": bill["customer_id"],
                "total_amount": bill["total"],
                "gst_amount": bill["gst"],
                "grand_total": bill["grand_total"],
                "created_at": bill["created_at"],
                "edited_at": bill["edited_at"],
                "items": [
                    {
                        "item_id": r["item_id"],
                        "item_name": r["name"],
                        "quantity": r["quantity"],
                        "unit_price": r["unit_price"],
                        "gst_percent": r["gst_percent"],
                        "total": r["total"],
                    }
                    for r in items
                ],
            }
        

    def _get_bill_with_conn(self, conn, bill_id: int) -> dict:
        bill = conn.execute(
            "SELECT * FROM bills WHERE id = ?",
            (bill_id,),
        ).fetchone()

        if not bill:
            raise ValueError("Bill not found")

        items = conn.execute(
            """
            SELECT bi.*, i.name
            FROM bill_items bi
            JOIN items i ON bi.item_id = i.id
            WHERE bi.bill_id = ?
            """,
            (bill_id,),
        ).fetchall()

        return {
            "bill_id": bill["id"],
            "customer_id": bill["customer_id"],
            "total_amount": bill["total"],
            "gst_amount": bill["gst"],
            "grand_total": bill["grand_total"],
            "created_at": bill["created_at"],
            "edited_at": bill["edited_at"],
            "items": [
                {
                    "item_id": r["item_id"],
                    "item_name": r["name"],
                    "quantity": r["quantity"],
                    "unit_price": r["unit_price"],
                    "gst_percent": r["gst_percent"],
                    "total": r["total"],
                }
                for r in items
            ],
        }


    # ---------- BILL HISTORY ----------
    def get_all_bills(self) -> list[dict]:
        with transaction() as conn:
            rows = conn.execute(
                "SELECT id FROM bills ORDER BY id DESC"
            ).fetchall()

            return [self.get_bill(row["id"]) for row in rows]

    # ---------- EDIT BILL (REPLACE) ----------
    def update_bill(self, bill_id: int, new_items: list[dict]) -> dict:
        if not new_items:
            raise ValueError("Bill must contain items")

        with transaction() as conn:
            old = self.get_bill(bill_id)
            customer_id = old["customer_id"]

            # ---------- reverse old bill ----------
            for item in old["items"]:
                conn.execute(
                    "UPDATE items SET stock = stock + ? WHERE id = ?",
                    (item["quantity"], item["item_id"]),
                )

            conn.execute(
                "UPDATE customers SET balance = balance - ? WHERE id = ?",
                (old["grand_total"], customer_id),
            )

            # ---------- delete old bill items ----------
            conn.execute(
                "DELETE FROM bill_items WHERE bill_id = ?",
                (bill_id,),
            )

            total = 0.0
            gst_total = 0.0
            bill_items = []

            # ---------- recalc ----------
            for entry in new_items:
                item = self.inventory.get_item(entry["item_id"])
                qty = entry["quantity"]

                if item.current_stock < qty:
                    raise ValueError(f"Insufficient stock for {item.item_name}")

                base = item.sales_price * qty
                gst = base * (item.gst_percentage / 100)

                total += base
                gst_total += gst

                bill_items.append({
                    "item_id": item.unique_id,
                    "quantity": qty,
                    "unit_price": item.sales_price,
                    "gst_percent": item.gst_percentage,
                    "total": base + gst,
                })

            grand_total = round(total + gst_total, 2)

            # ---------- insert new bill items ----------
            for bi in bill_items:
                conn.execute(
                    """
                    INSERT INTO bill_items
                    (bill_id, item_id, quantity, unit_price, gst_percent, total)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        bill_id,
                        bi["item_id"],
                        bi["quantity"],
                        bi["unit_price"],
                        bi["gst_percent"],
                        bi["total"],
                    ),
                )

                conn.execute(
                    "UPDATE items SET stock = stock - ? WHERE id = ?",
                    (bi["quantity"], bi["item_id"]),
                )

            # ---------- update bill + balance ----------
            conn.execute(
                """
                UPDATE bills
                SET total = ?, gst = ?, grand_total = ?, edited_at = ?
                WHERE id = ?
                """,
                (
                    round(total, 2),
                    round(gst_total, 2),
                    grand_total,
                    datetime.now().isoformat(),
                    bill_id,
                ),
            )

            conn.execute(
                "UPDATE customers SET balance = balance + ? WHERE id = ?",
                (grand_total, customer_id),
            )

            return self._get_bill_with_conn(conn, bill_id)

