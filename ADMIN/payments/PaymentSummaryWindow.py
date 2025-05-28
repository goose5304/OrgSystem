import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class PaymentSummaryWindow:
    # Initialize window with database connection
    def __init__(self, parent, conn, cursor):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self._init_ui()

    # Get organizations for dropdown menu
    def get_org_options(self):
        try:
            self.cursor.execute("""
                SELECT DISTINCT o.org_id, o.name 
                FROM org o 
                ORDER BY o.name
            """)
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except Exception:
            return []

    # Setup main window and notebook tabs
    def _init_ui(self):
        # Window configuration
        self.win.title("Payment Summary")
        self.win.geometry("800x600")

        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.win)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=5)

        # Create frames for each section
        self.total_fees_frame = ttk.Frame(self.notebook)
        self.highest_debt_frame = ttk.Frame(self.notebook)

        # Add tabs to notebook
        self.notebook.add(self.total_fees_frame, text="Total Fees Summary")
        self.notebook.add(self.highest_debt_frame, text="Highest Debt Members")

        # Initialize both tabs
        self._init_total_fees_section()
        self._init_highest_debt_section()

    # Setup total fees tab
    def _init_total_fees_section(self):
        # Filter frame setup
        filter_frame = ttk.LabelFrame(self.total_fees_frame, text="Filters", padding="10")
        filter_frame.pack(fill='x', padx=5, pady=5)

        # Organization dropdown
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.total_org_combo = ttk.Combobox(filter_frame, values=self.get_org_options(), state="readonly")
        self.total_org_combo.grid(row=0, column=1, padx=5, pady=5)

        # Date input
        ttk.Label(filter_frame, text="As of Date (YYYY-MM-DD):").grid(row=0, column=2, padx=5, pady=5)
        self.date_entry = ttk.Entry(filter_frame)
        self.date_entry.grid(row=0, column=3, padx=5, pady=5)

        # View button
        ttk.Button(filter_frame, text="View Summary", 
                  command=self._view_total_summary).grid(row=0, column=4, padx=20, pady=5)

        # Results frame
        self.total_results_frame = ttk.LabelFrame(self.total_fees_frame, text="Summary", padding="10")
        self.total_results_frame.pack(fill='both', expand=True, padx=5, pady=5)

    # Setup highest debt tab
    def _init_highest_debt_section(self):
        # Filter frame setup
        filter_frame = ttk.LabelFrame(self.highest_debt_frame, text="Filters", padding="10")
        filter_frame.pack(fill='x', padx=5, pady=5)

        # Organization dropdown
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.debt_org_combo = ttk.Combobox(filter_frame, values=self.get_org_options(), state="readonly")
        self.debt_org_combo.grid(row=0, column=1, padx=5, pady=5)

        # Academic Year input
        ttk.Label(filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        ay_frame = ttk.Frame(filter_frame)
        ay_frame.grid(row=0, column=3, padx=5, pady=5)
        
        # Year entry boxes
        self.year1 = ttk.Entry(ay_frame, width=4)
        self.year1.grid(row=0, column=0)
        ttk.Label(ay_frame, text="-").grid(row=0, column=1, padx=2)
        self.year2 = ttk.Entry(ay_frame, width=4)
        self.year2.grid(row=0, column=2)

        # Semester dropdown
        ttk.Label(filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        self.sem_combo = ttk.Combobox(filter_frame, values=["1", "2"], state="readonly")
        self.sem_combo.grid(row=0, column=5, padx=5, pady=5)

        # View button
        ttk.Button(filter_frame, text="View Top Debtors", 
                  command=self._view_highest_debt).grid(row=0, column=6, padx=20, pady=5)

        # Results treeview
        self.debt_tree = ttk.Treeview(self.highest_debt_frame, 
            columns=("Student ID", "Name", "Total Debt"), show="headings")
        
        # Configure columns
        for col in self.debt_tree["columns"]:
            self.debt_tree.heading(col, text=col)
            self.debt_tree.column(col, width=100)

        self.debt_tree.pack(fill='both', expand=True, padx=5, pady=5)

    # Handle total fees summary display
    def _view_total_summary(self):
        org_selection = self.total_org_combo.get()
        as_of_date = self.date_entry.get().strip()

        if not org_selection or not as_of_date:
            messagebox.showerror("Error", "Please fill in all fields")
            return

        try:
            datetime.datetime.strptime(as_of_date, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
            return

        try:
            org_id = int(org_selection.split(" - ")[0])
            
            # Clear previous results
            for widget in self.total_results_frame.winfo_children():
                widget.destroy()

            # Get total paid fees
            self.cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM fee
                WHERE org_id = ? 
                AND status = 'paid'
                AND transaction_date <= ?
            """, (org_id, as_of_date))
            total_paid = self.cursor.fetchone()[0]

            # Get total unpaid fees
            self.cursor.execute("""
                SELECT COALESCE(SUM(amount), 0)
                FROM fee
                WHERE org_id = ? 
                AND status = 'unpaid'
                AND transaction_date <= ?
            """, (org_id, as_of_date))
            total_unpaid = self.cursor.fetchone()[0]

            # Display results
            ttk.Label(self.total_results_frame, 
                     text=f"Total Paid Fees: ₱{total_paid:,.2f}").pack(pady=5)
            ttk.Label(self.total_results_frame, 
                     text=f"Total Unpaid Fees: ₱{total_unpaid:,.2f}").pack(pady=5)
            ttk.Label(self.total_results_frame, 
                     text=f"Total Fees: ₱{(total_paid + total_unpaid):,.2f}").pack(pady=5)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch summary: {e}")

    # Handle highest debt display
    def _view_highest_debt(self):
        org_selection = self.debt_org_combo.get()
        year1_val = self.year1.get().strip()
        year2_val = self.year2.get().strip()
        sem = self.sem_combo.get()

        if not org_selection or not sem:
            messagebox.showerror("Error", "Please fill in all fields")
            return

        # Validate academic year
        try:
            if not year1_val or not year2_val:
                raise ValueError("Please fill in both academic years")
            if not (year1_val.isdigit() and year2_val.isdigit()):
                raise ValueError("Years must be numbers")
            if int(year2_val) != int(year1_val) + 1:
                raise ValueError("Second year must be one year after first year")
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        academic_year = f"{year1_val}-{year2_val}"

        try:
            org_id = int(org_selection.split(" - ")[0])

            # Clear previous results
            for item in self.debt_tree.get_children():
                self.debt_tree.delete(item)

            # Get members with highest debt
            self.cursor.execute("""
                SELECT 
                    m.student_id,
                    CONCAT(m.fname, ' ', COALESCE(m.minit, ''), ' ', m.lname) as full_name,
                    SUM(f.amount) as total_debt
                FROM member m
                JOIN fee f ON m.student_id = f.student_id
                WHERE f.org_id = ?
                AND f.ay = ?
                AND f.sem = ?
                AND f.status = 'unpaid'
                GROUP BY m.student_id, full_name
                ORDER BY total_debt DESC
            """, (org_id, academic_year, sem))

            results = self.cursor.fetchall()
            if not results:
                messagebox.showinfo("No Results", "No unpaid fees found")
                return

            for row in results:
                self.debt_tree.insert("", "end", values=(
                    row[0], row[1], f"₱{row[2]:,.2f}"))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch data: {e}")
