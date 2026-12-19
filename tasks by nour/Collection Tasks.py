import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

DB_PATH = "new.db"

GREEN = "#087A48"
DARK_GREEN = "#075532"
BG = "#F4F7F4"
WHITE = "#FFFFFF"
TEXT = "#26352C"


def connect_db():
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    return con


class CollectionTasks:

    def __init__(self, root):
        self.root = root
        self.root.title("Smart Campus - Collection Tasks")
        self.root.geometry("1200x720")
        self.root.configure(bg=BG)

        self.create_style()
        self.create_interface()
        self.load_tasks()

    def create_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=WHITE,
            foreground=TEXT,
            rowheight=45,
            font=("Arial", 10),
            fieldbackground=WHITE
        )

        style.configure(
            "Treeview.Heading",
            background="#EAF3ED",
            foreground=DARK_GREEN,
            font=("Arial", 10, "bold"),
            padding=12
        )

    def button(self, parent, text, command):
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=GREEN,
            fg=WHITE,
            font=("Arial", 10, "bold"),
            relief="flat",
            cursor="hand2",
            padx=18,
            pady=10
        )

    def create_interface(self):

        header = tk.Frame(self.root, bg=WHITE, height=75)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="♻ Smart Campus",
            bg=WHITE,
            fg=GREEN,
            font=("Arial", 22, "bold")
        ).pack(side="left", padx=30)

        tk.Label(
            header,
            text="Waste & Recycling Management System",
            bg=WHITE,
            fg="#888888",
            font=("Arial", 11)
        ).pack(side="right", padx=30)

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True)

        sidebar = tk.Frame(main, bg=DARK_GREEN, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="♻",
            bg=DARK_GREEN,
            fg=WHITE,
            font=("Arial", 50)
        ).pack(pady=25)

        for item in [
            "⌂   Dashboard",
            "▤   Reports",
            "☑   Tasks",
            "♻   Sorting",
            "▣   Sales",
            "★   Wallet",
            "▦   Statistics",
            "⚙   Settings",
            "⇦   Logout"
        ]:
            tk.Label(
                sidebar,
                text=item,
                bg="#168653" if "Tasks" in item else DARK_GREEN,
                fg=WHITE,
                font=("Arial", 12, "bold" if "Tasks" in item else "normal"),
                anchor="w",
                padx=20,
                pady=14
            ).pack(fill="x", padx=5, pady=2)

        content = tk.Frame(main, bg=BG)
        content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=30
        )

        title_frame = tk.Frame(content, bg=BG)
        title_frame.pack(fill="x", pady=(0, 25))

        tk.Label(
            title_frame,
            text="Collection Tasks",
            bg=BG,
            fg=TEXT,
            font=("Arial", 25, "bold")
        ).pack(side="left")

        self.button(
            title_frame,
            "+ Assign Task",
            self.assign_task
        ).pack(side="right")

        table_frame = tk.Frame(content, bg=WHITE)
        table_frame.pack(fill="both", expand=True)

        columns = (
            "ID",
            "Area",
            "Assigned To",
            "Date",
            "Status"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        widths = {
            "ID": 60,
            "Area": 250,
            "Assigned To": 180,
            "Date": 150,
            "Status": 150
        }

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(
                col,
                width=widths[col],
                anchor="center"
            )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(
            side="left",
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("Assigned", background="#FFF1D5")
        self.tree.tag_configure("In Progress", background="#E3F0FA")
        self.tree.tag_configure("Completed", background="#E2F3E7")

        search_frame = tk.Frame(content, bg=BG)
        search_frame.pack(fill="x", pady=15)

        self.search_entry = tk.Entry(
            search_frame,
            font=("Arial", 11),
            relief="solid",
            bd=1
        )
        self.search_entry.pack(
            side="left",
            fill="x",
            expand=True,
            ipady=10,
            padx=(0, 10)
        )

        self.search_entry.insert(0, "Search tasks...")
        self.search_entry.bind("<FocusIn>", self.clear_search)
        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_tasks()
        )

        self.button(
            search_frame,
            "Search",
            self.search_tasks
        ).pack(side="right")

        bottom = tk.Frame(content, bg=BG)
        bottom.pack(fill="x")

        tk.Button(
            bottom,
            text="View Details",
            bg=WHITE,
            fg=GREEN,
            font=("Arial", 10, "bold"),
            relief="solid",
            padx=18,
            pady=9,
            command=self.view_details
        ).pack(side="left", padx=(0, 10))

        self.button(
            bottom,
            "Update Status",
            self.update_status
        ).pack(side="left")

    def clear_search(self, event):
        if self.search_entry.get() == "Search tasks...":
            self.search_entry.delete(0, "end")

    def load_tasks(self, keyword=""):

        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            with connect_db() as con:

                rows = con.execute("""
                    SELECT
                        ct.Task_ID,
                        b.Building_Name || ' - ' || wr.Bin_Location,
                        u.First_Name || ' ' || u.Last_Name,
                        ct.Assigned_At,
                        ct.Status

                    FROM CollectionTasks ct

                    JOIN WasteReports wr
                        ON ct.Report_ID = wr.Report_ID

                    JOIN Buildings b
                        ON wr.Building_ID = b.Building_ID

                    JOIN Users u
                        ON ct.Worker_ID = u.User_ID

                    WHERE
                        b.Building_Name LIKE ?
                        OR wr.Bin_Location LIKE ?
                        OR u.First_Name || ' ' || u.Last_Name LIKE ?

                    ORDER BY ct.Task_ID DESC
                """, (
                    f"%{keyword}%",
                    f"%{keyword}%",
                    f"%{keyword}%"
                )).fetchall()

            for row in rows:
                self.tree.insert(
                    "",
                    "end",
                    iid=str(row[0]),
                    values=(
                        row[0],
                        row[1],
                        row[2],
                        row[3][:10] if row[3] else "",
                        row[4]
                    ),
                    tags=(row[4],)
                )

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def search_tasks(self):
        keyword = self.search_entry.get().strip()
        if keyword == "Search tasks...":
            keyword = ""
        self.load_tasks(keyword)

    def selected_task(self):
        selected = self.tree.selection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a task."
            )
            return None

        return int(selected[0])

    def assign_task(self):

        try:
            with connect_db() as con:

                reports = con.execute("""
                    SELECT
                        wr.Report_ID,
                        b.Building_Name,
                        wr.Bin_Location

                    FROM WasteReports wr

                    JOIN Buildings b
                        ON wr.Building_ID = b.Building_ID

                    WHERE wr.Status = 'Approved'

                    AND NOT EXISTS (
                        SELECT 1
                        FROM CollectionTasks ct
                        WHERE ct.Report_ID = wr.Report_ID
                    )
                """).fetchall()

                workers = con.execute("""
                    SELECT User_ID, First_Name, Last_Name
                    FROM Users
                    WHERE Role = 'Worker'
                """).fetchall()

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        if not reports:
            messagebox.showinfo(
                "Information",
                "No approved reports available for assignment."
            )
            return

        if not workers:
            messagebox.showinfo(
                "Information",
                "No workers available."
            )
            return

        window = tk.Toplevel(self.root)
        window.title("Assign Task")
        window.geometry("450x350")
        window.configure(bg=WHITE)
        window.transient(self.root)
        window.grab_set()

        tk.Label(
            window,
            text="Assign New Collection Task",
            bg=WHITE,
            fg=GREEN,
            font=("Arial", 17, "bold")
        ).pack(pady=20)

        tk.Label(
            window,
            text="Select Report",
            bg=WHITE
        ).pack()

        report_var = tk.StringVar()

        report_box = ttk.Combobox(
            window,
            textvariable=report_var,
            state="readonly",
            width=45,
            values=[
                f"{r[0]} - {r[1]} - {r[2]}"
                for r in reports
            ]
        )
        report_box.pack(pady=10)

        tk.Label(
            window,
            text="Select Worker",
            bg=WHITE
        ).pack()

        worker_var = tk.StringVar()

        worker_box = ttk.Combobox(
            window,
            textvariable=worker_var,
            state="readonly",
            width=45,
            values=[
                f"{w[0]} - {w[1]} {w[2]}"
                for w in workers
            ]
        )
        worker_box.pack(pady=10)

        def save():

            if not report_var.get() or not worker_var.get():
                messagebox.showwarning(
                    "Warning",
                    "Please select a report and worker."
                )
                return

            report_id = int(report_var.get().split(" - ")[0])
            worker_id = int(worker_var.get().split(" - ")[0])

            try:
                with connect_db() as con:

                    con.execute("""
                        INSERT INTO CollectionTasks
                        (Report_ID, Worker_ID, Status)
                        VALUES (?, ?, 'Assigned')
                    """, (report_id, worker_id))

                window.destroy()
                self.load_tasks()

                messagebox.showinfo(
                    "Success",
                    "Task assigned successfully."
                )

            except sqlite3.Error as e:
                messagebox.showerror("Database Error", str(e))

        self.button(
            window,
            "Assign Task",
            save
        ).pack(pady=20)

    def view_details(self):

        task_id = self.selected_task()
        if task_id is None:
            return

        try:
            with connect_db() as con:

                row = con.execute("""
                    SELECT
                        ct.Task_ID,
                        ct.Status,
                        ct.Assigned_At,
                        ct.Started_At,
                        ct.Completed_At,
                        wr.Bin_Location,
                        wr.Description,
                        b.Building_Name,
                        u.First_Name || ' ' || u.Last_Name

                    FROM CollectionTasks ct

                    JOIN WasteReports wr
                        ON ct.Report_ID = wr.Report_ID

                    JOIN Buildings b
                        ON wr.Building_ID = b.Building_ID

                    JOIN Users u
                        ON ct.Worker_ID = u.User_ID

                    WHERE ct.Task_ID = ?
                """, (task_id,)).fetchone()

            if not row:
                return

            window = tk.Toplevel(self.root)
            window.title("Task Details")
            window.geometry("430x450")
            window.configure(bg=WHITE)

            tk.Label(
                window,
                text="Collection Task Details",
                bg=WHITE,
                fg=GREEN,
                font=("Arial", 18, "bold")
            ).pack(pady=20)

            labels = [
                "Task ID", "Status", "Assigned At",
                "Started At", "Completed At",
                "Location", "Description", "Building", "Worker"
            ]

            for label, value in zip(labels, row):
                tk.Label(
                    window,
                    text=f"{label}: {value or '-'}",
                    bg=WHITE,
                    fg=TEXT,
                    font=("Arial", 10),
                    anchor="w",
                    wraplength=370
                ).pack(fill="x", padx=25, pady=6)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def update_status(self):

        task_id = self.selected_task()
        if task_id is None:
            return

        try:
            with connect_db() as con:

                row = con.execute("""
                    SELECT Status, Report_ID
                    FROM CollectionTasks
                    WHERE Task_ID = ?
                """, (task_id,)).fetchone()

                if not row:
                    return

                status, report_id = row

                transitions = {
                    "Assigned": "In Progress",
                    "In Progress": "Completed"
                }

                if status == "Completed":
                    messagebox.showinfo(
                        "Information",
                        "Task is already completed."
                    )
                    return

                new_status = transitions.get(status)

                if not new_status:
                    return

                if not messagebox.askyesno(
                    "Confirm",
                    f"Change status to {new_status}?"
                ):
                    return

                if new_status == "In Progress":

                    con.execute("""
                        UPDATE CollectionTasks
                        SET Status = ?,
                            Started_At = CURRENT_TIMESTAMP
                        WHERE Task_ID = ?
                    """, (new_status, task_id))

                else:

                    con.execute("""
                        UPDATE CollectionTasks
                        SET Status = ?,
                            Completed_At = CURRENT_TIMESTAMP
                        WHERE Task_ID = ?
                    """, (new_status, task_id))

                    con.execute("""
                        UPDATE WasteReports
                        SET Status = 'Completed'
                        WHERE Report_ID = ?
                    """, (report_id,))

            self.load_tasks()

            messagebox.showinfo(
                "Success",
                f"Task status updated to {new_status}."
            )

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = CollectionTasks(root)
    root.mainloop()
