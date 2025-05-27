import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
import datetime

class PaymentSummaryWindow:
    def __init__(self, parent, conn, cursor):
        self.win = tk.Toplevel(parent)
        self.win.title("Payment Summary")
        self.win.geometry("800x600")
        self.conn = conn
        self.cursor = cursor
        self._init_ui()

    def _init_ui(self):
        # Create frames
        self.filter_frame = ttk.LabelFrame(self.win, text="Filters", padding="10")
        self.filter_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        self.summary_frame = ttk.LabelFrame(self.win, text="Payment Summary", padding="10")
        self.summary_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        self.debt_frame = ttk.LabelFrame(self.win, text="Highest Debt Members", padding="10")
        self.debt_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")

        # Create filter controls
        self._init_filters()
        # Create summary labels
        self._init_summary_labels()
        # Create debt treeview
        self._init_debt_treeview()

        # Configure grid weights
        self.win.grid_rowconfigure(2, weight=1)
        self.win.grid_columnconfigure(0, weight=1)

    def _init_filters(self):
        ttk.Label(self.filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.org_combo = ttk.Combobox(self.filter_frame, values=self._get_org_options(), state="readonly")
        self.org_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.filter_frame, text="As of Date:").grid(row=0, column=2, padx=5, pady=5)
        self.date_entry = ttk.Entry(self.filter_frame)
        self.date_entry.grid(row=0, column=3, padx=5, pady=5)
        ttk.Label(self.filter_frame, text="(YYYY-MM-DD)").grid(row=0, column=4, padx=5, pady=5)

        ttk.Button(self.filter_frame, text="Generate Summary", 
                  command=self._search).grid(row=0, column=5, padx=20, pady=5)

    def _init_summary_labels(self):
        ttk.Label(self.summary_frame, text="Total Paid:").grid(row=0, column=0, padx=5, pady=5)
        self.total_paid_label = ttk.Label(self.summary_frame, text="₱0.00")
        self.total_paid_label.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.summary_frame, text="Total Unpaid:").grid(row=0, column=2, padx=5, pady=5)
        self.total_unpaid_label = ttk.Label(self.summary_frame, text="₱0.00")
        self.total_unpaid_label.grid(row=0, column=3, padx=5, pady=5)

    def _init_debt_treeview(self):
        cols = ("Student ID", "Name", "Total Debt", "Number of Unpaid Fees")
        self.tree = ttk.Treeview(self.debt_frame, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=150, anchor=tk.CENTER)
        self.tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        scrollbar = ttk.Scrollbar(self.debt_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def _get_org_options(self):
        try:
            self.cursor.execute("""
                SELECT DISTINCT o.org_id, o.name 
                FROM org o 
                ORDER BY o.name
            """)
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except mariadb.Error:
            return []

    def _search(self):
        org_selection = self.org_combo.get()
        as_of_date = self.date_entry.get().strip()

        if not org_selection or not as_of_date:
            messagebox.showerror("Error", "Please fill in all filter criteria")
            return

        try:
            datetime.datetime.strptime(as_of_date, "%Y-%m-%d")
            org_id = int(org_selection.split(" - ")[0])

            # Get totals
            self.cursor.execute("""
                SELECT 
                    SUM(CASE WHEN status IN ('paid', 'late') THEN amount ELSE 0 END) as total_paid,
                    SUM(CASE WHEN status = 'unpaid' THEN amount ELSE 0 END) as total_unpaid
                FROM fee
                WHERE org_id = ? AND transaction_date <= ?
            """, (org_id, as_of_date))
            
            paid, unpaid = self.cursor.fetchone()
            self.total_paid_label.config(text=f"₱{paid or 0:,.2f}")
            self.total_unpaid_label.config(text=f"₱{unpaid or 0:,.2f}")

            # Clear and update treeview
            for item in self.tree.get_children():
                self.tree.delete(item)

            self._update_debt_list(org_id, as_of_date)

        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
        except mariadb.Error as e:
            messagebox.showerror("Database Error", f"Error fetching data: {e}")

    def _update_debt_list(self, org_id, as_of_date):
        self.cursor.execute("""
            SELECT 
                m.student_id,
                CONCAT(m.fname, ' ', COALESCE(m.minit, ''), ' ', m.lname) as full_name,
                SUM(f.amount) as total_debt,
                COUNT(*) as unpaid_count
            FROM member m
            JOIN fee f ON m.student_id = f.student_id
            WHERE f.org_id = ?
                AND f.status = 'unpaid'
                AND f.transaction_date <= ?
            GROUP BY m.student_id, full_name
            ORDER BY total_debt DESC
            LIMIT 10
        """, (org_id, as_of_date))

        results = self.cursor.fetchall()
        if not results:
            messagebox.showinfo("No Results", "No unpaid fees found")
            return

        for row in results:
            student_id, name, total_debt, unpaid_count = row
            self.tree.insert("", "end", values=(
                student_id, 
                name, 
                f"₱{total_debt:,.2f}", 
                unpaid_count
            ))