
import tkinter as tk
from tkinter import messagebox


class DashboardFrame(tk.Frame):

    def __init__(self, parent, user, on_logout):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user
        self.on_logout = on_logout

        self.create_widgets()

    # ==========================================
    # CREATE DASHBOARD INTERFACE
    # ==========================================

    def create_widgets(self):

        # Header
        header = tk.Frame(
            self,
            bg="#176B45",
            height=85,
            padx=25
        )

        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="Smart Campus",
            font=("Arial", 22, "bold"),
            bg="#176B45",
            fg="white"
        ).pack(side="left", pady=20)

        logout_button = tk.Button(
            header,
            text="Logout",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#176B45",
            activebackground="#E4EFE8",
            activeforeground="#176B45",
            relief="flat",
            cursor="hand2",
            command=self.logout
        )

        logout_button.pack(side="right", pady=24)

        # Welcome Section
        first_name = self.user.get("First_Name") or ""
        last_name = self.user.get("Last_Name") or ""

        full_name = f"{first_name} {last_name}".strip()

        if not full_name:
            full_name = self.user.get("Email", "User")

        role = self.user.get("Role", "User")

        welcome_frame = tk.Frame(
            self,
            bg="#F3F7F4",
            padx=35,
            pady=25
        )

        welcome_frame.pack(fill="x")

        tk.Label(
            welcome_frame,
            text=f"Welcome, {full_name}!",
            font=("Arial", 22, "bold"),
            bg="#F3F7F4",
            fg="#214A34"
        ).pack(anchor="w")

        tk.Label(
            welcome_frame,
            text=f"Role: {role}",
            font=("Arial", 11),
            bg="#F3F7F4",
            fg="#68756D"
        ).pack(anchor="w", pady=(5, 0))

        # Modules Section
        content = tk.Frame(
            self,
            bg="#F3F7F4",
            padx=35,
            pady=10
        )

        content.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            content,
            text="System Modules",
            font=("Arial", 17, "bold"),
            bg="#F3F7F4",
            fg="#214A34"
        ).pack(
            anchor="w",
            pady=(0, 18)
        )

                # Available modules based on user role
        user_role = str(role).strip().lower()

        if user_role == "admin":
            modules = [
                "Waste Reports",
                "Collection Tasks",
                "Sorting Details",
                "Recycling Sales",
                "Green Points Wallet",
                "Reports & Statistics"
            ]
        elif user_role == "worker":
            modules = [
                "Collection Tasks",
                "Sorting Details",
                "Waste Reports"
            ]
        else:  # Student
            modules = [
                "Waste Reports",
                "Green Points Wallet",
                "Reports & Statistics"
            ]


        buttons_frame = tk.Frame(
            content,
            bg="#F3F7F4"
        )

        buttons_frame.pack(
            fill="both",
            expand=True
        )

        # Create module buttons
        for index, module_name in enumerate(modules):

            row = index // 3
            column = index % 3

            buttons_frame.grid_columnconfigure(
                column,
                weight=1
            )

            buttons_frame.grid_rowconfigure(
                row,
                weight=1
            )

            module_button = tk.Button(
                buttons_frame,
                text=module_name,
                font=("Arial", 12, "bold"),
                bg="white",
                fg="#176B45",
                activebackground="#E4EFE8",
                activeforeground="#176B45",
                relief="solid",
                bd=1,
                cursor="hand2",
                command=lambda name=module_name:
                    self.open_module(name)
            )

            module_button.grid(
                row=row,
                column=column,
                padx=10,
                pady=10,
                sticky="nsew"
            )

        # Footer
        tk.Label(
            self,
            text="Smart Campus Waste & Recycling Management System",
            font=("Arial", 9),
            bg="#F3F7F4",
            fg="#829087"
        ).pack(pady=12)

    # ==========================================
    # OPEN SELECTED MODULE
    # ==========================================

    def open_module(self, module_name):

        try:

            # Import only the requested screen
            # This prevents missing screen imports
            # from affecting Login and Dashboard startup.

            if module_name == "Waste Reports":

                from reports import ReportsFrame
                screen_class = ReportsFrame

            elif module_name == "Collection Tasks":

                from tasks import TasksFrame
                screen_class = TasksFrame

            elif module_name == "Sorting Details":

                from sorting import SortingFrame
                screen_class = SortingFrame

            elif module_name == "Recycling Sales":

                from sales import SalesFrame
                screen_class = SalesFrame

            elif module_name == "Green Points Wallet":

                from green_points import GreenPointsFrame
                screen_class = GreenPointsFrame

            elif module_name == "Reports & Statistics":

                from statistics_screen import StatisticsFrame
                screen_class = StatisticsFrame

            else:

                messagebox.showerror(
                    "Module Error",
                    "The selected screen was not found.",
                    parent=self
                )

                return

            # Create a separate window
            window = tk.Toplevel(self)

            window.title(module_name)
            window.geometry("1150x750")
            window.minsize(900, 600)
            window.configure(bg="#F3F7F4")

            # Toolbar
            toolbar = tk.Frame(
                window,
                bg="#176B45",
                padx=15,
                pady=8
            )

            toolbar.pack(fill="x")

            back_button = tk.Button(
                toolbar,
                text="Back to Dashboard",
                font=("Arial", 10, "bold"),
                bg="white",
                fg="#176B45",
                activebackground="#E4EFE8",
                relief="flat",
                cursor="hand2",
                command=window.destroy
            )

            back_button.pack(side="left")

            # Create the selected screen
            screen = screen_class(
                window,
                self.user
            )

            screen.pack(
                fill="both",
                expand=True
            )

        except Exception as error:

            # Close an incomplete window if one was created
            if "window" in locals():
                try:
                    window.destroy()
                except tk.TclError:
                    pass

            messagebox.showerror(
                "Screen Error",
                f"Could not open {module_name}.\n\n"
                f"Error details:\n{error}",
                parent=self
            )

    # ==========================================
    # LOGOUT
    # ==========================================

    def logout(self):

        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=self
        )

        if answer:
            self.on_logout()
