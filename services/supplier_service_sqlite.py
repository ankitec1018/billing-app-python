from datetime import datetime
from storage.db import transaction


class SupplierService:
    def __init__(self):
        pass

    # ---------- CREATE ----------
    def create_supplier(
        self,
        supplier_id: int,
        name: str,
        contact: str = "",
    ) -> None:
        if not name.strip():
            raise ValueError("Supplier name is required")

        with transaction() as conn:
            exists = conn.execute(
                "SELECT 1 FROM suppliers WHERE id = ?",
                (supplier_id,),
            ).fetchone()

            if exists:
                raise ValueError("Supplier already exists")

            conn.execute(
                """
                INSERT INTO suppliers (id, name, balance, contact, created_at)
                VALUES (?, ?, 0, ?, ?)
                """,
                (
                    supplier_id,
                    name.strip(),
                    contact.strip(),
                    datetime.now().isoformat(),
                ),
            )

    # ---------- READ ----------
    def get_supplier(self, supplier_id: int) -> dict:
        with transaction() as conn:
            row = conn.execute(
                "SELECT * FROM suppliers WHERE id = ?",
                (supplier_id,),
            ).fetchone()

            if not row:
                raise ValueError("Supplier not found")

            return dict(row)

    def get_all_suppliers(self) -> list[dict]:
        with transaction() as conn:
            rows = conn.execute(
                "SELECT * FROM suppliers ORDER BY name"
            ).fetchall()

            return [dict(r) for r in rows]

    # ---------- PAYABLE BALANCE ----------
    def increase_balance(self, supplier_id: int, amount: float) -> None:
        """Increase amount payable to supplier"""
        if amount <= 0:
            raise ValueError("Amount must be positive")

        with transaction() as conn:
            cursor = conn.execute(
                """
                UPDATE suppliers
                SET balance = balance + ?
                WHERE id = ?
                """,
                (round(amount, 2), supplier_id),
            )

            if cursor.rowcount == 0:
                raise ValueError("Supplier not found")

    def decrease_balance(self, supplier_id: int, amount: float) -> None:
        """Record payment made to supplier"""
        if amount <= 0:
            raise ValueError("Amount must be positive")

        with transaction() as conn:
            row = conn.execute(
                "SELECT balance FROM suppliers WHERE id = ?",
                (supplier_id,),
            ).fetchone()

            if not row:
                raise ValueError("Supplier not found")

            if row["balance"] < amount:
                raise ValueError("Payment exceeds payable amount")

            conn.execute(
                """
                UPDATE suppliers
                SET balance = balance - ?
                WHERE id = ?
                """,
                (round(amount, 2), supplier_id),
            )

    # ---------- UPDATE ----------
    def update_supplier(self, supplier_id: int, name: str, contact: str = "") -> None:
        if not name.strip():
            raise ValueError("Supplier name is required")

        with transaction() as conn:
            cursor = conn.execute(
                """
                UPDATE suppliers
                SET name = ?, contact = ?
                WHERE id = ?
                """,
                (name.strip(), contact.strip(), supplier_id),
            )

            if cursor.rowcount == 0:
                raise ValueError("Supplier not found")

    # ---------- DELETE ----------
    def delete_supplier(self, supplier_id: int) -> None:
        with transaction() as conn:
            row = conn.execute(
                "SELECT balance FROM suppliers WHERE id = ?",
                (supplier_id,),
            ).fetchone()

            if not row:
                raise ValueError("Supplier not found")

            if row["balance"] != 0:
                raise ValueError("Cannot delete supplier with outstanding balance")

            conn.execute(
                "DELETE FROM suppliers WHERE id = ?",
                (supplier_id,),
            )
