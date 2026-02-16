import tkinter as tk
from tkinter import ttk, messagebox

from services.customer_service_sqlite import CustomerService
from services.payment_service_sqlite import PaymentService


class PaymentUI:
    def __init__(self, parent):
        self.customers = CustomerService()
        self.payments = PaymentService()

        self.frame = tk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        tk.Label(self.frame, text="Payments", font=("Arial", 14, "bold")).pack(pady=5)

        self._build_payment_form()
        self._build_payment_history()

    # ---------- PAYMENT FORM ----------
    def _build_payment_form(self):
        box = tk.LabelFrame(self.frame, text="Receive Payment")
        box.pack(fill="x", padx=10, pady=5)

        tk.Label(box, text="Customer").grid(row=0, column=0, padx=5)
        tk.Label(box, text="Amount").grid(row=0, column=1, padx=5)
        tk.Label(box, text="Method").grid(row=0, column=2, padx=5)

        self.customer_var = tk.StringVar()
        self.customer_cb = ttk.Combobox(box, state="readonly", width=30)
        self.customer_cb.grid(row=1, column=0, padx=5)

        self.amount_entry = tk.Entry(box, width=10)
        self.amount_entry.grid(row=1, column=1, padx=5)

        self.method_cb = ttk.Combobox(
            box,
            values=["Cash", "UPI", "Bank"],
            state="readonly",
            width=10,
        )
        self.method_cb.grid(row=1, column=2, padx=5)
        self.method_cb.current(0)

        tk.Button(box, text="Receive", command=self.receive_payment).grid(
            row=1, column=3, padx=10
        )

        self.refresh_customers()

    def refresh_customers(self):
        customers = self.customers.get_all_customers()
        self.customer_map = {
            f"{c.customer_id} - {c.name} (₹{c.balance:.2f})": c.customer_id
            for c in customers
            if c.balance > 0
        }
        self.customer_cb["values"] = list(self.customer_map.keys())

    def receive_payment(self):
        try:
            if not self.customer_cb.get():
                raise ValueError("Select a customer")

            customer_id = self.customer_map[self.customer_cb.get()]
            amount = float(self.amount_entry.get())
            method = self.method_cb.get()

            self.payments.record_payment(customer_id, amount, method)

            messagebox.showinfo("Success", "Payment recorded")

            self.amount_entry.delete(0, tk.END)
            self.refresh_customers()
            self.refresh_history(customer_id)

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------- PAYMENT HISTORY ----------
    def _build_payment_history(self):
        box = tk.LabelFrame(self.frame, text="Payment History")
        box.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "amount", "method", "date")
        self.tree = ttk.Treeview(box, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("amount", text="Amount")
        self.tree.heading("method", text="Method")
        self.tree.heading("date", text="Date")

        self.tree.pack(fill="both", expand=True)

    def refresh_history(self, customer_id):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for p in self.payments.get_payments_for_customer(customer_id):
            self.tree.insert(
                "",
                "end",
                values=(
                    p["payment_id"],
                    f"{p['amount']:.2f}",
                    p["method"],
                    p["created_at"][:19],
                ),
            )
