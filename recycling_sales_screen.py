import customtkinter as ctk
from tkinter import messagebox

DARK_GREEN = "#1B4D2E"
BTN_GREEN = "#2E9E4A"
WHITE = "#FFFFFF"

app = ctk.CTk()
app.title("EcoSort Manager - Recycling Sales")
app.geometry("900x600")
app.configure(fg_color=WHITE)

left = ctk.CTkFrame(app, width=380, height=600, fg_color=DARK_GREEN, corner_radius=0)
left.pack(side="left", fill="y")
left.pack_propagate(False)

logo = ctk.CTkLabel(left, text="EcoSort Manager", font=("Arial", 20, "bold"), text_color="white")
logo.pack(padx=30, pady=(40, 5), anchor="w")

title_left = ctk.CTkLabel(left, text="Sell recycled\nmaterials,\nearn more.", font=("Arial", 28, "bold"), text_color="white", justify="left")
title_left.pack(padx=30, pady=(40, 10), anchor="w")

desc = ctk.CTkLabel(left, text="Record every sale and track\nyour recycling revenue.", font=("Arial", 13), text_color="#E0E0E0", justify="left")
desc.pack(padx=30, anchor="w")

right = ctk.CTkFrame(app, fg_color=WHITE, corner_radius=0)
right.pack(side="right", fill="both", expand=True)

title = ctk.CTkLabel(right, text="Recycling Sales", font=("Arial", 26, "bold"), text_color="black")
title.pack(padx=40, pady=(40, 5), anchor="w")

subtitle = ctk.CTkLabel(right, text="Add a new sale to record your revenue", font=("Arial", 13), text_color="gray")
subtitle.pack(padx=40, anchor="w")

l1 = ctk.CTkLabel(right, text="Material Type", font=("Arial", 13), text_color="black")
l1.pack(padx=40, pady=(25, 5), anchor="w")
material = ctk.CTkEntry(right, width=380, height=40, placeholder_text="Plastic / Paper / Glass", corner_radius=8)
material.pack(padx=40, anchor="w")

l2 = ctk.CTkLabel(right, text="Quantity (Kg)", font=("Arial", 13), text_color="black")
l2.pack(padx=40, pady=(15, 5), anchor="w")
quantity = ctk.CTkEntry(right, width=380, height=40, placeholder_text="e.g. 50", corner_radius=8)
quantity.pack(padx=40, anchor="w")

l3 = ctk.CTkLabel(right, text="Price per Kg", font=("Arial", 13), text_color="black")
l3.pack(padx=40, pady=(15, 5), anchor="w")
price = ctk.CTkEntry(right, width=380, height=40, placeholder_text="e.g. 10", corner_radius=8)
price.pack(padx=40, anchor="w")

total = ctk.CTkLabel(right, text="Total Revenue: 0", font=("Arial", 15, "bold"), text_color=DARK_GREEN)
total.pack(padx=40, pady=(20, 10), anchor="w")

def save_sale():
    try:
        m = material.get()
        q = float(quantity.get())
        p = float(price.get())
        total_price = q * p
        total.configure(text=f"Total Revenue: {total_price} EGP")
        messagebox.showinfo("Success", f"Saved!\n{m} - {q} Kg = {total_price} EGP")
        material.delete(0, "end")
        quantity.delete(0, "end")
        price.delete(0, "end")
    except:
        messagebox.showerror("Error", "Please enter numbers in Quantity and Price")

btn = ctk.CTkButton(right, text="Save Sale  →", width=380, height=45, fg_color=BTN_GREEN, corner_radius=10, font=("Arial", 15, "bold"), command=save_sale)
btn.pack(padx=40, pady=10, anchor="w")

app.mainloop()