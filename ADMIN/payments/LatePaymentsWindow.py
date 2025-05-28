import tkinter as tk
from tkinter import ttk, messagebox

class LatePaymentsWindow:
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

    # Setup window layout and components
    def _init_ui(self):
        # Window configuration
        self.win.title("View Late Payments")
        self.win.geometry("800x600")

        # Filter frame setup
        filter_frame = ttk.Frame(self.win, padding="10")
        filter_frame.grid(row=0, column=0, sticky="ew")

        # Organization filter setup
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.org_combo = ttk.Combobox(filter_frame, values=self.get_org_options(), state="readonly")
        self.org_combo.grid(row=0, column=1, padx=5, pady=5)

        # Academic Year input setup
        ttk.Label(filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        ay_frame = ttk.Frame(filter_frame)
        ay_frame.grid(row=0, column=3, padx=5, pady=5)
        
        # Year entry boxes
        self.year1 = ttk.Entry(ay_frame, width=4)
        self.year1.grid(row=0, column=0)
        ttk.Label(ay_frame, text="-").grid(row=0, column=1, padx=2)
        self.year2 = ttk.Entry(ay_frame, width=4)
        self.year2.grid(row=0, column=2)

        # Semester dropdown setup
        ttk.Label(filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        self.sem_combo = ttk.Combobox(filter_frame, values=["1", "2"], state="readonly")
        self.sem_combo.grid(row=0, column=5, padx=5, pady=5)

        # Search button
        ttk.Button(filter_frame, text="Search", 
                  command=self._search).grid(row=0, column=6, padx=20, pady=5)

        # Create Treeview
        cols = ("Student ID", "Name", "Organization", "Due Date", "Payment Date", "Amount", "Purpose")
        self.tree = ttk.Treeview(self.win, columns=cols, show="headings")
        
        # Configure treeview columns
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Scrollbar setup
        scrollbar = ttk.Scrollbar(self.win, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Configure window resize behavior
        self.win.grid_rowconfigure(1, weight=1)
        self.win.grid_columnconfigure(0, weight=1)

    # Search and display late payments
    def _search(self):
        # Clear existing results
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Get filter values
        org_selection = self.org_combo.get()
        year1_val = self.year1.get().strip()
        year2_val = self.year2.get().strip()
        sem = self.sem_combo.get()

        # Validate inputs
        if not org_selection or not sem:
            messagebox.showerror("Error", "Please fill in all filter criteria")
            return

        # Validate academic year format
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
            # Get org_id from selection
            org_id = int(org_selection.split(" - ")[0])
            
            # Query late payments
            query = """
                SELECT m.student_id,
                       CONCAT(m.fname, ' ', COALESCE(m.minit, ''), ' ', m.lname) as full_name,
                       o.name as org_name,
                       f.due_date,
                       f.date_of_payment,
                       f.amount,
                       f.purpose
                FROM member m
                JOIN serves s ON m.student_id = s.student_id
                JOIN org o ON s.org_id = o.org_id
                JOIN fee f ON m.student_id = f.student_id 
                    AND o.org_id = f.org_id 
                    AND f.status = 'paid'
                    AND f.date_of_payment > f.due_date
                WHERE o.org_id = ?
                    AND f.ay = ?
                    AND f.sem = ?
            """
            
            # Execute query and get results
            self.cursor.execute(query, (org_id, academic_year, sem))
            results = self.cursor.fetchall()

            # Show message if no results found
            if not results:
                messagebox.showinfo("No Results", "No late payments found")
                return

            # Display results in treeview
            for row in results:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch data: {e}")