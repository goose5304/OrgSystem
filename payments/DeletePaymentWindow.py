import tkinter as tk
from tkinter import ttk, messagebox

class DeletePaymentWindow:
    def __init__(self, parent, conn, cursor, refresh_callback=None):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self._init_ui()

    def _init_ui(self):
        self.win.title("Delete Payment Record")
        self.win.geometry("400x200")

        ttk.Label(self.win, text="Enter Bill Number:").grid(row=0, column=0, padx=10, pady=10)
        self.bill_entry = ttk.Entry(self.win)
        self.bill_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Button(self.win, text="Delete", 
                  command=self._delete).grid(row=1, column=0, columnspan=2, pady=15)

    def _delete(self):
        bill_num = self.bill_entry.get().strip()
        if not bill_num:
            messagebox.showerror("Error", "Please enter a bill number")
            return

        try:
            self.cursor.execute("SELECT bill_num FROM fee WHERE bill_num = %s", (bill_num,))
            if not self.cursor.fetchone():
                messagebox.showerror("Error", "Payment record not found")
                return

            if not messagebox.askyesno("Confirm Delete", 
                "Are you sure you want to delete this payment record?"):
                return

            self.cursor.execute("DELETE FROM fee WHERE bill_num = %s", (bill_num,))
            self.conn.commit()
            messagebox.showinfo("Success", "Payment record deleted successfully")
            self.win.destroy()
            if self.refresh_callback:
                self.refresh_callback()

        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Database Error", f"Error deleting payment: {e}")