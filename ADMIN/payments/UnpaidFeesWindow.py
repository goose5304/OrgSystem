import tkinter as tk
from tkinter import ttk, messagebox

class UnpaidFeesWindow:
    def __init__(self, parent, conn, cursor):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self._init_ui()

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

    def _init_ui(self):
        self.win.title("View Unpaid Fees")
        self.win.geometry("800x600")

        # Create filter frame
        filter_frame = ttk.Frame(self.win, padding="10")
        filter_frame.grid(row=0, column=0, sticky="ew")

        # Add filter controls
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.org_combo = ttk.Combobox(filter_frame, values=self.get_org_options(), state="readonly")
        self.org_combo.grid(row=0, column=1, padx=5, pady=5)

        # Academic Year frame
        ttk.Label(filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        ay_frame = ttk.Frame(filter_frame)
        ay_frame.grid(row=0, column=3, padx=5, pady=5)
        
        # First year entry
        self.year1 = ttk.Entry(ay_frame, width=4)
        self.year1.grid(row=0, column=0)
        
        # Dash label
        ttk.Label(ay_frame, text="-").grid(row=0, column=1, padx=2)
        
        # Second year entry
        self.year2 = ttk.Entry(ay_frame, width=4)
        self.year2.grid(row=0, column=2)

        ttk.Label(filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        self.sem_combo = ttk.Combobox(filter_frame, values=["1", "2"], state="readonly")
        self.sem_combo.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(filter_frame, text="Search", command=self._search).grid(row=0, column=6, padx=20, pady=5)

        # Create Treeview
        cols = ("Student ID", "Name", "Organization", "Due Date", "Amount", "Purpose")
        self.tree = ttk.Treeview(self.win, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.win, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Configure grid weights
        self.win.grid_rowconfigure(1, weight=1)
        self.win.grid_columnconfigure(0, weight=1)

    def _search(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        org_selection = self.org_combo.get()
        year1_val = self.year1.get().strip()
        year2_val = self.year2.get().strip()
        sem = self.sem_combo.get()

        # Validate inputs
        if not org_selection or not sem:
            messagebox.showerror("Error", "Please fill in all filter criteria")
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
            
            query = """
                SELECT m.student_id, 
                       CONCAT(m.fname, ' ', COALESCE(m.minit, ''), ' ', m.lname) as full_name,
                       o.name as org_name,
                       f.due_date,
                       f.amount,
                       f.purpose
                FROM member m
                JOIN serves s ON m.student_id = s.student_id
                JOIN org o ON s.org_id = o.org_id
                JOIN fee f ON m.student_id = f.student_id 
                    AND o.org_id = f.org_id 
                    AND f.status = 'unpaid'
                WHERE o.org_id = ?
                    AND f.ay = ?
                    AND f.sem = ?
            """
            
            self.cursor.execute(query, (org_id, academic_year, sem))
            results = self.cursor.fetchall()

            if not results:
                messagebox.showinfo("No Results", "No unpaid fees found")
                return

            for row in results:
                self.tree.insert("", "end", values=row)

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch data: {e}")