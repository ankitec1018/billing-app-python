import tkinter as tk
from ui.inventory_ui import InventoryUI
from ui.customer_ui import CustomerUI
from ui.billing_ui import BillingUI
from ui.payment_ui import PaymentUI



class BillingApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("BillCraft")
        self.geometry("1080x720")
        self.resizable(True, True)

        tk.Label(
            self,
            text="BillCraft",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        nav = tk.Frame(self)
        nav.pack(pady=10)

        tk.Button(nav, text="Inventory", width=15, command=self.open_inventory).grid(row=0, column=0, padx=5)
        tk.Button(nav, text="Customers", width=15, command=self.open_customers).grid(row=0, column=1, padx=5)
        tk.Button(nav, text="Billing", width=15, command=self.open_billing).grid(row=0, column=2, padx=5)
        tk.Button(nav, text="Payments", width=15, command=self.open_payments).grid(row=0, column=3, padx=5)
        tk.Button(nav, text="Exit", width=15, command=self.quit).grid(row=0, column=4, padx=5)



        self.container = tk.Frame(self)
        self.container.pack(fill="both", expand=True)

    def open_inventory(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        InventoryUI(self.container)

    def open_customers(self):
        for widget in self.container.winfo_children():
            widget.destroy()
        CustomerUI(self.container)

    def open_billing(self):
        for widget in self.container.winfo_children():
            widget.destroy()
        BillingUI(self.container)

    def open_payments(self):
        for widget in self.container.winfo_children():
            widget.destroy()
        PaymentUI(self.container)




if __name__ == "__main__":
    app = BillingApp()
    app.mainloop()
