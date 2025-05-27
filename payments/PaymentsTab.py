import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
from Window.AddPaymentWindow import AddPaymentWindow
from Window.UpdatePaymentWindow import UpdatePaymentWindow
from Window.DeletePaymentWindow import DeletePaymentWindow
from Window.UnpaidFeesWindow import UnpaidFeesWindow
from Window.LatePaymentsWindow import LatePaymentsWindow
from Window.PaymentSummaryWindow import PaymentSummaryWindow

class PaymentsTab:
    def __init__(self, notebook, conn, cursor):
        self.frame = ttk.Frame(notebook)
        notebook.add(self.frame, text="Fees and Payments")
        
        self.conn = conn
        self.cursor = cursor
        self._init_ui()
        self.refresh_data()

    def _init_ui(self):
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)

        self.fees_frame = ttk.Frame(self.frame, padding="10")
        self.fees_frame.grid(row=0, column=0, sticky="nsew")

        # Create left and right button frames
        left_button_frame = ttk.Frame(self.fees_frame)
        left_button_frame.grid(row=0, column=0, sticky="w")

        right_button_frame = ttk.Frame(self.fees_frame)
        right_button_frame.grid(row=0, column=1, sticky="e")

        # Add CRUD buttons (left side)
        ttk.Button(left_button_frame, text="Add Payment", 
                  command=self.show_add_payment).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(left_button_frame, text="Update Payment", 
                  command=self.show_update_payment).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(left_button_frame, text="Delete Payment", 
                  command=self.show_delete_payment).grid(row=0, column=2, padx=5, pady=5)

        # Add view buttons (right side)
        ttk.Button(right_button_frame, text="View Unpaid Fees", 
                  command=self.show_unpaid_fees).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(right_button_frame, text="View Late Payments", 
                  command=self.show_late_payments).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(right_button_frame, text="Payment Summary", 
                  command=self.show_payment_summary).grid(row=0, column=2, padx=5, pady=5)

        # Initialize Treeview
        self._init_treeview()

    def _init_treeview(self):
        cols = ("Bill No", "Student ID", "Org Name", "Semester", "Transaction Date", 
                "Due Date", "Payment Date", "Status", "Amount", "Purpose")
        self.fee_tree = ttk.Treeview(self.fees_frame, columns=cols, show="headings")
        
        for col in cols:
            self.fee_tree.heading(col, text=col)
            self.fee_tree.column(col, width=100, anchor=tk.CENTER)
        
        self.fee_tree.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)
        self.fees_frame.rowconfigure(1, weight=1)
        self.fees_frame.columnconfigure(1, weight=1)

    def refresh_data(self):
        for row in self.fee_tree.get_children():
            self.fee_tree.delete(row)
        try:
            self.cursor.execute("""
                SELECT f.bill_num, f.student_id, o.name, f.sem, f.transaction_date, 
                       f.due_date, f.date_of_payment, f.status, f.amount, f.purpose
                FROM fee f
                JOIN org o ON f.org_id = o.org_id
                ORDER BY f.bill_num DESC
            """)
            for row in self.cursor.fetchall():
                self.fee_tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Database Error", f"Error loading fees: {e}")

    def show_add_payment(self):
        AddPaymentWindow(self.frame, self.conn, self.cursor, self.refresh_data)

    def show_update_payment(self):
        UpdatePaymentWindow(self.frame, self.conn, self.cursor, self.refresh_data)

    def show_delete_payment(self):
        DeletePaymentWindow(self.frame, self.conn, self.cursor, self.refresh_data)

    def show_unpaid_fees(self):
        UnpaidFeesWindow(self.frame, self.conn, self.cursor)

    def show_late_payments(self):
        LatePaymentsWindow(self.frame, self.conn, self.cursor)

    def show_payment_summary(self):
        PaymentSummaryWindow(self.frame, self.conn, self.cursor)