import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb

# from profile_tab import create_profile_tab
# from fees_tab import create_fees_tab

class memberPOV:
    def __init__(self, root, username):
        self.root = root
        self.username = username
        self.root.title("Student Organization Management System")
        self.root.geometry("1000x600")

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

        try:
            self.cursor.execute("SELECT full_name, email, contact_number FROM users WHERE username = ?", (self.username,))
            result = self.cursor.fetchone()
            if result:
                self.full_name, self.email, self.contact_number = result
            else:
                messagebox.showerror("Error", "User not found in database.")
                self.full_name = self.email = self.contact_number = "N/A"
        except mariadb.Error as e:
            messagebox.showerror("Query Error", f"Error retrieving user details: {e}")
            self.full_name = self.email = self.contact_number = "N/A"

        self.member_notebook = ttk.Notebook(self.root)
        self.member_notebook.pack(expand=1, fill="both")

        # Tabs
        # create_profile_tab(self.member_notebook, self.full_name, self.email, self.contact_number)
        # create_fees_tab(self.member_notebook)
