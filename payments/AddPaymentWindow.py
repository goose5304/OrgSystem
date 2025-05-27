from tkinter import ttk, messagebox
import datetime
from ..base_payment_window import BasePaymentWindow

class AddPaymentWindow(BasePaymentWindow):
    def _init_ui(self):
        self.win.title("Add Payment")
        self.win.geometry("400x500")

        self.labels = [
            "Student ID", "Organization", "Semester", "Transaction Date (YYYY-MM-DD)",
            "Due Date (YYYY-MM-DD)", "Date of Payment (optional)",
            "Status", "Amount", "Purpose"
        ]
        self.entries = {}

        for i, label in enumerate(self.labels):
            ttk.Label(self.win, text=label).grid(row=i, column=0, padx=5, pady=5, sticky="e")
            if label == "Organization":
                entry = ttk.Combobox(self.win, values=self.get_org_options(), state="readonly")
            elif label == "Status":
                entry = ttk.Combobox(self.win, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                entry = ttk.Combobox(self.win, values=["1", "2"], state="readonly")
            else:
                entry = ttk.Entry(self.win)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
            self.entries[label] = entry

        ttk.Button(self.win, text="Save", 
                  command=self._save).grid(row=len(self.labels), column=0, columnspan=2, pady=15)

    def _validate_student(self):
        try:
            student_id = self.entries["Student ID"].get().strip()
            if not student_id:
                messagebox.showerror("Error", "Student ID is required")
                return False
            
            self.cursor.execute("SELECT student_id FROM member WHERE student_id = ?", (student_id,))
            if not self.cursor.fetchone():
                messagebox.showerror("Error", "Student ID does not exist")
                return False
            return True
        except ValueError:
            messagebox.showerror("Error", "Invalid Student ID format")
            return False

    def _save(self):
        if not self._validate_student():
            return

        try:
            student_id = self.entries["Student ID"].get().strip()
            org_selection = self.entries["Organization"].get().strip()
            semester = self.entries["Semester"].get()
            trans_date = self.entries["Transaction Date (YYYY-MM-DD)"].get().strip()
            due_date = self.entries["Due Date (YYYY-MM-DD)"].get().strip()
            payment_date = self.entries["Date of Payment (optional)"].get().strip()
            status = self.entries["Status"].get()
            amount = self.entries["Amount"].get().strip()
            purpose = self.entries["Purpose"].get().strip()

            if not org_selection or not all([semester, trans_date, due_date, status, amount, purpose]):
                messagebox.showerror("Error", "Please fill all required fields")
                return

            org_id = int(org_selection.split(" - ")[0])

            try:
                amount = float(amount)
            except ValueError:
                messagebox.showerror("Error", "Amount must be a number")
                return

            for date_str in [trans_date, due_date]:
                try:
                    datetime.datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
                    return

            if payment_date:
                try:
                    datetime.datetime.strptime(payment_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid payment date format. Use YYYY-MM-DD")
                    return

            self.cursor.execute("""
                INSERT INTO fee (student_id, org_id, sem, transaction_date, due_date,
                               date_of_payment, status, amount, purpose)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (student_id, org_id, semester, trans_date, due_date,
                 payment_date if payment_date else None, status, amount, purpose))
        
            self.conn.commit()
            messagebox.showinfo("Success", "Payment added successfully")
            self.win.destroy()
            if self.refresh_callback:
                self.refresh_callback()
            
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Failed to add payment: {e}")