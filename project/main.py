
import tkinter as tk

from login import LoginFrame
from signup import SignupFrame
from dashboard import DashboardFrame


def main():

    root = tk.Tk()

    root.title("Smart Campus Waste & Recycling Management System")
    root.geometry("1000x650")
    root.minsize(800, 550)
    root.configure(bg="#F3F7F4")

    current_frame = None

    def clear_current_frame():

        nonlocal current_frame

        if current_frame is not None:
            current_frame.destroy()
            current_frame = None

    def show_login():

        nonlocal current_frame

        clear_current_frame()

        root.title("Smart Campus - Login")

        current_frame = LoginFrame(
            root,
            on_login_success=show_dashboard,
            on_signup=show_signup
        )

        current_frame.pack(
            fill="both",
            expand=True
        )

    def show_signup():

        nonlocal current_frame

        clear_current_frame()

        root.title("Smart Campus - Create Account")

        current_frame = SignupFrame(
            root,
            on_signup_success=show_login,
            on_back=show_login
        )

        current_frame.pack(
            fill="both",
            expand=True
        )

    def show_dashboard(user):

        nonlocal current_frame

        clear_current_frame()

        root.title("Smart Campus - Dashboard")

        current_frame = DashboardFrame(
            root,
            user=user,
            on_logout=show_login
        )

        current_frame.pack(
            fill="both",
            expand=True
        )

    # Start application
    show_login()

    root.mainloop()


if __name__ == "__main__":
    main()
