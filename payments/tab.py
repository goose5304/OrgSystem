import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class PaymentsTab:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self._init_ui()

    def _init_ui(self):
        frame = ttk.Frame(self.parent, padding="10")
        frame.grid(row=0, column=0, sticky="nsew")
        self.parent.rowconfigure(0, weight=1)
        self.parent.columnconfigure(0, weight=1)

        ttk.Button(frame, text="Add Payment", command=self.show_add_fee).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Update Payment", command=self.show_update_payment).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Delete Payment", command=self.show_delete_payment).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="View Unpaid Fees", command=self.show_unpaid_fees).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="View Late Payments", command=self.show_late_payments).grid(row=0, column=4, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Payment Summary", command=self.show_payment_summary).grid(row=0, column=5, padx=5, pady=5, sticky="w")

        cols = ("Bill No", "Student ID", "Org Name", "Semester", "Transaction Date", "Due Date", "Payment Date", "Status", "Amount", "Purpose")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, columnspan=6, sticky="nsew", pady=10)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=6, sticky="ns")

        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        self.refresh_fee_data()

    def refresh_fee_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            self.cursor.execute("""
                SELECT f.bill_num, f.student_id, o.name, f.sem, f.transaction_date, 
                       f.due_date, f.date_of_payment, f.status, f.amount, f.purpose
                FROM fee f
                JOIN org o ON f.org_id = o.org_id
            """)
            for row in self.cursor:
                self.tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Error fetching data: {e}")


    def show_add_fee(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Add Payment")
        win.geometry("400x500")

        # Get org options
        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org")
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except mariadb.Error:
                return []

        labels = [
            "Student ID", "Organization", "Semester", "Transaction Date (YYYY-MM-DD)",
            "Due Date (YYYY-MM-DD)", "Date of Payment (optional)",
            "Status", "Amount", "Purpose"
        ]
        entries = {}

        # Create form fields
        for i, label in enumerate(labels):
            ttk.Label(win, text=label).grid(row=i, column=0, padx=5, pady=5, sticky=tk.E)
            if label == "Organization":
                ent = ttk.Combobox(win, values=get_org_options(), state="readonly")
            elif label == "Status":
                ent = ttk.Combobox(win, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                ent = ttk.Combobox(win, values=["1", "2"], state="readonly") 
            else:
                ent = ttk.Entry(win)
            ent.grid(row=i, column=1, padx=5, pady=5, sticky=tk.W)
            entries[label] = ent

        def validate_student():
            try:
                student_id = entries["Student ID"].get().strip()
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

        def save():
            if not validate_student():
                return

            try:
                # Get and validate all fields
                student_id = entries["Student ID"].get().strip()
                org_selection = entries["Organization"].get().strip()
                semester = entries["Semester"].get()
                trans_date = entries["Transaction Date (YYYY-MM-DD)"].get().strip()
                due_date = entries["Due Date (YYYY-MM-DD)"].get().strip()
                payment_date = entries["Date of Payment (optional)"].get().strip()
                status = entries["Status"].get()
                amount = entries["Amount"].get().strip()
                purpose = entries["Purpose"].get().strip()

                # Basic validation
                if not org_selection:
                    messagebox.showerror("Error", "Please select an organization")
                    return
                
                if not all([semester, trans_date, due_date, status, amount, purpose]):
                    messagebox.showerror("Error", "Please fill all required fields")
                    return

                # Extract org_id from the selection
                org_id = int(org_selection.split(" - ")[0])

                # Convert amount to float
                try:
                    amount = float(amount)
                except ValueError:
                    messagebox.showerror("Error", "Amount must be a number")
                    return

                # Validate dates
                try:
                    datetime.datetime.strptime(trans_date, "%Y-%m-%d")
                    datetime.datetime.strptime(due_date, "%Y-%m-%d")
                    if payment_date:
                        datetime.datetime.strptime(payment_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
                    return

                # Insert into database
                self.cursor.execute("""
                    INSERT INTO fee (student_id, org_id, sem, transaction_date, due_date,
                                   date_of_payment, status, amount, purpose)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (student_id, org_id, semester, trans_date, due_date,
                     payment_date if payment_date else None, status, amount, purpose))
            
                self.conn.commit()
                messagebox.showinfo("Success", "Payment added successfully")
                win.destroy()
                self.refresh_fee_data()
                
            except mariadb.Error as e:
                self.conn.rollback()
                messagebox.showerror("Database Error", f"Error adding payment: {e}")
            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {e}")

        ttk.Button(win, text="Save", command=save).grid(row=len(labels), column=0, columnspan=2, pady=15)

    def show_update_payment(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Update Payment Record")
        win.geometry("500x600")

        # Search frame
        search_frame = ttk.LabelFrame(win, text="Search Payment", padding="10")
        search_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        ttk.Label(search_frame, text="Bill Number:").grid(row=0, column=0, padx=5, pady=5)
        bill_entry = ttk.Entry(search_frame)
        bill_entry.grid(row=0, column=1, padx=5, pady=5)

        # Update form frame
        update_frame = ttk.LabelFrame(win, text="Payment Details", padding="10")
        update_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        labels = [
            "Student ID", "Organization", "Semester", "Transaction Date",
            "Due Date", "Date of Payment", "Status", "Amount", "Purpose"
        ]
        entries = {}

        def save_changes():
            try:
                bill_num = bill_entry.get().strip()
                student_id = entries["Student ID"].get().strip()
                org_selection = entries["Organization"].get().strip()
                org_id = int(org_selection.split(" - ")[0])
                semester = entries["Semester"].get()
                trans_date = entries["Transaction Date"].get().strip()
                due_date = entries["Due Date"].get().strip()
                payment_date = entries["Date of Payment"].get().strip() or None
                status = entries["Status"].get()
                amount = entries["Amount"].get().strip()
                purpose = entries["Purpose"].get().strip()

                # Validate inputs
                if not all([bill_num, student_id, org_selection, semester, trans_date, 
                       due_date, status, amount, purpose]):
                    messagebox.showerror("Error", "Please fill all required fields")
                    return

                self.cursor.execute("""
                    UPDATE fee 
                    SET student_id=?, org_id=?, sem=?, transaction_date=?, 
                        due_date=?, date_of_payment=?, status=?, amount=?, purpose=?
                    WHERE bill_num=?
                """, (student_id, org_id, semester, trans_date, due_date, 
                      payment_date, status, amount, purpose, bill_num))
                
                self.conn.commit()
                messagebox.showinfo("Success", "Payment record updated successfully")
                win.destroy()
                self.refresh_fee_data()

            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", f"Failed to update payment: {e}")

        def load_payment():
            bill_num = bill_entry.get().strip()
            if not bill_num:
                messagebox.showerror("Error", "Please enter a bill number")
                return

            try:
                self.cursor.execute("""
                    SELECT f.*, o.name 
                    FROM fee f
                    JOIN org o ON f.org_id = o.org_id
                    WHERE f.bill_num = ?
                """, (bill_num,))
                payment = self.cursor.fetchone()

                if not payment:
                    messagebox.showerror("Error", "Payment record not found")
                    return

                # Enable all entries and populate data
                for entry in entries.values():
                    entry.config(state="normal")

                entries["Student ID"].insert(0, payment[1])
                entries["Organization"].set(f"{payment[2]} - {payment[-1]}")  # org_id - org_name
                entries["Semester"].set(str(payment[3]))
                entries["Transaction Date"].insert(0, payment[4])
                entries["Due Date"].insert(0, payment[5])
                entries["Date of Payment"].insert(0, payment[6] if payment[6] else "")
                entries["Status"].set(payment[7])
                entries["Amount"].insert(0, payment[8])
                entries["Purpose"].insert(0, payment[9])

            except mariadb.Error as e:
                messagebox.showerror("Database Error", f"Error loading payment: {e}")

        ttk.Button(search_frame, text="Load Payment", command=load_payment).grid(row=0, column=2, padx=20, pady=5)

        # Create form fields
        row = 0
        for label in labels:
            ttk.Label(update_frame, text=f"{label}:").grid(row=row, column=0, padx=5, pady=5, sticky="e")
            if label == "Organization":
                entry = ttk.Combobox(update_frame, state="readonly")
                self.cursor.execute("SELECT org_id, name FROM org")
                orgs = self.cursor.fetchall()
                entry['values'] = [f"{oid} - {name}" for oid, name in orgs]
            elif label == "Status":
                entry = ttk.Combobox(update_frame, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                entry = ttk.Combobox(update_frame, values=["1", "2"], state="readonly")
            else:
                entry = ttk.Entry(update_frame)
            entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
            entries[label] = entry
            row += 1

        # Add Save Changes button
        ttk.Button(update_frame, text="Save Changes", 
                   command=save_changes).grid(row=row+1, column=0, columnspan=2, pady=15)

    def show_delete_payment(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Delete Payment Record")
        win.geometry("400x200")

        ttk.Label(win, text="Enter Bill Number:").grid(row=0, column=0, padx=10, pady=10)
        bill_entry = ttk.Entry(win)
        bill_entry.grid(row=0, column=1, padx=10, pady=10)

        def delete():
            bill_num = bill_entry.get().strip()
            if not bill_num:
                messagebox.showerror("Error", "Please enter a bill number")
                return

            try:
                # First check if the payment exists
                self.cursor.execute("SELECT bill_num FROM fee WHERE bill_num = ?", (bill_num,))
                if not self.cursor.fetchone():
                    messagebox.showerror("Error", "Payment record not found")
                    return

                # Confirm deletion
                if not messagebox.askyesno("Confirm Delete", 
                    "Are you sure you want to delete this payment record?"):
                    return

                self.cursor.execute("DELETE FROM fee WHERE bill_num = ?", (bill_num,))
                self.conn.commit()
                messagebox.showinfo("Success", "Payment record deleted successfully")
                win.destroy()
                self.refresh_fee_data()

            except mariadb.Error as e:
                self.conn.rollback()
                messagebox.showerror("Database Error", f"Error deleting payment: {e}")

        # Add Delete button
        ttk.Button(win, text="Delete", 
                command=delete).grid(row=1, column=0, columnspan=2, pady=15)
        
    def show_unpaid_fees(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("View Unpaid Fees")
        win.geometry("800x600")

        # Create frame for filters
        filter_frame = ttk.Frame(win, padding="10")
        filter_frame.grid(row=0, column=0, sticky="ew")

        # Get org options
        def get_org_options():
            try:
                self.cursor.execute("""
                    SELECT DISTINCT o.org_id, o.name 
                    FROM org o 
                    ORDER BY o.name
                """)
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except mariadb.Error:
                return []

        # Create filter controls
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        org_combo = ttk.Combobox(filter_frame, values=get_org_options(), state="readonly")
        org_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        ay_entry = ttk.Entry(filter_frame)
        ay_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        sem_combo = ttk.Combobox(filter_frame, values=["1", "2"], state="readonly")
        sem_combo.grid(row=0, column=5, padx=5, pady=5)

        # Create Treeview for results
        cols = ("Student ID", "Name", "Organization", "Due Date", "Amount", "Purpose")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor=tk.CENTER)
        tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        tree.configure(yscrollcommand=scrollbar.set)

        def search():
            # Clear previous results
            for item in tree.get_children():
                tree.delete(item)

            org_selection = org_combo.get()
            ay = ay_entry.get().strip()
            sem = sem_combo.get()

            # Require all fields
            if not org_selection or not ay or not sem:
                messagebox.showerror("Error", "Please fill in all filter criteria (Organization, Academic Year, and Semester)")
                return

            try:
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
                        AND YEAR(f.due_date) = ?
                        AND f.sem = ?
                """
                
                org_id = int(org_selection.split(" - ")[0])
                params = (org_id, ay, sem)

                self.cursor.execute(query, params)
                results = self.cursor.fetchall()

                if not results:
                    messagebox.showinfo("No Results", "No members found with unpaid fees")
                    return

                for row in results:
                    tree.insert("", "end", values=row)

            except mariadb.Error as e:
                messagebox.showerror("Database Error", f"Error fetching data: {e}")
            except ValueError:
                messagebox.showerror("Error", "Invalid input format")

        ttk.Button(filter_frame, text="Search", command=search).grid(row=0, column=6, padx=20, pady=5)

        # Configure grid weights
        win.grid_rowconfigure(1, weight=1)
        win.grid_columnconfigure(0, weight=1)

    def show_late_payments(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("View Late Payments")
        win.geometry("800x600")

        # Create filter frame
        filter_frame = ttk.Frame(win, padding="10")
        filter_frame.grid(row=0, column=0, sticky="ew")

        # Get org options
        def get_org_options():
            try:
                self.cursor.execute("""
                    SELECT DISTINCT o.org_id, o.name 
                    FROM org o 
                    ORDER BY o.name
                """)
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except mariadb.Error:
                return []

        # Create filter controls
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        org_combo = ttk.Combobox(filter_frame, values=get_org_options(), state="readonly")
        org_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Academic Year:").grid(row=0, column=2, padx=5, pady=5)
        ay_entry = ttk.Entry(filter_frame)
        ay_entry.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Semester:").grid(row=0, column=4, padx=5, pady=5)
        sem_combo = ttk.Combobox(filter_frame, values=["1", "2"], state="readonly")
        sem_combo.grid(row=0, column=5, padx=5, pady=5)

        # Create Treeview for results
        cols = ("Student ID", "Name", "Organization", "Due Date", "Payment Date",  "Amount", "Purpose")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER)
        tree.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(win, orient="vertical", command=tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        tree.configure(yscrollcommand=scrollbar.set)

        def search():
            # Clear previous results
            for item in tree.get_children():
                tree.delete(item)

            org_selection = org_combo.get()
            ay = ay_entry.get().strip()
            sem = sem_combo.get()

            # Require all fields
            if not org_selection or not ay or not sem:
                messagebox.showerror("Error", "Please fill in all filter criteria (Organization, Academic Year, and Semester)")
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
                    messagebox.showinfo("No Results", "No late payments found for the specified criteria")
                    return

                for row in results:
                    tree.insert("", "end", values=row)

            except mariadb.Error as e:
                messagebox.showerror("Database Error", f"Error fetching data: {e}")
            except ValueError:
                messagebox.showerror("Error", "Invalid input format")

        ttk.Button(filter_frame, text="Search", command=search).grid(row=0, column=6, padx=20, pady=5)

        # Configure grid weights
        win.grid_rowconfigure(1, weight=1)
        win.grid_columnconfigure(0, weight=1)

    def show_payment_summary(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Payment Summary")
        win.geometry("800x600")

        # Create main filter frame
        filter_frame = ttk.LabelFrame(win, text="Filters", padding="10")
        filter_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        def get_org_options():
            try:
                self.cursor.execute("""
                    SELECT DISTINCT o.org_id, o.name 
                    FROM org o 
                    ORDER BY o.name
                """)
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except mariadb.Error:
                return []

        # Create filter controls
        ttk.Label(filter_frame, text="Organization:").grid(row=0, column=0, padx=5, pady=5)
        org_combo = ttk.Combobox(filter_frame, values=get_org_options(), state="readonly")
        org_combo.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="As of Date:").grid(row=0, column=2, padx=5, pady=5)
        date_entry = ttk.Entry(filter_frame)
        date_entry.grid(row=0, column=3, padx=5, pady=5)
        ttk.Label(filter_frame, text="(YYYY-MM-DD)").grid(row=0, column=4, padx=5, pady=5)

        # Create frames for results
        summary_frame = ttk.LabelFrame(win, text="Payment Summary", padding="10")
        summary_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")

        debt_frame = ttk.LabelFrame(win, text="Highest Debt Members", padding="10")
        debt_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")

        # Summary Labels
        ttk.Label(summary_frame, text="Total Paid:").grid(row=0, column=0, padx=5, pady=5)
        total_paid_label = ttk.Label(summary_frame, text="₱0.00")
        total_paid_label.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(summary_frame, text="Total Unpaid:").grid(row=0, column=2, padx=5, pady=5)
        total_unpaid_label = ttk.Label(summary_frame, text="₱0.00")
        total_unpaid_label.grid(row=0, column=3, padx=5, pady=5)

        # Create Treeview for highest debt
        cols = ("Student ID", "Name", "Total Debt", "Number of Unpaid Fees")
        tree = ttk.Treeview(debt_frame, columns=cols, show="headings")
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=150, anchor=tk.CENTER)
        tree.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        # Add scrollbar
        scrollbar = ttk.Scrollbar(debt_frame, orient="vertical", command=tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        tree.configure(yscrollcommand=scrollbar.set)

        def search():
            org_selection = org_combo.get()
            as_of_date = date_entry.get().strip()

            if not org_selection or not as_of_date:
                messagebox.showerror("Error", "Please fill in all filter criteria")
                return

            try:
                # Validate date format
                datetime.datetime.strptime(as_of_date, "%Y-%m-%d")
                org_id = int(org_selection.split(" - ")[0])

                # Get total paid and unpaid amounts
                self.cursor.execute("""
                    SELECT 
                        SUM(CASE WHEN status = 'paid' THEN amount ELSE 0 END) as total_paid,
                        SUM(CASE WHEN status = 'unpaid' THEN amount ELSE 0 END) as total_unpaid
                    FROM fee
                    WHERE org_id = ? AND transaction_date <= ?
                """, (org_id, as_of_date))
                
                paid, unpaid = self.cursor.fetchone()
                total_paid_label.config(text=f"₱{paid or 0:,.2f}")
                total_unpaid_label.config(text=f"₱{unpaid or 0:,.2f}")

                # Clear previous results
                for item in tree.get_children():
                    tree.delete(item)

                # Get members with highest debt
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
                    tree.insert("", "end", values=(
                        student_id, 
                        name, 
                        f"₱{total_debt:,.2f}", 
                        unpaid_count
                    ))

            except ValueError:
                messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
            except mariadb.Error as e:
                messagebox.showerror("Database Error", f"Error fetching data: {e}")

        ttk.Button(filter_frame, text="Generate Summary", 
                   command=search).grid(row=0, column=5, padx=20, pady=5)

        # Configure grid weights
        win.grid_rowconfigure(2, weight=1)
        win.grid_columnconfigure(0, weight=1)