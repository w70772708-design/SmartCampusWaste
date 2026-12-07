import tkinter as tk
from backend import WasteBackend
from gui import WasteAppGUI

if __name__ == "__main__":
    root = tk.Tk()
    backend = WasteBackend()
    app = WasteAppGUI(root, backend)
    root.mainloop()