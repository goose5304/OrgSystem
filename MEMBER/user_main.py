import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
import subprocess

from MEMBER.profile_tab import create_profile_tab
from MEMBER.fees_tab import create_fees_tab

class memberPOV:
    def __init__(self, root, username):
        self.root = root
        self.username = username
        self.root.title("Student Organization Management System")
        self.root.geometry("800x500")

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
            self.cursor.execute("SELECT student_id, fname, minit, lname, suffix, gender, degprog FROM member WHERE student_id = ?", (self.username,))
            result = self.cursor.fetchone()
            if result:
                self.student_id, self.fname, self.minit, self.lname, self.suffix, self.gender, self.degprog = result
            else:
                messagebox.showerror("Error", "User not found in database.")
                self.student_id = self.fname =  self.minit = self.lname = self.suffix = self.gender = self.degprog = "N/A"
        except mariadb.Error as e:
            messagebox.showerror("Query Error", f"Error retrieving user details: {e}")
            self.student_id = self.fname =  self.minit = self.lname = self.suffix = self.gender = self.degprog = "N/A"

        self.member_notebook = ttk.Notebook(self.root)
        self.member_notebook.pack(expand=1, fill="both")

        # Tabs
        create_profile_tab(self.member_notebook, self.student_id, self.fname, self.minit, self.lname, self.suffix, self.gender, self.degprog)
        create_fees_tab(self.member_notebook, student_id=self.username)
        logout_btn = ttk.Button(self.root, text="Log Out", command=self.logout)
        logout_btn.pack(pady=10, anchor="ne", padx=10)

    def logout(self):
        self.root.destroy()
        try:
            subprocess.Popen(["python", "auth.py"])  # Replace with your login script filename if different
        except Exception as e:
            messagebox.showerror("Error", f"Failed to restart login window: {e}")
