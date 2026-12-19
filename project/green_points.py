
import tkinter as tk
from tkinter import ttk, messagebox

from green_points_backend import (
    get_user_points,
    get_all_users,
    add_points,
    redeem_points
)


class GreenPointsFrame(tk.Frame):

    def __init__(self, parent, user):
        super().__init__(parent, bg="#F3F7F4")

        self.user = user
        self.user_map = {}

        self.create_widgets()
        self.refresh_balance()

        role = str(user.get("Role", "")).strip().lower()

        if role in ("admin", "administrator"):
            self.create_admin_section()

    def create_widgets(self):

        tk.Label(
            self,
            text="Green Points Wallet",
            font=("Arial", 23, "bold"),
            fg="#176B45",
            bg="#F3F7F4"
        ).pack(anchor="w", padx=25, pady=(25, 15))

        balance_card = tk.Frame(
            self,
            bg="#176B45",
            padx=25,
            pady=25
        )
        balance_card.pack(fill="x", padx=25, pady=10)

        tk.Label(
            balance_card,
            text="Your Current Balance",
            font=("Arial", 14),
            bg="#176B45",
            fg="white"
        ).pack()

        self.balance_label = tk.Label(
            balance_card,
            text="0 Points",
            font=("Arial", 30, "bold"),
            bg="#176B45",
            fg="white"
        )
        self.balance_label.pack(pady=(8, 0))

        redeem_frame = tk.LabelFrame(
            self,
            text="Redeem Green Points",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#176B45",
            padx=20,
            pady=18
        )
        redeem_frame.pack(fill="x", padx=25, pady=12)

        tk.Label(
            redeem_frame,
            text="Number of points to redeem:",
            bg="white"
        ).pack(anchor="w", pady=5)

        self.redeem_entry = tk.Entry(
            redeem_frame,
            font=("Arial", 12)
        )
        self.redeem_entry.pack(
            fill="x", pady=6, ipady=5
        )

        tk.Button(
            redeem_frame,
            text="Redeem Points",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.redeem
        ).pack(fill="x", pady=8, ipady=6)

        tk.Label(
            self,
            text="Redeemed points are deducted from your current balance.",
            font=("Arial", 10),
            fg="#68756D",
            bg="#F3F7F4"
        ).pack(pady=8)

    def create_admin_section(self):

        admin_frame = tk.LabelFrame(
            self,
            text="Administrator - Award Green Points",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#176B45",
            padx=20,
            pady=15
        )
        admin_frame.pack(fill="x", padx=25, pady=12)

        tk.Label(
            admin_frame,
            text="Select User:",
            bg="white"
        ).pack(anchor="w", pady=4)

        self.user_combo = ttk.Combobox(
            admin_frame,
            state="readonly"
        )
        self.user_combo.pack(fill="x", pady=5)

        tk.Label(
            admin_frame,
            text="Points to award:",
            bg="white"
        ).pack(anchor="w", pady=4)

        self.points_entry = tk.Entry(
            admin_frame,
            font=("Arial", 11)
        )
        self.points_entry.pack(fill="x", pady=5)

        tk.Button(
            admin_frame,
            text="Add Points",
            bg="#176B45",
            fg="white",
            relief="flat",
            cursor="hand2",
            command=self.award_points
        ).pack(fill="x", pady=8, ipady=6)

        self.load_users()

    def load_users(self):

        try:
            users = get_all_users()

            self.user_map = {
                f"{user_id} - {first_name} {last_name} ({email})":
                    user_id
                for (
                    user_id,
                    first_name,
                    last_name,
                    email,
                    points
                ) in users
            }

            self.user_combo["values"] = list(
                self.user_map.keys()
            )

            if users:
                self.user_combo.current(0)

        except Exception as error:
            messagebox.showerror(
                "Loading Error", str(error)
            )

    def refresh_balance(self):

        try:
            points = get_user_points(
                self.user["User_ID"]
            )

            self.balance_label.config(
                text=f"{points:,} Points"
            )

        except Exception as error:
            messagebox.showerror(
                "Wallet Error", str(error)
            )

    def redeem(self):

        points_text = self.redeem_entry.get().strip()

        try:
            if not points_text:
                raise ValueError(
                    "Please enter the number of points."
                )

            points = int(points_text)

            redeem_points(
                self.user["User_ID"],
                points
            )

            self.redeem_entry.delete(0, tk.END)

            self.refresh_balance()

            messagebox.showinfo(
                "Success",
                f"{points} points redeemed successfully."
            )

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Redemption Error", str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )

    def award_points(self):

        user_choice = self.user_combo.get()
        points_text = self.points_entry.get().strip()

        if not user_choice:
            messagebox.showwarning(
                "Missing User",
                "Please select a user."
            )
            return

        try:
            points = int(points_text)

            target_user_id = self.user_map[user_choice]
            admin_user_id = self.user["User_ID"]

            add_points(
                target_user_id,
                points,
                admin_user_id
            )

            self.points_entry.delete(0, tk.END)

            messagebox.showinfo(
                "Success",
                "Green Points added successfully."
            )

            self.refresh_balance()
            self.load_users()

        except (ValueError, TypeError) as error:
            messagebox.showerror(
                "Invalid Information", str(error)
            )

        except Exception as error:
            messagebox.showerror(
                "Database Error", str(error)
            )
