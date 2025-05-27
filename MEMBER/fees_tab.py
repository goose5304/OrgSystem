from tkinter import ttk

def create_fees_tab(notebook):
    tab = ttk.Frame(notebook)
    notebook.add(tab, text="My Fees and Payments")

    ttk.Label(tab, text="(This section will display your payment history.)", font=("Arial", 12)).pack(padx=20, pady=20)

    return tab
