from models.customer import Customer
from storage.db import transaction


class CustomerService:
    def __init__(self):
        pass  # no in-memory cache

    # ---------- CREATE ----------
    def create_customer(
        self,
        customer_id: int,
        name: str,
        opening_balance: float = 0.0,
    ) -> None:
        if opening_balance < 0:
            raise ValueError("Opening balance cannot be negative")

        with transaction() as conn:
            exists = conn.execute(
                "SELECT 1 FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()

            if exists:
                raise ValueError("Customer with this ID already exists")

            conn.execute(
                """
                INSERT INTO customers (id, name, balance)
                VALUES (?, ?, ?)
                """,
                (customer_id, name.strip(), round(opening_balance, 2)),
            )

    # ---------- READ ----------
    def get_customer(self, customer_id: int) -> Customer:
        with transaction() as conn:
            row = conn.execute(
                "SELECT * FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()

            if not row:
                raise ValueError("Customer not found")

            return Customer(
                customer_id=row["id"],
                name=row["name"],
                balance=row["balance"],
            )

    def get_all_customers(self) -> list[Customer]:
        with transaction() as conn:
            rows = conn.execute(
                "SELECT * FROM customers ORDER BY name"
            ).fetchall()

            return [
                Customer(
                    customer_id=row["id"],
                    name=row["name"],
                    balance=row["balance"],
                )
                for row in rows
            ]

    # ---------- UPDATE ----------
    def update_customer(self, customer_id: int, name: str) -> None:
        if not name.strip():
            raise ValueError("Customer name cannot be empty")

        with transaction() as conn:
            cursor = conn.execute(
                "UPDATE customers SET name = ? WHERE id = ?",
                (name.strip(), customer_id),
            )

            if cursor.rowcount == 0:
                raise ValueError("Customer not found")

    # ---------- BALANCE ----------
    def increase_balance(self, customer_id: int, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")

        with transaction() as conn:
            cursor = conn.execute(
                """
                UPDATE customers
                SET balance = balance + ?
                WHERE id = ?
                """,
                (round(amount, 2), customer_id),
            )

            if cursor.rowcount == 0:
                raise ValueError("Customer not found")

    def decrease_balance(self, customer_id: int, amount: float) -> None:
        if amount <= 0:
            raise ValueError("Amount must be positive")

        with transaction() as conn:
            row = conn.execute(
                "SELECT balance FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()

            if not row:
                raise ValueError("Customer not found")

            if row["balance"] < amount:
                raise ValueError("Insufficient customer balance")

            conn.execute(
                """
                UPDATE customers
                SET balance = balance - ?
                WHERE id = ?
                """,
                (round(amount, 2), customer_id),
            )

    # ---------- DELETE ----------
    def delete_customer(self, customer_id: int) -> None:
        with transaction() as conn:
            row = conn.execute(
                "SELECT balance FROM customers WHERE id = ?",
                (customer_id,),
            ).fetchone()

            if not row:
                raise ValueError("Customer not found")

            if row["balance"] != 0:
                raise ValueError("Cannot delete customer with outstanding balance")

            conn.execute(
                "DELETE FROM customers WHERE id = ?",
                (customer_id,),
            )
