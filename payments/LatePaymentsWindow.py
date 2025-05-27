import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
from ..base_payment_window import BasePaymentWindow

class LatePaymentsWindow(BasePaymentWindow):
    def _init_ui(self):
        self.win.title("View Late Payments")
        self.win.geometry("800x600")

        # Create filter frame
        self.filter_frame = ttk.Frame(self.win, padding="10")
        self.filter_frame.grid(row=0, column=0, sticky="ew")

        # Create filter controls
        self._init_filters()
        # Create results treeview
        self._init_treeview()

        # Configure grid weights
        self.win.grid_rowconfigure(1, weight=1)
        self.win.grid_columnconfigure(0, weight=1)

    def _init_filters(self):
        ttk.Label(self.filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        self.org_combo = ttk.Combobox(self.filter_frame, values=self.get_org_options(), state="readonly")
        self.org_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(self.filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        self.ay_entry = ttk.Entry(self.filter_frame)
        self.ay_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(self.filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        self.sem_combo = ttk.Combobox(self.filter_frame, values=["1", "2"], state="readonly")
        self.sem_combo.grid(row=0, column=5, padx=5, pady=5)

        ttk.Button(self.filter_frame, text="Search", 
                  command=self._search).grid(row=0, column=6, padx=20, pady=5)

    def _init_treeview(self):
        cols = ("Student ID", "Name", "Organization", "Due Date", "Payment Date", "Amount", "Purpose")
        self.tree = ttk.Treeview(self.win, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.win, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

    def _search(self):
        # Clear previous results
        for item in self.tree.get_children():
            self.tree.delete(item)

        org_selection = self.org_combo.get()
        ay = self.ay_entry.get().strip()
        sem = self.sem_combo.get()

        if not org_selection or not ay or not sem:
            messagebox.showerror("Error", "Please fill in all filter criteria")
            return

        try:
            query = """
                SELECT 
                    m.student_id,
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
                    AND YEAR(f.due_date) = ?
                    AND f.sem = ?
            """
            
            org_id = int(org_selection.split(" - ")[0])
            params = (org_id, ay, sem)

            self.cursor.execute(query, params)
            results = self.cursor.fetchall()

            if not results:
                messagebox.showinfo("No Results", "No late payments found")
                return

            for row in results:
                self.tree.insert("", "end", values=row)

        except mariadb.Error as e:
            messagebox.showerror("Database Error", f"Error fetching data: {e}")
        except ValueError:
            messagebox.showerror("Error", "Invalid input format")