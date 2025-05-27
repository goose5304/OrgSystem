import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class UpdatePaymentWindow:
    def __init__(self, parent, conn, cursor, refresh_callback=None):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self._init_ui()

    def get_org_options(self):
        try:
            self.cursor.execute("SELECT org_id, name FROM org")
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except Exception:
            return []

    def _init_ui(self):
        self.win.title("Update Payment Record")
        self.win.geometry("500x600")

        # Create frames
        self.search_frame = ttk.LabelFrame(self.win, text="Search Payment", padding="10")
        self.search_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        self.update_frame = ttk.LabelFrame(self.win, text="Payment Details", padding="10")
        self.update_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        self._init_search_section()
        self._init_update_form()

    def _init_search_section(self):
        ttk.Label(self.search_frame, text="Bill Number:").grid(row=0, column=0, padx=5, pady=5)
        self.bill_entry = ttk.Entry(self.search_frame)
        self.bill_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(self.search_frame, text="Load Payment", 
                  command=self._load_payment).grid(row=0, column=2, padx=20, pady=5)

    def _init_update_form(self):
        self.labels = [
            "Student ID", "Organization", "Semester", "Transaction Date",
            "Due Date", "Date of Payment", "Status", "Amount", "Purpose"
        ]
        self.entries = {}

        for i, label in enumerate(self.labels):
            ttk.Label(self.update_frame, text=f"{label}:").grid(row=i, column=0, padx=5, pady=5, sticky="e")
            if label == "Organization":
                entry = ttk.Combobox(self.update_frame, values=self.get_org_options(), state="readonly")
            elif label == "Status":
                entry = ttk.Combobox(self.update_frame, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                entry = ttk.Combobox(self.update_frame, values=["1", "2"], state="readonly")
            else:
                entry = ttk.Entry(self.update_frame)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
            self.entries[label] = entry

        ttk.Button(self.update_frame, text="Save Changes", 
                  command=self._save_changes).grid(row=len(self.labels)+1, column=0, columnspan=2, pady=15)

    def _load_payment(self):
        bill_num = self.bill_entry.get().strip()
        if not bill_num:
            messagebox.showerror("Error", "Please enter a bill number")
            return

        try:
            self.cursor.execute("""
                SELECT f.*, o.name 
                FROM fee f
                JOIN org o ON f.org_id = o.org_id
                WHERE f.bill_num = ?
            """, (bill_num,))
            payment = self.cursor.fetchone()

            if not payment:
                messagebox.showerror("Error", "Payment record not found")
                return

            for entry in self.entries.values():
                entry.config(state="normal")

            self.entries["Student ID"].delete(0, 'end')
            self.entries["Student ID"].insert(0, payment[1])
            self.entries["Organization"].set(f"{payment[2]} - {payment[-1]}")
            self.entries["Semester"].set(str(payment[3]))
            self.entries["Transaction Date"].delete(0, 'end')
            self.entries["Transaction Date"].insert(0, payment[4])
            self.entries["Due Date"].delete(0, 'end')
            self.entries["Due Date"].insert(0, payment[5])
            self.entries["Date of Payment"].delete(0, 'end')
            if payment[6]:
                self.entries["Date of Payment"].insert(0, payment[6])
            self.entries["Status"].set(payment[7])
            self.entries["Amount"].delete(0, 'end')
            self.entries["Amount"].insert(0, payment[8])
            self.entries["Purpose"].delete(0, 'end')
            self.entries["Purpose"].insert(0, payment[9])

        except Exception as e:
            messagebox.showerror("Database Error", f"Error loading payment: {e}")

    def _save_changes(self):
        try:
            bill_num = self.bill_entry.get().strip()
            student_id = self.entries["Student ID"].get().strip()
            org_selection = self.entries["Organization"].get().strip()
            org_id = int(org_selection.split(" - ")[0])
            semester = self.entries["Semester"].get()
            trans_date = self.entries["Transaction Date"].get().strip()
            due_date = self.entries["Due Date"].get().strip()
            payment_date = self.entries["Date of Payment"].get().strip() or None
            status = self.entries["Status"].get()
            amount = self.entries["Amount"].get().strip()
            purpose = self.entries["Purpose"].get().strip()

            if not all([bill_num, student_id, org_selection, semester, trans_date, 
                       due_date, status, amount, purpose]):
                messagebox.showerror("Error", "Please fill all required fields")
                return

            self.cursor.execute("""
                UPDATE fee 
                SET student_id=?, org_id=?, sem=?, transaction_date=?, 
                    due_date=?, date_of_payment=?, status=?, amount=?, purpose=?
                WHERE bill_num=?
            """, (student_id, org_id, semester, trans_date, due_date, 
                  payment_date, status, amount, purpose, bill_num))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Payment record updated successfully")
            self.win.destroy()
            if self.refresh_callback:
                self.refresh_callback()

        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Failed to update payment: {e}")