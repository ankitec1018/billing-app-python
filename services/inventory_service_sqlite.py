from models.item import Item
from storage.db import transaction


class InventoryService:
    def __init__(self):
        pass  # no in-memory cache

    # ---------- CREATE ----------
    def create_item(
        self,
        item_name: str,
        unique_id: int,
        cost_price: float,
        sales_price: float,
        current_stock: int,
        gst_percentage: float,
    ) -> None:
        with transaction() as conn:
            cursor = conn.execute(
                "SELECT 1 FROM items WHERE id = ?",
                (unique_id,),
            )
            if cursor.fetchone():
                raise ValueError("Item with this ID already exists")

            conn.execute(
                """
                INSERT INTO items
                (id, name, cost_price, sales_price, stock, gst_percentage)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    unique_id,
                    item_name,
                    cost_price,
                    sales_price,
                    current_stock,
                    gst_percentage,
                ),
            )

    # ---------- READ ----------
    def get_item(self, unique_id: int) -> Item:
        with transaction() as conn:
            row = conn.execute(
                "SELECT * FROM items WHERE id = ?",
                (unique_id,),
            ).fetchone()

            if not row:
                raise ValueError("Item not found")

            return Item(
                item_name=row["name"],
                unique_id=row["id"],
                cost_price=row["cost_price"],
                sales_price=row["sales_price"],
                current_stock=row["stock"],
                gst_percentage=row["gst_percentage"],
            )

    def get_all_items(self) -> list[Item]:
        with transaction() as conn:
            rows = conn.execute("SELECT * FROM items").fetchall()

            return [
                Item(
                    item_name=row["name"],
                    unique_id=row["id"],
                    cost_price=row["cost_price"],
                    sales_price=row["sales_price"],
                    current_stock=row["stock"],
                    gst_percentage=row["gst_percentage"],
                )
                for row in rows
            ]

    # ---------- UPDATE ----------
    def update_item(
        self,
        unique_id: int,
        item_name: str | None = None,
        cost_price: float | None = None,
        sales_price: float | None = None,
        gst_percentage: float | None = None,
    ) -> None:
        with transaction() as conn:
            row = conn.execute(
                "SELECT * FROM items WHERE id = ?",
                (unique_id,),
            ).fetchone()

            if not row:
                raise ValueError("Item not found")

            updates = []
            values = []

            if item_name is not None:
                updates.append("name = ?")
                values.append(item_name)

            if cost_price is not None:
                updates.append("cost_price = ?")
                values.append(cost_price)

            if sales_price is not None:
                updates.append("sales_price = ?")
                values.append(sales_price)

            if gst_percentage is not None:
                updates.append("gst_percentage = ?")
                values.append(gst_percentage)

            if not updates:
                return

            values.append(unique_id)

            conn.execute(
                f"UPDATE items SET {', '.join(updates)} WHERE id = ?",
                tuple(values),
            )

    # ---------- STOCK ----------
    def increase_stock(self, unique_id: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        with transaction() as conn:
            cursor = conn.execute(
                "UPDATE items SET stock = stock + ? WHERE id = ?",
                (quantity, unique_id),
            )
            if cursor.rowcount == 0:
                raise ValueError("Item not found")

    def decrease_stock(self, unique_id: int, quantity: int) -> None:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")

        with transaction() as conn:
            row = conn.execute(
                "SELECT stock FROM items WHERE id = ?",
                (unique_id,),
            ).fetchone()

            if not row:
                raise ValueError("Item not found")

            if row["stock"] < quantity:
                raise ValueError("Insufficient stock")

            conn.execute(
                "UPDATE items SET stock = stock - ? WHERE id = ?",
                (quantity, unique_id),
            )

    # ---------- DELETE ----------
    def delete_item(self, unique_id: int) -> None:
        with transaction() as conn:
            cursor = conn.execute(
                "DELETE FROM items WHERE id = ?",
                (unique_id,),
            )
            if cursor.rowcount == 0:
                raise ValueError("Item not found")
