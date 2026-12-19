
import tkinter as tk
from tkinter import ttk, messagebox

from statistics_backend import (
    get_summary,
    get_reports_by_status,
    get_waste_by_material,
    get_reports_by_building,
    get_sales_by_material
)


class StatisticsFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user

        self.create_widgets()
        self.refresh_statistics()

    def create_widgets(self):

        tk.Label(
            self,
            text="Reports & Statistics",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(18, 10))

        cards_frame = tk.Frame(
            self,
            bg="#F3F7F4"
        )
        cards_frame.pack(
            fill="x", padx=20, pady=8
        )

        self.summary_labels = {}

        cards = [
            ("total_reports", "Total Reports"),
            ("pending_reports", "Pending Reports"),
            ("accepted_waste", "Accepted Waste"),
            ("total_revenue", "Total Revenue (EGP)")
        ]

        for index, (key, title) in enumerate(cards):

            card = tk.Frame(
                cards_frame,
                bg="white",
                padx=12,
                pady=12,
                highlightbackground="#D8E5DB",
                highlightthickness=1
            )

            card.grid(
                row=0,
                column=index,
                padx=5,
                sticky="nsew"
            )

            tk.Label(
                card,
                text=title,
                font=("Arial", 10, "bold"),
                fg="#68756D",
                bg="white"
            ).pack(pady=(0, 8))

            value_label = tk.Label(
                card,
                text="0",
                font=("Arial", 19, "bold"),
                fg="#176B45",
                bg="white"
            )
            value_label.pack()

            self.summary_labels[key] = value_label

        for index in range(4):
            cards_frame.grid_columnconfigure(
                index, weight=1
            )

        toolbar = tk.Frame(
            self,
            bg="#F3F7F4"
        )
        toolbar.pack(fill="x", padx=25, pady=8)

        tk.Button(
            toolbar,
            text="Refresh Statistics",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.refresh_statistics
        ).pack(side="right", padx=5, ipady=5)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(5, 20)
        )

        self.status_tab = tk.Frame(
            self.notebook, bg="white"
        )

        self.waste_tab = tk.Frame(
            self.notebook, bg="white"
        )

        self.building_tab = tk.Frame(
            self.notebook, bg="white"
        )

        self.sales_tab = tk.Frame(
            self.notebook, bg="white"
        )

        self.notebook.add(
            self.status_tab,
            text="Reports by Status"
        )

        self.notebook.add(
            self.waste_tab,
            text="Waste by Material"
        )

        self.notebook.add(
            self.building_tab,
            text="Reports by Building"
        )

        self.notebook.add(
            self.sales_tab,
            text="Sales by Material"
        )

        self.status_table = self.create_table(
            self.status_tab,
            ("Status", "Count"),
            {
                "Status": "Report Status",
                "Count": "Number of Reports"
            },
            {
                "Status": 180,
                "Count": 180
            }
        )

        self.waste_table = self.create_table(
            self.waste_tab,
            ("Material", "Unit", "Accepted", "Rejected"),
            {
                "Material": "Material",
                "Unit": "Unit",
                "Accepted": "Accepted Quantity",
                "Rejected": "Rejected Quantity"
            },
            {
                "Material": 180,
                "Unit": 100,
                "Accepted": 180,
                "Rejected": 180
            }
        )

        self.building_table = self.create_table(
            self.building_tab,
            ("Building", "Count"),
            {
                "Building": "Building Name",
                "Count": "Number of Reports"
            },
            {
                "Building": 250,
                "Count": 200
            }
        )

        self.sales_table = self.create_table(
            self.sales_tab,
            ("Material", "Unit", "Quantity", "Revenue"),
            {
                "Material": "Material",
                "Unit": "Unit",
                "Quantity": "Quantity Sold",
                "Revenue": "Revenue (EGP)"
            },
            {
                "Material": 180,
                "Unit": 100,
                "Quantity": 160,
                "Revenue": 180
            }
        )

    def create_table(
        self,
        parent,
        columns,
        headings,
        widths
    ):

        frame = tk.Frame(parent, bg="white")
        frame.pack(
            fill="both", expand=True, padx=12, pady=12
        )

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            table.heading(
                column,
                text=headings[column]
            )

            table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(
            yscrollcommand=scrollbar.set
        )

        table.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        return table

    def fill_table(self, table, rows):

        for item in table.get_children():
            table.delete(item)

        for row in rows:
            formatted_row = list(row)

            for index, value in enumerate(formatted_row):
                if isinstance(value, float):
                    formatted_row[index] = f"{value:,.2f}"

            table.insert(
                "", tk.END, values=formatted_row
            )

    def refresh_statistics(self):

        try:
            summary = get_summary()

            self.summary_labels["total_reports"].config(
                text=f"{summary['total_reports']:,}"
            )

            self.summary_labels["pending_reports"].config(
                text=f"{summary['pending_reports']:,}"
            )

            self.summary_labels["accepted_waste"].config(
                text=f"{summary['accepted_waste']:,.2f}"
            )

            self.summary_labels["total_revenue"].config(
                text=f"{summary['total_revenue']:,.2f}"
            )

            self.fill_table(
                self.status_table,
                get_reports_by_status()
            )

            self.fill_table(
                self.waste_table,
                get_waste_by_material()
            )

            self.fill_table(
                self.building_table,
                get_reports_by_building()
            )

            self.fill_table(
                self.sales_table,
                get_sales_by_material()
            )

        except Exception as error:
            messagebox.showerror(
                "Statistics Error",
                f"Could not load statistics:\n{error}"
            )
