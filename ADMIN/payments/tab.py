import tkinter as tk
from tkinter import ttk, messagebox
from .AddPaymentWindow import AddPaymentWindow
from .UpdatePaymentWindow import UpdatePaymentWindow
from .DeletePaymentWindow import DeletePaymentWindow
from .UnpaidFeesWindow import UnpaidFeesWindow
from .LatePaymentsWindow import LatePaymentsWindow
from .PaymentSummaryWindow import PaymentSummaryWindow

class PaymentsTab:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self._init_ui()
        self.refresh_data()

    # Sets up UI components
    def _init_ui(self):
        self.frame = ttk.Frame(self.parent)
        self.frame.grid(row=0, column=0, sticky="nsew")
        self.parent.rowconfigure(0, weight=1)
        self.parent.columnconfigure(0, weight=1)

        # Configure fees frame
        self.fees_frame = ttk.Frame(self.frame, padding="10")
        self.fees_frame.grid(row=0, column=0, sticky="nsew")
        self.frame.rowconfigure(0, weight=1)
        self.frame.columnconfigure(0, weight=1)

        # Button frames
        left_button_frame = ttk.Frame(self.fees_frame)
        left_button_frame.grid(row=0, column=0, sticky="w")

        right_button_frame = ttk.Frame(self.fees_frame)
        right_button_frame.grid(row=0, column=1, sticky="e")
        
        # Configure fees frame grid weights
        self.fees_frame.columnconfigure(1, weight=1)
        self.fees_frame.rowconfigure(1, weight=1)

        # Add add, update, delete buttons (left side)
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
        # Create frame for treeview and scrollbars
        tree_frame = ttk.Frame(self.fees_frame)
        tree_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)
        
        # Configure scrollbars
        y_scroll = ttk.Scrollbar(tree_frame, orient="vertical")
        x_scroll = ttk.Scrollbar(tree_frame, orient="horizontal")
        
        # Initialize treeview with scrollbars
        cols = ("Bill No", "Student ID", "Org Name", "Academic Year", "Semester", 
                "Transaction Date", "Due Date", "Payment Date", "Status", "Amount", "Purpose")
        self.fee_tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                    yscrollcommand=y_scroll.set,
                                    xscrollcommand=x_scroll.set)
        
        # Configure scrollbars
        y_scroll.config(command=self.fee_tree.yview)
        x_scroll.config(command=self.fee_tree.xview)
        
        # Grid scrollbars
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        
        # Grid treeview
        self.fee_tree.grid(row=0, column=0, sticky="nsew")
        
        # Configure tree frame grid weights
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)
        
        # Configure column headings and widths
        for col in cols:
            self.fee_tree.heading(col, text=col)
            # Set minimum column width
            self.fee_tree.column(col, minwidth=100, width=100, anchor=tk.CENTER)

    def refresh_data(self):
        for row in self.fee_tree.get_children():
            self.fee_tree.delete(row)
        try:
            # Update SQL query to include ay field
            self.cursor.execute("""
                SELECT f.bill_num, f.student_id, o.name, f.ay, f.sem, f.transaction_date, 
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
