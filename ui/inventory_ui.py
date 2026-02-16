import tkinter as tk
from tkinter import messagebox
from services.inventory_service_sqlite import InventoryService
from tkinter import ttk



class InventoryUI:
    def __init__(self, parent):
        self.inventory = InventoryService()
        self.frame = tk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        tk.Label(self.frame, text="Inventory", font=("Arial", 14, "bold")).pack(pady=5)

        self._build_add_form()
        self._build_inventory_list()

    # ---------- ADD ITEM FORM ----------
    def _build_add_form(self):
        form = tk.LabelFrame(self.frame, text="Add Item")
        form.pack(fill="x", padx=10, pady=5)

        labels = ["ID", "Name", "Cost", "Price", "Stock", "GST"]
        self.entries = {}


        for i, label in enumerate(labels):
            tk.Label(form, text=label).grid(row=i, column=0, padx=5, pady=5, sticky="w")

            if label == "GST":
                # Dropdown (Combobox) for GST
                gst_values = ["0", "5", "12", "18", "28"]  # common GST percentages
                combo = ttk.Combobox(form, values=gst_values, state="readonly")
                combo.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
                self.entries[label] = combo
            else:
                # Normal Entry for other fields
                entry = tk.Entry(form)
                entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
                self.entries[label] = entry

        # for i, label in enumerate(labels):
        #     tk.Label(form, text=label).grid(row=0, column=i, padx=5)
        #     entry = tk.Entry(form, width=10)
        #     entry.grid(row=1, column=i, padx=5)
        #     self.entries[label] = entry

        tk.Button(form, text="Add Item", command=self.add_item).grid(row=1, column=len(labels), padx=10)
        tk.Button(form, text="Update Item", command=self.update_item).grid(row=2, column=len(self.entries), padx=10)


    def add_item(self):
        try:
            self.inventory.create_item(
                unique_id=int(self.entries["ID"].get()),
                item_name=self.entries["Name"].get(),
                cost_price=float(self.entries["Cost"].get()),
                sales_price=float(self.entries["Price"].get()),
                current_stock=int(self.entries["Stock"].get()),
                gst_percentage=float(self.entries["GST"].get()),
            )
            messagebox.showinfo("Success", "Item added")
            self.refresh_items()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    # ---------- INVENTORY LIST ----------
    def _build_inventory_list(self):
        self.list_frame = tk.LabelFrame(self.frame, text="Inventory List")
        self.list_frame.pack(fill="both", padx=10, pady=10, expand=False)

        columns = ("id", "name", "price", "stock", "gst")
        self.tree = ttk.Treeview(self.list_frame, columns=columns, show="headings")

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="NAME")
        self.tree.heading("price", text="PRICE")
        self.tree.heading("stock", text="STOCK")
        self.tree.heading("gst", text="GST %")

        self.tree.column("id", width=60)
        self.tree.column("name", width=200)
        self.tree.column("price", width=80)
        self.tree.column("stock", width=80)
        self.tree.column("gst", width=80)

        self.tree.pack(fill="both", expand=True)

        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)

        self._build_action_buttons()
        self.refresh_items()

    def refresh_items(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        for item in self.inventory.get_all_items():
            self.tree.insert(
                "",
                "end",
                values=(
                    item.unique_id,
                    item.item_name,
                    item.sales_price,
                    item.current_stock,
                    item.gst_percentage,
                ),
            )

    def on_item_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return

        values = self.tree.item(selected[0], "values")

        self.selected_item_id = int(values[0])

        self.entries["ID"].delete(0, tk.END)
        self.entries["ID"].insert(0, values[0])

        self.entries["Name"].delete(0, tk.END)
        self.entries["Name"].insert(0, values[1])

        self.entries["Price"].delete(0, tk.END)
        self.entries["Price"].insert(0, values[2])

        self.entries["GST"].delete(0, tk.END)
        self.entries["GST"].insert(0, values[4])


    def update_item(self):
        try:
            self.inventory.update_item(
                unique_id=self.selected_item_id,
                item_name=self.entries["Name"].get(),
                sales_price=float(self.entries["Price"].get()),
                gst_percentage=float(self.entries["GST"].get()),
            )
            messagebox.showinfo("Success", "Item updated")
            self.refresh_items()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _build_action_buttons(self): 
        btns = tk.Frame(self.frame)
        btns.pack(pady=5)

        tk.Button(btns, text="Delete Item", fg="red", command=self.delete_item).pack()

    def delete_item(self):
        if not hasattr(self, "selected_item_id"):
            messagebox.showwarning("Warning", "Select an item first")
            return

        if not messagebox.askyesno("Confirm", "Delete this item?"):
            return

        try:
            self.inventory.delete_item(self.selected_item_id)
            messagebox.showinfo("Deleted", "Item deleted")
            self.refresh_items()
        except Exception as e:
            messagebox.showerror("Error", str(e))



