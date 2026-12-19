
import tkinter as tk
from tkinter import ttk, messagebox

from sales_backend import (
    get_materials,
    add_sale,
    get_sales,
    get_total_revenue
)


class SalesFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user
        self.material_map = {}

        self.create_widgets()
        self.load_materials()
        self.refresh_sales()

    def create_widgets(self):

        tk.Label(
            self,
            text="Recycling Sales",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(20, 12))

        self.revenue_label = tk.Label(
            self,
            text="Total Revenue: 0.00 EGP",
            font=("Arial", 15, "bold"),
            fg="#176B45",
            bg="#E5F1E8",
            padx=15,
            pady=12
        )
        self.revenue_label.pack(
            fill="x", padx=25, pady=8
        )

        form = tk.LabelFrame(
            self,
            text="Record New Sale",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#176B45",
            padx=15,
            pady=12
        )
        form.pack(fill="x", padx=25, pady=8)

        tk.Label(
            form, text="Material", bg="white"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.material_combo = ttk.Combobox(
            form, state="readonly", width=25
        )
        self.material_combo.grid(
            row=1, column=0, padx=5, pady=5, sticky="ew"
        )

        tk.Label(
            form, text="Quantity Sold", bg="white"
        ).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        self.quantity_entry = tk.Entry(form)
        self.quantity_entry.grid(
            row=1, column=1, padx=5, pady=5, sticky="ew"
        )

        tk.Label(
            form, text="Unit Price (EGP)", bg="white"
        ).grid(row=0, column=2, sticky="w", padx=5, pady=5)

        self.price_entry = tk.Entry(form)
        self.price_entry.grid(
            row=1, column=2, padx=5, pady=5, sticky="ew"
        )

        tk.Label(
            form, text="Buyer Company", bg="white"
        ).grid(row=2, column=0, sticky="w", padx=5, pady=5)

        self.buyer_entry = tk.Entry(form)
        self.buyer_entry.grid(
            row=3, column=0, columnspan=3,
            padx=5, pady=5, sticky="ew"
        )

        tk.Button(
            form,
            text="Save Sale",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.save_sale
        ).grid(
            row=4, column=0, columnspan=3,
            padx=5, pady=10, sticky="ew", ipady=6
        )

        for column in range(3):
            form.grid_columnconfigure(column, weight=1)

        search_frame = tk.Frame(self, bg="#F3F7F4")
        search_frame.pack(fill="x", padx=25, pady=(10, 5))

        tk.Label(
            search_frame,
            text="Search by material or buyer:",
            bg="#F3F7F4"
        ).pack(side="left", padx=5)

        self.search_entry = tk.Entry(search_frame, width=25)
        self.search_entry.pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Search",
            command=self.search_sales
        ).pack(side="left", padx=5)

        tk.Button(
            search_frame,
            text="Refresh",
            command=self.refresh_sales
        ).pack(side="left", padx=5)

        table_frame = tk.Frame(self, bg="white")
        table_frame.pack(
            fill="both", expand=True, padx=25, pady=8
        )

        columns = (
            "ID", "Material", "Quantity", "Unit",
            "Price", "Buyer", "Date", "RecordedBy", "Revenue"
        )

        self.sales_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "ID": "Sale ID",
            "Material": "Material",
            "Quantity": "Quantity",
            "Unit": "Unit",
            "Price": "Unit Price",
            "Buyer": "Buyer Company",
            "Date": "Sold At",
            "RecordedBy": "Recorded By",
            "Revenue": "Revenue (EGP)"
        }

        widths = {
            "ID": 60,
            "Material": 100,
            "Quantity": 80,
            "Unit": 55,
            "Price": 85,
            "Buyer": 130,
            "Date": 125,
            "RecordedBy": 115,
            "Revenue": 110
        }

        for column in columns:
            self.sales_table.heading(
                column, text=headings[column]
            )
            self.sales_table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.sales_table.yview
        )

        self.sales_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.sales_table.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

    def load_materials(self):

        try:
            materials = get_materials()

            self.material_map = {
                f"{name} ({unit})": material_id
                for material_id, name, unit in materials
            }

            self.material_combo["values"] = list(
                self.material_map.keys()
            )

            if materials:
                self.material_combo.current(0)

        except Exception as error:
            messagebox.showerror(
                "Loading Error", str(error)
            )

    def save_sale(self):

        material_choice = self.material_combo.get()
        quantity = self.quantity_entry.get().strip()
        price = self.price_entry.get().strip()
        buyer = self.buyer_entry.get().strip()

        if not material_choice:
            messagebox.showwarning(
                "Missing Material",
                "Please select a material."
            )
            return

        recorded_by = self.user.get("User_ID")

        if recorded_by is None:
            messagebox.showerror(
                "User Error",
                "User information is missing."
            )
            return

        try:
            sale_id = add_sale(
                price,
                quantity,
                buyer,
                self.material_map[material_choice],
                recorded_by
            )

            messagebox.showinfo(
                "Success",
                f"Sale #{sale_id} recorded successfully."
            )

            self.quantity_entry.delete(0, tk.END)
            self.price_entry.delete(0, tk.END)
            self.buyer_entry.delete(0, tk.END)

            self.refresh_sales()

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Invalid Information", str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )

    def refresh_sales(self):

        self.load_sales("")

        try:
            revenue = get_total_revenue()

            self.revenue_label.config(
                text=f"Total Revenue: {revenue:,.2f} EGP"
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )

    def search_sales(self):
        self.load_sales(self.search_entry.get())

    def load_sales(self, search_text):

        for item in self.sales_table.get_children():
            self.sales_table.delete(item)

        try:
            sales = get_sales(search_text)

            for sale in sales:
                values = list(sale)

                values[2] = f"{float(values[2]):g}"
                values[4] = f"{float(values[4]):,.2f}"
                values[8] = f"{float(values[8]):,.2f}"

                self.sales_table.insert(
                    "", tk.END, values=values
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )
