from tkinter import ttk
import mariadb
from tkinter import messagebox

def create_fees_tab(notebook, student_id):
    tab = ttk.Frame(notebook)
    notebook.add(tab, text="My Fees and Payments")

    # Table (Treeview) widget
    columns = ("transaction_date", "sem", "status", "due_date", "amount", "purpose")
    tree = ttk.Treeview(tab, columns=columns, show="headings", height=15)

    # Define column headings
    headings = {
        "transaction_date": "Date",
        "sem": "Semester",
        "status": "Status",
        "due_date": "Due Date",
        "amount": "Amount",
        "purpose": "Purpose",
    }

    for col in columns:
        tree.heading(col, text=headings[col])
        tree.column(col, anchor="center", width=100)

    tree.pack(fill="both", expand=True, padx=20, pady=20)

    # Connect to database and fetch records
    try:
        conn = mariadb.connect(
            user="admin",
            password="admin",
            host="127.0.0.1",
            database="127proj"
        )
        cursor = conn.cursor()

        # Fetch fees for this student
        cursor.execute("""
            SELECT DISTINCT transaction_date, sem, status, due_date, amount, purpose
            FROM fee
            WHERE student_id = ? AND status = "unpaid";
        """, (student_id,))

        rows = cursor.fetchall()
        if rows:
            for row in rows:
                tree.insert("", "end", values=row)
        else:
            msg = ttk.Label(tab, text="No pending fees.", foreground="green", font=("Arial", 12, "italic"))
            msg.pack(pady=(10, 0))

        conn.close()
    except mariadb.Error as e:
        messagebox.showerror("Database Error", f"Error fetching fee data: {e}")

    return tab
