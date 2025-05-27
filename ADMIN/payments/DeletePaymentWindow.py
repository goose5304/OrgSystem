import tkinter as tk
from tkinter import ttk, messagebox

class DeletePaymentWindow:
    # Initialize window with database connection and refresh callback
    def __init__(self, parent, conn, cursor, refresh_callback=None):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self._check_records()
        self._init_ui()

    # Check if any payment records exist
    def _check_records(self):
        self.cursor.execute("SELECT COUNT(*) FROM fee")
        count = self.cursor.fetchone()[0]
        self.has_records = count > 0

    # Create window layout and input fields
    def _init_ui(self):
        self.win.title("Delete Payment Record")
        self.win.geometry("400x200")

        if not self.has_records:
            ttk.Label(self.win, text="No payment records available to delete", 
                     foreground="red").grid(row=0, column=0, columnspan=2, padx=10, pady=10)
            return

        ttk.Label(self.win, text="Enter Bill Number:").grid(row=0, column=0, padx=10, pady=10)
        self.bill_entry = ttk.Entry(self.win)
        self.bill_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Button(self.win, text="Delete", 
                  command=self._delete).grid(row=1, column=0, columnspan=2, pady=15)

    # Handle deletion process and validation
    def _delete(self):
        bill_num = self.bill_entry.get().strip()
        if not bill_num:
            messagebox.showerror("Error", "Please enter a bill number", icon='error')
            return

        try:
            # Check if bill number exists and get associated information
            self.cursor.execute("""
                SELECT f.bill_num, m.student_id, o.name 
                FROM fee f
                JOIN member m ON f.student_id = m.student_id
                JOIN org o ON f.org_id = o.org_id
                WHERE f.bill_num = ?
            """, (bill_num,))
            
            record = self.cursor.fetchone()
            if not record:
                messagebox.showerror("Error", "Payment record not found", icon='error')
                return

            # Show confirmation with record details
            confirm_message = f"""Are you sure you want to delete this payment record?
            
Bill Number: {record[0]}
Student ID: {record[1]}
Organization: {record[2]}"""

            if not messagebox.askyesno("Confirm Delete", 
                confirm_message, 
                icon='warning'):
                return
            # Remove the payment record from the database
            self.cursor.execute("DELETE FROM fee WHERE bill_num = ?", (bill_num,))
            self.conn.commit()
            messagebox.showinfo("Success", "Payment record deleted successfully", 
                              icon='info')
            self.win.destroy() # Close the window after deletion
            if self.refresh_callback:
                self.refresh_callback()

        #Error Handling
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Database Error", 
                               f"Error deleting payment: {e}", 
                               icon='error')
