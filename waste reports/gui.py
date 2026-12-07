import tkinter as tk
from tkinter import messagebox, ttk

class WasteAppGUI:
    def __init__(self, root, backend):
        self.root = root
        self.backend = backend
        
        self.root.title("Waste Reports Management")
        self.root.geometry("1050x600")
        self.root.configure(bg="#f4f6f9")
        self.root.resizable(False, False)

        # Color scheme
        self.SIDEBAR_BG = "#135427"
        self.SIDEBAR_HOVER = "#1b6e37"
        self.ACCENT_GREEN = "#1f8c42"
        self.BG_COLOR = "#f4f6f9"
        self.TEXT_DARK = "#111827"
        self.TEXT_LIGHT = "#ffffff"

        self.setup_sidebar()
        self.setup_main_content()
        self.load_data()

    def setup_sidebar(self):
        sidebar = tk.Frame(self.root, bg=self.SIDEBAR_BG, width=220, height=600)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        logo_frame = tk.Frame(sidebar, bg=self.SIDEBAR_BG)
        logo_frame.pack(anchor="w", padx=20, pady=25)

        logo_icon = tk.Label(logo_frame, text="♻", font=("Arial", 22), fg="#86efac", bg=self.SIDEBAR_BG)
        logo_icon.pack(side="left", padx=(0, 10))

        logo_text = tk.Label(logo_frame, text="Waste Reports", font=("Arial", 12, "bold"), fg=self.TEXT_LIGHT, bg=self.SIDEBAR_BG)
        logo_text.pack(side="left")

        menu_items = [
            ("🏠", "Dashboard"),
            ("📁", "Reports"),
            ("📋", "Tasks"),
            ("🔄", "Sorting"),
            ("🏷️", "Sales"),
            ("💰", "Wallet"),
            ("📊", "Statistics"),
            ("⚙️", "Settings"),
            ("🚪", "Logout")
        ]

        for icon, text in menu_items:
            btn_frame = tk.Frame(sidebar, bg=self.SIDEBAR_BG, cursor="hand2")
            btn_frame.pack(fill="x", padx=10, pady=4)
            
            lbl_icon = tk.Label(btn_frame, text=icon, font=("Arial", 12), fg=self.TEXT_LIGHT, bg=self.SIDEBAR_BG, width=3)
            lbl_icon.pack(side="left", padx=5, pady=8)
            
            lbl_text = tk.Label(btn_frame, text=text, font=("Arial", 11), fg=self.TEXT_LIGHT, bg=self.SIDEBAR_BG, anchor="w")
            lbl_text.pack(side="left", fill="x", expand=True)
            
            def on_enter(e, f=btn_frame): f.config(bg=self.SIDEBAR_HOVER)
            def on_leave(e, f=btn_frame): f.config(bg=self.SIDEBAR_BG)
            
            btn_frame.bind("<Enter>", on_enter)
            btn_frame.bind("<Leave>", on_leave)

    def setup_main_content(self):
        main_content = tk.Frame(self.root, bg=self.BG_COLOR)
        main_content.pack(side="right", fill="both", expand=True, padx=25, pady=25)

        # Header Section
        header_frame = tk.Frame(main_content, bg=self.BG_COLOR)
        header_frame.pack(fill="x", pady=(0, 20))

        title_label = tk.Label(header_frame, text="Waste Reports", font=("Arial", 18, "bold"), fg=self.TEXT_DARK, bg=self.BG_COLOR)
        title_label.pack(side="left")

        new_btn = tk.Button(header_frame, text="+ New Report", font=("Arial", 10, "bold"), fg=self.TEXT_LIGHT, bg=self.ACCENT_GREEN, 
                            activebackground="#155e29", activeforeground=self.TEXT_LIGHT, bd=0, padx=15, pady=8, cursor="hand2",
                            command=self.open_new_report_window)
        new_btn.pack(side="right")

        # Table Frame
        table_frame = tk.Frame(main_content, bg="white", bd=1, relief="solid")
        table_frame.pack(fill="both", expand=True, pady=(0, 15))

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", background="#f3f4f6", foreground="#374151", font=("Arial", 10, "bold"), relief="flat")
        style.configure("Treeview", background="white", foreground="#1f2937", rowheight=35, fieldbackground="white", font=("Arial", 10))
        style.map("Treeview", background=[('selected', '#e5e7eb')])

        columns = ("id", "location", "issue", "date", "status", "actions")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", selectmode="browse")

        self.tree.heading("id", text="#")
        self.tree.heading("location", text="Location")
        self.tree.heading("issue", text="Issue Type")
        self.tree.heading("date", text="Date")
        self.tree.heading("status", text="Status")
        self.tree.heading("actions", text="Actions (Double Click)")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("location", width=180, anchor="w")
        self.tree.column("issue", width=140, anchor="w")
        self.tree.column("date", width=140, anchor="center")
        self.tree.column("status", width=110, anchor="center")
        self.tree.column("actions", width=150, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=2, pady=2)
        
        # ربط النقر المزدوج على السطر لفتح نافذة التعديل أو تغيير الأكشن
        self.tree.bind("<Double-1>", self.on_row_double_click)

        # Search Bar Section
        search_frame = tk.Frame(main_content, bg=self.BG_COLOR)
        search_frame.pack(fill="x")

        self.search_entry = tk.Entry(search_frame, font=("Arial", 11), fg=self.TEXT_DARK, bg="white", bd=1, relief="solid")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))

        search_btn = tk.Button(search_frame, text="Search", font=("Arial", 10, "bold"), fg=self.TEXT_LIGHT, bg=self.ACCENT_GREEN,
                               activebackground="#155e29", activeforeground=self.TEXT_LIGHT, bd=0, padx=20, pady=8, cursor="hand2",
                               command=self.perform_search)
        search_btn.pack(side="right")

    def load_data(self, query=""):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        rows = self.backend.get_reports_data(query)
        for row in rows:
            report_id, location, report_type, date, status = row
            self.tree.insert("", "end", values=(report_id, location, report_type, date, status, "👁 View / ✏️ Edit"))

    def perform_search(self):
        query = self.search_entry.get().strip()
        self.load_data(query)

    def on_row_double_click(self, event):
        """فتح نافذة عند النقر المزدوج على الصف لتغيير الـ Status أو حذف التقرير"""
        selected_item = self.tree.selection()
        if not selected_item:
            return
        
        row_values = self.tree.item(selected_item, "values")
        report_id = row_values[0]
        current_status = row_values[4]

        action_win = tk.Toplevel(self.root)
        action_win.title(f"Manage Report #{report_id}")
        action_win.geometry("350x280")
        action_win.configure(bg="#f4f6f9")
        action_win.grab_set()

        tk.Label(action_win, text=f"Manage Report ID: {report_id}", font=("Arial", 12, "bold"), bg="#f4f6f9", fg="#111827").pack(pady=15)

        # Change Status Section
        tk.Label(action_win, text="Change Status:", bg="#f4f6f9", font=("Arial", 10, "bold")).pack(anchor="w", padx=30)
        status_cb = ttk.Combobox(action_win, values=["Pending", "In Progress", "Resolved", "Approved", "Rejected", "Completed"], font=("Arial", 11), width=25, state="readonly")
        status_cb.set(current_status if current_status in ["Pending", "In Progress", "Resolved", "Approved", "Rejected", "Completed"] else "Pending")
        status_cb.pack(pady=5, padx=30)

        def update_status_action():
            new_stat = status_cb.get()
            success, msg = self.backend.change_status(report_id, new_stat)
            if success:
                messagebox.showinfo("Success", msg, parent=action_win)
                action_win.destroy()
                self.load_data()
            else:
                messagebox.showerror("Error", msg, parent=action_win)

        update_btn = tk.Button(action_win, text="Update Status", font=("Arial", 9, "bold"), bg="#1f8c42", fg="white", padx=15, pady=6, command=update_status_action, cursor="hand2")
        update_btn.pack(pady=8)

        def delete_action():
            if messagebox.askyesno("Confirm", "Are you sure you want to delete/hide this report?", parent=action_win):
                success, msg = self.backend.remove_report(report_id)
                if success:
                    messagebox.showinfo("Success", msg, parent=action_win)
                    action_win.destroy()
                    self.load_data()
                else:
                    messagebox.showerror("Error", msg, parent=action_win)

        delete_btn = tk.Button(action_win, text="Delete / Hide Report", font=("Arial", 9, "bold"), bg="#dc2626", fg="white", padx=10, pady=6, command=delete_action, cursor="hand2")
        delete_btn.pack(pady=5)

    def open_new_report_window(self):
        """Open a popup window to create and submit a new report"""
        win = tk.Toplevel(self.root)
        win.title("Create New Report")
        win.geometry("400x320")
        win.configure(bg="#f4f6f9")
        win.grab_set()

        tk.Label(win, text="Add New Waste Report", font=("Arial", 14, "bold"), bg="#f4f6f9", fg="#111827").pack(pady=15)

        # Bin Location
        tk.Label(win, text="Bin Location:", bg="#f4f6f9", font=("Arial", 10, "bold")).pack(anchor="w", padx=30)
        loc_entry = tk.Entry(win, font=("Arial", 11), width=30)
        loc_entry.pack(pady=5, padx=30)

        # Report Type
        tk.Label(win, text="Report Type:", bg="#f4f6f9", font=("Arial", 10, "bold")).pack(anchor="w", padx=30)
        type_cb = ttk.Combobox(win, values=["Bin Issue", "Recycling Submission"], font=("Arial", 11), width=28, state="readonly")
        type_cb.set("Bin Issue")
        type_cb.pack(pady=5, padx=30)

        # Users Dropdown Data
        users = self.backend.load_users()
        user_dict = {name: u_id for u_id, name in users}

        tk.Label(win, text="User:", bg="#f4f6f9", font=("Arial", 10, "bold")).pack(anchor="w", padx=30)
        user_cb = ttk.Combobox(win, values=list(user_dict.keys()), font=("Arial", 11), width=28, state="readonly")
        if user_dict: user_cb.current(0)
        user_cb.pack(pady=5, padx=30)

        def save_report():
            loc = loc_entry.get().strip()
            r_type = type_cb.get()
            u_name = user_cb.get()
            u_id = user_dict.get(u_name, 1)

            success, msg = self.backend.add_new_report(loc, u_id, r_type)
            if success:
                messagebox.showinfo("Success", msg, parent=win)
                win.destroy()
                self.load_data()
            else:
                messagebox.showerror("Error", msg, parent=win)

        submit_btn = tk.Button(win, text="Save Report", font=("Arial", 10, "bold"), bg="#1f8c42", fg="white", padx=20, pady=8, command=save_report, cursor="hand2")
        submit_btn.pack(pady=20)