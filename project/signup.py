
import tkinter as tk
from tkinter import messagebox

from auth import register_user


class SignupFrame(tk.Frame):

    def __init__(self, parent, on_signup_success, on_back):
        super().__init__(parent, bg="#F3F7F4")

        self.on_signup_success = on_signup_success
        self.on_back = on_back

        self.create_widgets()

    def create_widgets(self):

        card = tk.Frame(
            self,
            bg="white",
            padx=40,
            pady=22,
            highlightbackground="#D8E5DB",
            highlightthickness=1
        )

        card.place(
            relx=0.5,
            rely=0.5,
            anchor="center"
        )

        tk.Label(
            card,
            text="Create Account",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="white"
        ).pack(pady=(0, 18))

        # First name
        self.first_name = self.create_input(
            card, "First Name"
        )

        # Middle name
        self.middle_name = self.create_input(
            card, "Middle Name (Optional)"
        )

        # Last name
        self.last_name = self.create_input(
            card, "Last Name"
        )

        # Email
        self.email = self.create_input(
            card, "Email Address"
        )

        # Password
        self.password = self.create_input(
            card, "Password", show="*"
        )

        # Confirm password
        self.confirm_password = self.create_input(
            card, "Confirm Password", show="*"
        )

        tk.Button(
            card,
            text="CREATE ACCOUNT",
            font=("Arial", 11, "bold"),
            bg="#176B45",
            fg="white",
            activebackground="#125538",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.signup
        ).pack(fill="x", ipady=8, pady=(12, 8))

        tk.Button(
            card,
            text="Back to Login",
            font=("Arial", 10),
            bg="white",
            fg="#176B45",
            relief="flat",
            cursor="hand2",
            command=self.on_back
        ).pack()

    def create_input(self, parent, label, show=None):

        tk.Label(
            parent,
            text=label,
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#34453A"
        ).pack(anchor="w", pady=(5, 3))

        entry = tk.Entry(
            parent,
            font=("Arial", 11),
            width=35,
            show=show,
            relief="solid",
            bd=1
        )

        entry.pack(ipady=5, pady=(0, 3))

        return entry

    def signup(self):

        first_name = self.first_name.get()
        middle_name = self.middle_name.get()
        last_name = self.last_name.get()
        email = self.email.get()
        password = self.password.get()
        confirm_password = self.confirm_password.get()

        if password != confirm_password:
            messagebox.showerror(
                "Password Error",
                "Passwords do not match."
            )
            return

        try:
            success, message = register_user(
                first_name,
                middle_name,
                last_name,
                email,
                password
            )

            if success:
                messagebox.showinfo(
                    "Registration Successful",
                    message
                )

                self.on_signup_success()

            else:
                messagebox.showerror(
                    "Registration Failed",
                    message
                )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error)
            )
