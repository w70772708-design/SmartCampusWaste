
import tkinter as tk
from tkinter import ttk, messagebox

from sorting_backend import (
    get_completed_tasks,
    get_materials,
    add_sorting_detail,
    get_sorting_details
)


class SortingFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user
        self.task_map = {}
        self.material_map = {}

        self.create_widgets()
        self.load_options()
        self.refresh_details()

    def create_widgets(self):

        tk.Label(
            self,
            text="Sorting Details",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(20, 12))

        form = tk.LabelFrame(
            self,
            text="Record Sorting Results",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#176B45",
            padx=15,
            pady=12
        )
        form.pack(fill="x", padx=25, pady=8)

        tk.Label(
            form,
            text="Collection Task",
            bg="white"
        ).grid(row=0, column=0, sticky="w", padx=5, pady=5)

        self.task_combo = ttk.Combobox(
            form,
            state="readonly",
            width=35
        )
        self.task_combo.grid(
            row=1, column=0, sticky="ew", padx=5, pady=5
        )

        tk.Label(
            form,
            text="Material",
            bg="white"
        ).grid(row=0, column=1, sticky="w", padx=5, pady=5)

        self.material_combo = ttk.Combobox(
            form,
            state="readonly",
            width=28
        )
        self.material_combo.grid(
            row=1, column=1, sticky="ew", padx=5, pady=5
        )

        tk.Label(
            form,
            text="Accepted Quantity",
            bg="white"
        ).grid(row=2, column=0, sticky="w", padx=5, pady=5)

        self.accepted_entry = tk.Entry(form)
        self.accepted_entry.grid(
            row=3, column=0, sticky="ew", padx=5, pady=5
        )

        tk.Label(
            form,
            text="Rejected Quantity",
            bg="white"
        ).grid(row=2, column=1, sticky="w", padx=5, pady=5)

        self.rejected_entry = tk.Entry(form)
        self.rejected_entry.grid(
            row=3, column=1, sticky="ew", padx=5, pady=5
        )

        tk.Label(
            form,
            text="Rejection Reason",
            bg="white"
        ).grid(row=4, column=0, sticky="w", padx=5, pady=5)

        self.reason_entry = tk.Entry(form)
        self.reason_entry.grid(
            row=5, column=0, columnspan=2,
            sticky="ew", padx=5, pady=5
        )

        tk.Button(
            form,
            text="Save Sorting Results",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.save_details
        ).grid(
            row=6, column=0, columnspan=2,
            sticky="ew", padx=5, pady=10, ipady=6
        )

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        tk.Button(
            self,
            text="Refresh",
            command=self.refresh_details
        ).pack(anchor="w", padx=25, pady=8)

        table_frame = tk.Frame(self, bg="white")
        table_frame.pack(
            fill="both", expand=True, padx=25, pady=8
        )

        columns = (
            "Sorting_ID",
            "Task_ID",
            "Material",
            "Accepted",
            "Rejected",
            "Unit",
            "Sorted_At",
            "Reason"
        )

        self.details_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "Sorting_ID": "Sorting ID",
            "Task_ID": "Task ID",
            "Material": "Material",
            "Accepted": "Accepted",
            "Rejected": "Rejected",
            "Unit": "Unit",
            "Sorted_At": "Sorted At",
            "Reason": "Rejection Reason"
        }

        widths = {
            "Sorting_ID": 75,
            "Task_ID": 70,
            "Material": 110,
            "Accepted": 85,
            "Rejected": 85,
            "Unit": 65,
            "Sorted_At": 135,
            "Reason": 180
        }

        for column in columns:
            self.details_table.heading(
                column, text=headings[column]
            )
            self.details_table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.details_table.yview
        )

        self.details_table.configure(
            yscrollcommand=scrollbar.set
        )

        self.details_table.pack(
            side="left", fill="both", expand=True
        )
        scrollbar.pack(side="right", fill="y")

    def load_options(self):

        try:
            tasks = get_completed_tasks()

            self.task_map = {
                f"Task #{task_id} - Report #{report_id} - {location or ''}":
                    task_id
                for task_id, report_id, location in tasks
            }

            self.task_combo["values"] = list(
                self.task_map.keys()
            )

            if tasks:
                self.task_combo.current(0)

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

    def save_details(self):

        task_choice = self.task_combo.get()
        material_choice = self.material_combo.get()

        if not task_choice or not material_choice:
            messagebox.showwarning(
                "Missing Information",
                "Please select a task and material."
            )
            return

        accepted = self.accepted_entry.get().strip() or "0"
        rejected = self.rejected_entry.get().strip() or "0"
        reason = self.reason_entry.get()

        try:
            sorting_id = add_sorting_detail(
                self.task_map[task_choice],
                self.material_map[material_choice],
                accepted,
                rejected,
                reason
            )

            messagebox.showinfo(
                "Success",
                f"Sorting record #{sorting_id} saved."
            )

            self.accepted_entry.delete(0, tk.END)
            self.rejected_entry.delete(0, tk.END)
            self.reason_entry.delete(0, tk.END)

            self.refresh_details()

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Invalid Information", str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )

    def refresh_details(self):

        for item in self.details_table.get_children():
            self.details_table.delete(item)

        try:
            details = get_sorting_details()

            for detail in details:
                self.details_table.insert(
                    "", tk.END, values=detail
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )
