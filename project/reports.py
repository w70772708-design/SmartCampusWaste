import tkinter as tk
from tkinter import ttk, messagebox
from reports_backend import get_buildings, add_report, get_reports, update_report_status


class ReportsFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")
        self.user = user
        self.building_map = {}

        self.create_widgets()
        self.load_buildings()
        self.refresh_reports()

    def create_widgets(self):
        tk.Label(
            self, text="Waste Reports", font=("Arial", 23, "bold"),
            fg="#176B45", bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(20, 12))

        form = tk.LabelFrame(
            self, text="Create New Report", font=("Arial", 11, "bold"),
            bg="white", fg="#176B45", padx=15, pady=12
        )
        form.pack(fill="x", padx=25, pady=8)

        tk.Label(form, text="Bin Location", bg="white").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.location_entry = tk.Entry(form, width=25)
        self.location_entry.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        tk.Label(form, text="Building", bg="white").grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.building_combo = ttk.Combobox(form, state="readonly", width=23)
        self.building_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Label(form, text="Report Type", bg="white").grid(row=0, column=2, sticky="w", padx=5, pady=5)
        self.type_combo = ttk.Combobox(
            form, values=["Bin Issue", "Recycling Submission"], state="readonly", width=22
        )
        self.type_combo.grid(row=1, column=2, padx=5, pady=5, sticky="ew")
        self.type_combo.current(0)

        tk.Label(form, text="Description", bg="white").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.description_entry = tk.Entry(form, width=70)
        self.description_entry.grid(row=3, column=0, columnspan=3, padx=5, pady=5, sticky="ew")

        tk.Button(
            form, text="Submit Report", bg="#176B45", fg="white",
            relief="flat", cursor="hand2", command=self.submit_report
        ).grid(row=4, column=0, columnspan=3, sticky="ew", padx=5, pady=10, ipady=5)

        for column in range(3):
            form.grid_columnconfigure(column, weight=1)

        # Search & Filter section
        search_frame = tk.Frame(self, bg="#F3F7F4")
        search_frame.pack(fill="x", padx=25, pady=(12, 5))

        tk.Label(search_frame, text="Search:", font=("Arial", 10, "bold"), bg="#F3F7F4").pack(side="left", padx=(0, 5))
        self.search_entry = tk.Entry(search_frame, width=25)
        self.search_entry.pack(side="left", padx=5)

        tk.Label(search_frame, text="Filter Status:", font=("Arial", 10, "bold"), bg="#F3F7F4").pack(side="left", padx=(10, 5))
        self.filter_combo = ttk.Combobox(
            search_frame, values=["All", "Pending", "Approved", "Rejected", "Completed"],
            state="readonly", width=15
        )
        self.filter_combo.pack(side="left", padx=5)
        self.filter_combo.set("All")

        tk.Button(search_frame, text="Apply Search & Filter", command=self.search_reports).pack(side="left", padx=5)
        tk.Button(search_frame, text="Reset", command=self.refresh_reports).pack(side="left", padx=5)

        # Table
        table_frame = tk.Frame(self, bg="white")
        table_frame.pack(fill="both", expand=True, padx=25, pady=8)

        columns = ("ID", "Location", "Building", "Type", "Status", "Created", "Reporter")
        self.reports_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=9)

        headings = {
            "ID": "Report ID", "Location": "Bin Location", "Building": "Building",
            "Type": "Report Type", "Status": "Status", "Created": "Created At", "Reporter": "Reported By"
        }
        widths = {"ID": 65, "Location": 130, "Building": 130, "Type": 130, "Status": 90, "Created": 135, "Reporter": 130}

        for col in columns:
            self.reports_table.heading(col, text=headings[col])
            self.reports_table.column(col, width=widths[col], anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.reports_table.yview)
        self.reports_table.configure(yscrollcommand=scrollbar.set)
        self.reports_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Update status section (Admin only)
        if str(self.user.get("Role", "")).strip().lower() == "admin":
            update_frame = tk.Frame(self, bg="#F3F7F4")
            update_frame.pack(fill="x", padx=25, pady=(5, 18))

            tk.Label(update_frame, text="New Status:", bg="#F3F7F4").pack(side="left", padx=5)
            self.status_combo = ttk.Combobox(
                update_frame, values=["Pending", "Approved", "Rejected", "Completed"],
                state="readonly", width=18
            )
            self.status_combo.pack(side="left", padx=5)
            self.status_combo.set("Approved")

            tk.Button(
                update_frame, text="Update Selected Report", bg="#176B45",
                fg="white", relief="flat", command=self.change_status
            ).pack(side="left", padx=8)

    def load_buildings(self):
        try:
            buildings = get_buildings()
            self.building_map = {f"{bid} - {name}": bid for bid, name in buildings}
            self.building_combo["values"] = list(self.building_map.keys())
            if buildings:
                self.building_combo.current(0)
        except Exception as error:
            messagebox.showerror("Database Error", f"Could not load buildings:\n{error}")

    def submit_report(self):
        location = self.location_entry.get()
        description = self.description_entry.get()
        report_type = self.type_combo.get()
        building_choice = self.building_combo.get()

        if not building_choice:
            messagebox.showwarning("Missing Building", "Please select a building.")
            return

        try:
            report_id = add_report(
                location, description, self.user["User_ID"],
                self.building_map[building_choice], report_type
            )
            messagebox.showinfo("Success", f"Report #{report_id} has been submitted.")
            self.location_entry.delete(0, tk.END)
            self.description_entry.delete(0, tk.END)
            self.refresh_reports()
        except Exception as error:
            messagebox.showerror("Report Error", str(error))

    def refresh_reports(self):
        self.search_entry.delete(0, tk.END)
        self.filter_combo.set("All")
        self.load_reports("", "All")

    def search_reports(self):
        self.load_reports(self.search_entry.get(), self.filter_combo.get())

    def load_reports(self, search_text, status_filter):
        for item in self.reports_table.get_children():
            self.reports_table.delete(item)
        try:
            for r in get_reports(search_text, status_filter):
                self.reports_table.insert(
                    "", tk.END,
                    values=(r[0], r[1], r[5] or "Unknown", r[6], r[3], r[4], r[7] or "Unknown")
                )
        except Exception as error:
            messagebox.showerror("Database Error", f"Could not load reports:\n{error}")

    def change_status(self):
        selected = self.reports_table.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a report first.")
            return
        report_id = self.reports_table.item(selected[0], "values")[0]
        try:
            update_report_status(report_id, self.status_combo.get(), self.user["User_ID"])
            messagebox.showinfo("Success", "Report status updated successfully.")
            self.refresh_reports()
        except Exception as error:
            messagebox.showerror("Update Error", str(error))
