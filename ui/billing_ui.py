import tkinter as tk
from tkinter import ttk, messagebox

from  services.inventory_service_sqlite import InventoryService
from services.customer_service_sqlite import CustomerService
from services.billing_service_sqlite import BillingService
from utils.bill_formatter import format_bill_text
import tempfile
import os



class BillingUI:
    def __init__(self, parent):
        self.inventory = InventoryService()
        self.customers = CustomerService()
        self.billing = BillingService()
        self.editing_bill_id = None


        self.cart = []

        self.frame = tk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        tk.Label(self.frame, text="Billing", font=("Arial", 14, "bold")).pack(pady=5)

        self._build_customer_section()
        self._build_item_section()
        self._build_cart_section()
        self._build_bill_section()

    # ---------------- CUSTOMER ----------------
    def _build_customer_section(self):
        box = tk.LabelFrame(self.frame, text="Customer")
        box.pack(fill="x", padx=10, pady=5)

        tk.Label(box, text="Select Customer").pack(side="left", padx=5)

        self.customer_var = tk.StringVar()
        self.customer_cb = ttk.Combobox(
            box,
            textvariable=self.customer_var,
            state="readonly",
            width=30
        )
        self.customer_cb.pack(side="left", padx=5)
        self.refresh_customers()

    def refresh_customers(self):
        customers = self.customers.get_all_customers()
        self.customer_map = {f"{c.customer_id} - {c.name}": c.customer_id for c in customers}
        self.customer_cb["values"] = list(self.customer_map.keys())

    # ---------------- ITEMS ----------------
    def _build_item_section(self):
        box = tk.LabelFrame(self.frame, text="Add Item")
        box.pack(fill="x", padx=10, pady=5)

        tk.Label(box, text="Item").grid(row=0, column=0, padx=5)
        tk.Label(box, text="Quantity").grid(row=0, column=1, padx=5)

        self.item_var = tk.StringVar()
        self.item_cb = ttk.Combobox(box, textvariable=self.item_var, state="readonly", width=30)
        self.item_cb.grid(row=1, column=0, padx=5)

        self.qty_entry = tk.Entry(box, width=10)
        self.qty_entry.grid(row=1, column=1, padx=5)

        tk.Button(box, text="Add to Bill", command=self.add_to_cart).grid(row=1, column=2, padx=10)

        self.refresh_items()

    def refresh_items(self):
        items = self.inventory.get_all_items()
        self.item_map = {f"{i.unique_id} - {i.item_name}": i.unique_id for i in items}
        self.item_cb["values"] = list(self.item_map.keys())

    # ---------------- CART ----------------
    def _build_cart_section(self):
        box = tk.LabelFrame(self.frame, text="Bill Items")
        box.pack(fill="both", expand=True, padx=10, pady=5)

        columns = (
            "name",
            "id",
            "price",
            "gstp",
            "gsta",
            "qty",
            "total",
            "remove",
        )

        self.cart_tree = ttk.Treeview(box, columns=columns, show="headings")
        self.cart_tree.heading("name", text="Item")
        self.cart_tree.heading("id", text="ID")
        self.cart_tree.heading("price", text="Unit Price")
        self.cart_tree.heading("gstp", text="GST %")
        self.cart_tree.heading("gsta", text="GST Amt")
        self.cart_tree.heading("qty", text="Qty")
        self.cart_tree.heading("total", text="Total")
        self.cart_tree.heading("remove", text="")


        self.cart_tree.column("name", width=200)
        self.cart_tree.column("id", width=60, anchor="center")
        self.cart_tree.column("price", width=90, anchor="e")
        self.cart_tree.column("gstp", width=60, anchor="center")
        self.cart_tree.column("gsta", width=90, anchor="e")
        self.cart_tree.column("qty", width=60, anchor="center")
        self.cart_tree.column("total", width=100, anchor="e")
        self.cart_tree.column("remove", width=40, anchor="center")



        self.cart_tree.pack(fill="both", expand=True)
        btn_frame = tk.Frame(box)
        btn_frame.pack(pady=5)

        tk.Button(
            btn_frame,
            text="Remove Selected Item",
            command=self.remove_selected_item,
            width=20
        ).pack()

    def add_to_cart(self):
        try:
            item_key = self.item_var.get()
            if not item_key:
                raise ValueError("Select an item")

            qty = int(self.qty_entry.get())
            if qty <= 0:
                raise ValueError("Quantity must be positive")

            item_id = self.item_map[item_key]

            self.refresh_cart_table()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------------- BILL ----------------
    def _build_bill_section(self):
        box = tk.Frame(self.frame)
        box.pack(pady=10)

        tk.Button(box, text="Generate Bill", width=20, command=self.generate_bill).grid(
        row=0, column=0, padx=10)

        tk.Button(box, text="Bill History", width=20, command=self.open_bill_history).grid(
        row=0, column=1, padx=10)

    def generate_bill(self):
        try:
            if not self.cart:
                raise ValueError("No items added")

            customer_key = self.customer_var.get()
            if not customer_key:
                raise ValueError("Select a customer")

            customer_id = self.customer_map[customer_key]

            if self.editing_bill_id:
                bill = self.billing.update_bill(self.editing_bill_id, self.cart)
                self.editing_bill_id = None
            else:
                bill = self.billing.generate_bill(customer_id, self.cart)

            self._show_bill_popup(bill)


            # reset
            self.cart.clear()
            for row in self.cart_tree.get_children():
                self.cart_tree.delete(row)

            self.refresh_items()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _show_bill_popup(self, bill):
        self.print_win = tk.Toplevel(self.frame)
        win = self.print_win

        win.title("Bill")

        text = tk.Text(win, width=60, height=30)
        text.pack(padx=10, pady=10)

        text.insert(tk.END, format_bill_text(bill))
        text.config(state="disabled")


    def open_bill_history(self):
        self.print_win = tk.Toplevel(self.frame)
        win = self.print_win

        win.title("Bill History")
        win.geometry("700x450")

        # ---------- TABLE ----------
        columns = ("id", "customer", "date", "total")
        self.history_tree = ttk.Treeview(win, columns=columns, show="headings")

        self.history_tree.heading("id", text="Bill ID")
        self.history_tree.heading("customer", text="Customer ID")
        self.history_tree.heading("date", text="Date")
        self.history_tree.heading("total", text="Grand Total")

        self.history_tree.column("id", width=80)
        self.history_tree.column("customer", width=100)
        self.history_tree.column("date", width=240)
        self.history_tree.column("total", width=120)

        self.history_tree.pack(fill="both", expand=True, padx=10, pady=10)

        for bill in self.billing.get_all_bills():
            self.history_tree.insert(
                "",
                "end",
                values=(
                    bill["bill_id"],
                    bill["customer_id"],
                    bill["created_at"][:19],
                    f"{bill['grand_total']:.2f}",
                ),
            )

        # ---------- BUTTON BAR ----------
        btns = tk.Frame(win)
        btns.pack(pady=5)

        tk.Button(btns, text="View Bill", width=15,
                command=self.view_selected_bill).grid(row=0, column=0, padx=5)

        tk.Button(btns, text="Print (Preview)", width=15,
                command=self.print_selected_bill).grid(row=0, column=1, padx=5)

        tk.Button(btns, text="Edit Bill", width=15,
                command=self.edit_selected_bill).grid(row=0, column=2, padx=5)


    def open_bill_from_history(self, tree):
        selected = tree.selection()
        if not selected:
            return

        bill_id = int(tree.item(selected[0], "values")[0])
        bill_data = self.billing.get_bill(bill_id)

        win = tk.Toplevel(self.frame)
        win.title(f"Bill #{bill_id}")

        text = tk.Text(win, width=60, height=30)
        text.pack(padx=10, pady=10)

        bill = bill_data

        text.insert(tk.END, format_bill_text(bill))
        text.config(state="disabled")

    def view_selected_bill(self):
        selected = self.history_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a bill first")
            return

        bill_id = int(self.history_tree.item(selected[0], "values")[0])
        bill_data = self.billing.get_bill(bill_id)

        bill = bill_data

        win = tk.Toplevel(self.frame)
        win.title(f"Bill #{bill_id}")

        text = tk.Text(win, width=60, height=30)
        text.pack(padx=10, pady=10)

        text.insert(tk.END, format_bill_text(bill))
        text.config(state="disabled")


    def print_selected_bill(self):
        selected = self.history_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a bill first")
            return

        bill_id = int(self.history_tree.item(selected[0], "values")[0])
        bill_data = self.billing.get_bill(bill_id)

        
        bill = bill_data

        content = format_bill_text(bill)

        # temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8") as f:
            f.write(content)
            file_path = f.name

        # preview window
        win = tk.Toplevel(self.frame)
        win.title(f"Print Preview - Bill #{bill_id}")

        text = tk.Text(win, width=60, height=30)
        text.pack(padx=10, pady=5)
        text.insert(tk.END, content)
        text.config(state="disabled")

        def send_to_printer():
            if os.name == "nt":      # Windows
                os.startfile(file_path, "print")
            else:                    # Linux / macOS
                os.system(f"lp '{file_path}'")

        tk.Button(win, text="Print", command=send_to_printer).pack(pady=5)


    def edit_selected_bill(self):
        selected = self.history_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a bill first")
            return

        bill_id = int(self.history_tree.item(selected[0], "values")[0])
        bill_data = self.billing.get_bill(bill_id)

        if not messagebox.askyesno(
            "Confirm Edit",
            "This will REPLACE the existing bill.\nStock and balances will be recalculated.\nProceed?"
        ):
            return

        self.editing_bill_id = bill_id
        self.prefill_billing_for_edit(bill_data)
    '''
    def open_edit_bill_window(self, bill_id, bill_data):
                win = tk.Toplevel(self.frame)
                win.title(f"Edit Bill #{bill_id}")

                tk.Label(win, text=f"Editing Bill #{bill_id}",
                        font=("Arial", 12, "bold")).pack(pady=5)

                tk.Label(win, text=f"Customer ID: {bill_data['customer_id']}").pack()

                tk.Label(win, text="Re-generate bill with updated items").pack(pady=5)

                def proceed():
                    # reuse existing billing UI cart
                    self.cart.clear()
                    for item in bill_data["items"]:
                        self.cart.append({
                            "item_id": item["item_id"],
                            "quantity": item["quantity"]
                        })

                    try:
                        self.billing.update_bill(bill_id, self.cart)
                        messagebox.showinfo("Success", "Bill updated successfully")
                        win.destroy()
                    except Exception as e:
                        messagebox.showerror("Error", str(e))

                tk.Button(win, text="Replace Bill", command=proceed).pack(pady=10)

    '''
    def prefill_billing_for_edit(self, bill_data):
        # clear current UI
        for widget in self.frame.winfo_children():
            widget.destroy()

        # load billing UI
        self.__init__(self.frame)

        # preselect customer
        for key, cid in self.customer_map.items():
            if cid == bill_data["customer_id"]:
                self.customer_var.set(key)

        # prefill cart
        for item in bill_data["items"]:
            self.refresh_cart_table()


    def remove_selected_item(self):
        selected = self.cart_tree.selection()

        if not selected:
            messagebox.showwarning("Warning", "Select an item to remove")
            return

        # Treeview index
        index = self.cart_tree.index(selected[0])

        # Remove from internal cart
        try:
            self.cart.pop(index)
        except IndexError:
            messagebox.showerror("Error", "Failed to remove item from cart")
            return

        # Remove from UI
        self.cart_tree.delete(selected[0])

# -----------------calculation helper------------

    def _recalculate_row(self, row: dict) -> None:
        """
        Recalculates GST amount and line total for a cart row.
        Mutates the row in-place.
        """
        base = row["unit_price"] * row["quantity"]
        gst = base * (row["gst_percent"] / 100)

        row["gst_amount"] = round(gst, 2)
        row["line_total"] = round(base + gst, 2)


#------------------totals helpers-----------------


    def get_subtotal(self) -> float:
        return round(
            sum(r["unit_price"] * r["quantity"] for r in self.cart), 2
        )

    def get_gst_total(self) -> float:
        return round(
            sum(r["gst_amount"] for r in self.cart), 2
        )

    def get_grand_total(self) -> float:
        return round(
            sum(r["line_total"] for r in self.cart), 2
        )



    def refresh_cart_table(self):
        # clear UI
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)

        # render from model
        for row in self.cart:
            self.cart_tree.insert(
                "",
                "end",
                values=(
                    row["item_name"],
                    row["item_id"],
                    f"{row['unit_price']:.2f}",
                    f"{row['gst_percent']}%",
                    f"{row['gst_amount']:.2f}",
                    row["quantity"],
                    f"{row['line_total']:.2f}",
                    "✖",
                )
            )
