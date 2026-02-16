import tkinter as tk
from tkinter import messagebox, ttk
from services.customer_service_sqlite import CustomerService


class CustomerUI:
    def __init__(self, parent):
        self.customer_service = CustomerService()
        self.frame = tk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        tk.Label(self.frame, text="Customers", font=("Arial", 14, "bold")).pack(pady=5)

        self._build_add_form()
        self._build_customer_list()

    # ---------- ADD CUSTOMER ----------
    def _build_add_form(self):
        form = tk.LabelFrame(self.frame, text="Add Customer")
        form.pack(fill="x", padx=10, pady=5)

        tk.Label(form, text="Customer ID").grid(row=0, column=0, padx=5)
        tk.Label(form, text="Name").grid(row=0, column=1, padx=5)

        self.id_entry = tk.Entry(form, width=10)
        self.id_entry.grid(row=1, column=0, padx=5)

        self.name_entry = tk.Entry(form, width=20)
        self.name_entry.grid(row=1, column=1, padx=5)

        tk.Button(form, text="Add Customer", command=self.add_customer).grid(
            row=1, column=2, padx=10
        )

    def add_customer(self):
        try:
            cid = int(self.id_entry.get())
            name = self.name_entry.get()

            self.customer_service.create_customer(cid, name)
            messagebox.showinfo("Success", "Customer added")

            self.id_entry.delete(0, tk.END)
            self.name_entry.delete(0, tk.END)

            self.refresh_customers()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------- CUSTOMER LIST ----------
    def _build_customer_list(self):
        list_frame = tk.LabelFrame(self.frame, text="Customer List")
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("id", "name", "balance")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("balance", text="Balance")

        self.tree.column("id", width=80)
        self.tree.column("name", width=200)
        self.tree.column("balance", width=120)

        self.tree.pack(fill="both", expand=True)

        self._build_action_buttons()
        self.refresh_customers()

    def refresh_customers(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for customer in self.customer_service.get_all_customers():
            self.tree.insert(
                "",
                "end",
                values=(
                    customer.customer_id,
                    customer.name,
                    f"{customer.balance:.2f}",
                ),
            )

    # ---------- DELETE ----------
    def _build_action_buttons(self):
        btns = tk.Frame(self.frame)
        btns.pack(pady=5)

        tk.Button(
            btns,
            text="Delete Customer",
            fg="red",
            command=self.delete_customer
        ).pack()

    def delete_customer(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a customer first")
            return

        customer_id = int(self.tree.item(selected[0], "values")[0])

        if not messagebox.askyesno("Confirm", "Delete this customer?"):
            return

        try:
            # Optional rule: prevent delete if balance != 0
            customer = self.customer_service.get_customer(customer_id)
            if customer.balance != 0:
                raise ValueError("Cannot delete customer with non-zero balance")

            del self.customer_service._customers[str(customer_id)]
            self.customer_service._save_customers()

            messagebox.showinfo("Deleted", "Customer deleted")
            self.refresh_customers()

        except Exception as e:
            messagebox.showerror("Error", str(e))
