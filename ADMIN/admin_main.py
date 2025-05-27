import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb, subprocess, datetime
from .members.tab import MembersTab
from .payments.tab import PaymentsTab
from reports.tab import ReportsTab

class StudentOrgApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Organization Management System")
        self.root.geometry("1000x600")

        # Configure grid weights
        self.root.rowconfigure(0, weight=1)  # Notebook row
        self.root.rowconfigure(1, weight=0)  # Button row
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

        # Create tabs
        self.members_tab = ttk.Frame(self.member_notebook)
        self.payments_tab = ttk.Frame(self.member_notebook)
        self.reports_tab = ttk.Frame(self.member_notebook)

        # Add tabs to notebook
        self.member_notebook.add(self.members_tab, text="Members")
        self.member_notebook.add(self.payments_tab, text="Fees and Payments")
        self.member_notebook.add(self.reports_tab, text="Reports")

        # Initialize tab logic
        self.members_logic = MembersTab(self.members_tab, self.conn, self.cursor)
        self.payments_logic = PaymentsTab(self.payments_tab, self.conn, self.cursor)
        self.reports_logic = ReportsTab(self.reports_tab, self.conn, self.cursor)
        
        # Log Out Button
        btn_frame = tk.Frame(self.root)
        btn_frame.grid(row=1, column=0, sticky="ew", pady=5, padx=10)
        btn_frame.columnconfigure(0, weight=1)  # Allow button to align right
        
        logout_btn = ttk.Button(btn_frame, text="Log Out", command=self.logout)
        logout_btn.grid(row=0, column=0, sticky="e")

    def logout(self):
        self.root.destroy()
        try:
            # Change to parent directory before running auth.py
            import os
            os.chdir('..')
            subprocess.Popen(["python", "auth.py"])  
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restart login window: {e}")


def main():
    root = tk.Tk()
    app = StudentOrgApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()