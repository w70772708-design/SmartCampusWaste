
import tkinter as tk
from tkinter import messagebox

from auth import authenticate_user


class LoginFrame(tk.Frame):

    def __init__(self, parent, on_login_success, on_signup):
        super().__init__(parent, bg="#F3F7F4")

        self.on_login_success = on_login_success
        self.on_signup = on_signup

        self.create_widgets()

    def create_widgets(self):

        card = tk.Frame(
            self,
            bg="white",
            padx=45,
            pady=35,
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
            text="Smart Campus",
            font=("Arial", 25, "bold"),
            fg="#176B45",
            bg="white"
        ).pack(pady=(0, 5))

        tk.Label(
            card,
            text="Waste & Recycling Management System",
            font=("Arial", 10),
            fg="#68756D",
            bg="white"
        ).pack(pady=(0, 25))

        tk.Label(
            card,
            text="Email Address",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#34453A"
        ).pack(anchor="w")

        self.email_entry = tk.Entry(
            card,
            font=("Arial", 12),
            width=34,
            relief="solid",
            bd=1
        )
        self.email_entry.pack(pady=(7, 18), ipady=8)

        tk.Label(
            card,
            text="Password",
            font=("Arial", 11, "bold"),
            bg="white",
            fg="#34453A"
        ).pack(anchor="w")

        self.password_entry = tk.Entry(
            card,
            font=("Arial", 12),
            width=34,
            show="*",
            relief="solid",
            bd=1
        )
        self.password_entry.pack(pady=(7, 22), ipady=8)

        tk.Button(
            card,
            text="LOGIN",
            font=("Arial", 12, "bold"),
            bg="#176B45",
            fg="white",
            activebackground="#125538",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            command=self.login
        ).pack(fill="x", ipady=9)

        tk.Label(
            card,
            text="Don't have an account?",
            font=("Arial", 10),
            bg="white",
            fg="#68756D"
        ).pack(pady=(18, 3))

        tk.Button(
            card,
            text="CREATE ACCOUNT",
            font=("Arial", 10, "bold"),
            bg="white",
            fg="#176B45",
            activebackground="#E4EFE8",
            relief="flat",
            cursor="hand2",
            command=self.on_signup
        ).pack()

        self.email_entry.bind(
            "<Return>", lambda event: self.login()
        )

        self.password_entry.bind(
            "<Return>", lambda event: self.login()
        )

        self.email_entry.focus_set()

    def login(self):

        email = self.email_entry.get().strip()
        password = self.password_entry.get()

        if not email or not password:
            messagebox.showwarning(
                "Missing Information",
                "Please enter your email and password."
            )
            return

        try:
            user = authenticate_user(email, password)

            if user is None:
                messagebox.showerror(
                    "Login Failed",
                    "Invalid email or password."
                )

                self.password_entry.delete(0, tk.END)
                self.password_entry.focus_set()
                return

            self.on_login_success(user)

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                f"Could not complete login:\n{error}"
            )
