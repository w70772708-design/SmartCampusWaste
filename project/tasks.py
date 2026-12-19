import tkinter as tk
from tkinter import ttk, messagebox

from tasks_backend import (
    get_reports_for_tasks,
    get_workers,
    create_collection_task,
    get_collection_tasks,
    update_task_status
)


class TasksFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user
        self.report_map = {}
        self.worker_map = {}

        self.create_widgets()
        self.load_options()
        self.refresh_tasks()

    def create_widgets(self):
        tk.Label(
            self,
            text="Collection Tasks",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(20, 12))

        form = tk.LabelFrame(
            self,
            text="Create Collection Task",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#176B45",
            padx=15,
            pady=12
        )
        form.pack(fill="x", padx=25, pady=8)

        tk.Label(form, text="Select Report", bg="white").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.report_combo = ttk.Combobox(form, state="readonly", width=38)
        self.report_combo.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

        tk.Label(form, text="Assign Worker", bg="white").grid(row=0, column=1, sticky="w", padx=5, pady=5)
        self.worker_combo = ttk.Combobox(form, state="readonly", width=38)
        self.worker_combo.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        tk.Button(
            form,
            text="Create Task",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.create_task
        ).grid(row=2, column=0, columnspan=2, padx=5, pady=10, sticky="ew", ipady=6)

        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        toolbar = tk.Frame(self, bg="#F3F7F4")
        toolbar.pack(fill="x", padx=25, pady=(12, 5))

        tk.Button(toolbar, text="Refresh Tasks", command=self.refresh_tasks).pack(side="left")

        table_frame = tk.Frame(self, bg="white")
        table_frame.pack(fill="both", expand=True, padx=25, pady=8)

        columns = (
            "Task_ID", "Report_ID", "Location", "Worker",
            "Status", "Assigned_At", "Started_At", "Completed_At"
        )

        self.tasks_table = ttk.Treeview(table_frame, columns=columns, show="headings", height=11)

        headings = {
            "Task_ID": "Task ID",
            "Report_ID": "Report ID",
            "Location": "Bin Location",
            "Worker": "Assigned Worker",
            "Status": "Status",
            "Assigned_At": "Assigned At",
            "Started_At": "Started At",
            "Completed_At": "Completed At"
        }

        widths = {
            "Task_ID": 65,
            "Report_ID": 75,
            "Location": 130,
            "Worker": 130,
            "Status": 100,
            "Assigned_At": 130,
            "Started_At": 130,
            "Completed_At": 130
        }

        for column in columns:
            self.tasks_table.heading(column, text=headings[column])
            self.tasks_table.column(column, width=widths[column], anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tasks_table.yview)
        self.tasks_table.configure(yscrollcommand=scrollbar.set)
        self.tasks_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        update_frame = tk.Frame(self, bg="#F3F7F4")
        update_frame.pack(fill="x", padx=25, pady=(5, 18))

        tk.Label(update_frame, text="New Task Status:", bg="#F3F7F4").pack(side="left", padx=5)

        self.status_combo = ttk.Combobox(
            update_frame,
            values=["Assigned", "In Progress", "Completed"],
            state="readonly",
            width=18
        )
        self.status_combo.pack(side="left", padx=5)
        self.status_combo.set("In Progress")

        tk.Button(
            update_frame,
            text="Update Selected Task",
            bg="#176B45",
            fg="white",
            relief="flat",
            command=self.change_status
        ).pack(side="left", padx=8)

    def load_options(self):
        try:
            reports = get_reports_for_tasks()
            self.report_map = {
                f"Report #{report_id} - {location} ({status})": report_id
                for report_id, location, status in reports
            }
            self.report_combo["values"] = list(self.report_map.keys())
            if reports:
                self.report_combo.current(0)

            workers = get_workers()
            self.worker_map = {
                f"{user_id} - {first_name} {last_name} ({role})": user_id
                for user_id, first_name, last_name, role in workers
            }
            self.worker_combo["values"] = list(self.worker_map.keys())
            if workers:
                self.worker_combo.current(0)
        except Exception as error:
            messagebox.showerror("Loading Error", f"Could not load reports or users:\n{error}")

    def create_task(self):
        report_choice = self.report_combo.get()
        worker_choice = self.worker_combo.get()

        if not report_choice:
            messagebox.showwarning("Missing Report", "Please select a report.")
            return
        if not worker_choice:
            messagebox.showwarning("Missing Worker", "Please select a worker.")
            return

        report_id = self.report_map[report_choice]
        worker_id = self.worker_map[worker_choice]

        try:
            task_id = create_collection_task(report_id, worker_id)
            messagebox.showinfo("Success", f"Collection task #{task_id} created successfully.")
            self.load_options()
            self.refresh_tasks()
        except Exception as error:
            messagebox.showerror("Task Error", str(error))

    def refresh_tasks(self):
        for item in self.tasks_table.get_children():
            self.tasks_table.delete(item)
        try:
            tasks = get_collection_tasks()
            for task in tasks:
                self.tasks_table.insert("", tk.END, values=task)
            self.load_options()
        except Exception as error:
            messagebox.showerror("Database Error", f"Could not load tasks:\n{error}")

    def change_status(self):
        selected = self.tasks_table.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a task first.")
            return

        task_values = self.tasks_table.item(selected[0], "values")
        task_id = task_values[0]
        new_status = self.status_combo.get()

        try:
            update_task_status(task_id, new_status)
            messagebox.showinfo("Success", "Task status updated successfully.")
            self.refresh_tasks()
        except Exception as error:
            messagebox.showerror("Update Error", str(error))
