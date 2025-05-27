import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
import datetime
from members.tab import MembersTab
from payments.tab import PaymentsTab
from reports.tab import ReportsTab

class StudentOrgApp:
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
        self.member_notebook.add(self.members_tab, text="Members")
        self.payments_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.payments_tab, text="Fees and Payments")
        self.reports_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.reports_tab, text="Reports")
        self.members_logic = MembersTab(self.members_tab, self.conn, self.cursor)
        self.payments_logic = PaymentsTab(self.payments_tab, self.conn, self.cursor)
        self.reports_logic = ReportsTab(self.reports_tab, self.conn, self.cursor)
        

def main():
    root = tk.Tk()
    app = StudentOrgApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
