import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
import datetime

class memberPOV:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Organization Management System")
        self.root.geometry("1000x600")

        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        try:
            self.conn = mariadb.connect(
                user="admin",
                password="admin",
                host="127.0.0.1",
                database="127proj"
            )
            self.cursor = self.conn.cursor()
        except mariadb.Error as e:
            messagebox.showerror("Database Error", f"Error connecting to MariaDB: {e}")
            sys.exit(1)

        self.member_notebook = ttk.Notebook(self.root)
        self.member_notebook.grid(row=0, column=0, sticky="nsew")
        self.members_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.members_tab, text="My Profile")
        self.payments_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.payments_tab, text="Fees and Payments")
    
def main():
    root = tk.Tk()
    app = StudentOrgApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
