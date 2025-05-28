import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class UpdatePaymentWindow:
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

    # Get list of organizations for dropdown
    def get_org_options(self):
        try:
            self.cursor.execute("SELECT org_id, name FROM org")
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except Exception:
            return []

    # Create main window layout
    def _init_ui(self):
        self.win.title("Update Payment Record")
        self.win.geometry("380x500")

        if not self.has_records:
            ttk.Label(self.win, text="No payment records available to update", 
                     foreground="red").grid(row=0, column=0, padx=10, pady=10)
            return

        # Create frames
        self.search_frame = ttk.LabelFrame(self.win, text="Search Payment", padding="10")
        self.search_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

        self.update_frame = ttk.LabelFrame(self.win, text="Payment Details", padding="10")
        self.update_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")

        self._init_search_section()
        self._init_update_form()

    # Create search section UI
    def _init_search_section(self):
        ttk.Label(self.search_frame, text="Bill Number:").grid(row=0, column=0, padx=5, pady=5)
        self.bill_entry = ttk.Entry(self.search_frame)
        self.bill_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Button(self.search_frame, text="Load Payment", 
                  command=self._load_payment).grid(row=0, column=2, padx=20, pady=5)

    # Create update form UI
    def _init_update_form(self):
        self.labels = [
            "Student ID", "Organization", "Academic Year", "Semester", "Transaction Date",
            "Due Date", "Date of Payment", "Status", "Amount", "Purpose"
        ]
        self.entries = {}

        for i, label in enumerate(self.labels):
            ttk.Label(self.update_frame, text=f"{label}:").grid(row=i, column=0, padx=5, pady=5, sticky="e")
            
            if label == "Academic Year":
                # Create frame for academic year entries
                ay_frame = ttk.Frame(self.update_frame)
                ay_frame.grid(row=i, column=1, padx=5, pady=5, sticky="w")
                
                # First year entry
                year1 = ttk.Entry(ay_frame, width=4)
                year1.grid(row=0, column=0)
                
                # Dash label
                ttk.Label(ay_frame, text="-").grid(row=0, column=1, padx=5)
                
                # Second year entry
                year2 = ttk.Entry(ay_frame, width=4)
                year2.grid(row=0, column=2)
                
                # Store both entries in a tuple
                self.entries[label] = (year1, year2)
                continue
            
            # Dropdown input for registered organizations, status, and semester
            if label == "Organization":
                entry = ttk.Combobox(self.update_frame, values=self.get_org_options(), state="readonly")
            elif label == "Status":
                entry = ttk.Combobox(self.update_frame, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                entry = ttk.Combobox(self.update_frame, values=["1", "2"], state="readonly")
            else:
                entry = ttk.Entry(self.update_frame)
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="w")
            self.entries[label] = entry #append entry to dictionary

        ttk.Button(self.update_frame, text="Save Changes", 
                  command=self._save_changes).grid(row=len(self.labels)+1, column=0, columnspan=2, pady=15)

    # Load payment details into form
    def _load_payment(self):
        bill_num = self.bill_entry.get().strip()
        if not bill_num:
            messagebox.showerror("Error", "Please enter a bill number")
            return

        try:
            self.cursor.execute("""
                SELECT f.bill_num, f.student_id, f.org_id, f.sem, f.transaction_date,
                       f.due_date, f.date_of_payment, f.status, f.amount, f.purpose,
                       f.ay, o.name 
                FROM fee f
                JOIN org o ON f.org_id = o.org_id
                WHERE f.bill_num = ?
            """, (bill_num,))
            payment = self.cursor.fetchone()

            if not payment:
                messagebox.showerror("Error", "Payment record not found")
                return

            for entry in self.entries.values():
                if isinstance(entry, tuple):  # for Academic Year 
                    entry[0].config(state="normal")
                    entry[1].config(state="normal")
                else:
                    entry.config(state="normal")

            # Handle Academic Year
            if payment[10]:  
                year1, year2 = payment[10].split('-')
                self.entries["Academic Year"][0].delete(0, 'end')
                self.entries["Academic Year"][0].insert(0, year1)
                self.entries["Academic Year"][1].delete(0, 'end')
                self.entries["Academic Year"][1].insert(0, year2)

            self.entries["Student ID"].delete(0, 'end')
            self.entries["Student ID"].insert(0, payment[1])
            self.entries["Organization"].set(f"{payment[2]} - {payment[-1]}")
            self.entries["Semester"].set(str(payment[3]))
            self.entries["Transaction Date"].delete(0, 'end')
            self.entries["Transaction Date"].insert(0, payment[4])
            self.entries["Due Date"].delete(0, 'end')
            self.entries["Due Date"].insert(0, payment[5])
            self.entries["Date of Payment"].delete(0, 'end')
            if payment[6]:
                self.entries["Date of Payment"].insert(0, payment[6])
            self.entries["Status"].set(payment[7])
            self.entries["Amount"].delete(0, 'end')
            self.entries["Amount"].insert(0, payment[8])
            self.entries["Purpose"].delete(0, 'end')
            self.entries["Purpose"].insert(0, payment[9])

        except Exception as e:
            messagebox.showerror("Database Error", f"Error loading payment: {e}")

    # Save updated payment details
    def _save_changes(self):
        try:
            bill_num = self.bill_entry.get().strip()
            
            # Get academic year values
            year1, year2 = self.entries["Academic Year"]
            year1_val = year1.get().strip()
            year2_val = year2.get().strip()
            
            # Validate academic year
            if not year1_val or not year2_val:
                messagebox.showerror("Error", "Please fill in both academic years")
                return
            try:
                if not (year1_val.isdigit() and year2_val.isdigit()):
                    raise ValueError("Years must be numbers")
                if int(year2_val) != int(year1_val) + 1:
                    raise ValueError("Second year must be one year after first year")
            except ValueError as e:
                messagebox.showerror("Error", str(e))
                return

            academic_year = f"{year1_val}-{year2_val}"
            
            # Get other fields
            student_id = self.entries["Student ID"].get().strip()
            org_selection = self.entries["Organization"].get().strip()
            org_id = int(org_selection.split(" - ")[0])
            semester = self.entries["Semester"].get()
            trans_date = self.entries["Transaction Date"].get().strip()
            due_date = self.entries["Due Date"].get().strip()
            payment_date = self.entries["Date of Payment"].get().strip() or None
            status = self.entries["Status"].get()
            amount = self.entries["Amount"].get().strip()
            purpose = self.entries["Purpose"].get().strip()

            if not all([bill_num, student_id, org_selection, semester, trans_date, 
                       due_date, status, amount, purpose]):
                messagebox.showerror("Error", "Please fill all required fields")
                return
            # Update the database with updated details
            self.cursor.execute("""
                UPDATE fee 
                SET student_id=?, org_id=?, ay=?, sem=?, transaction_date=?, 
                    due_date=?, date_of_payment=?, status=?, amount=?, purpose=?
                WHERE bill_num=?
            """, (student_id, org_id, academic_year, semester, trans_date, due_date, 
                  payment_date, status, amount, purpose, bill_num))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Payment record updated successfully")
            self.win.destroy()
            if self.refresh_callback:
                self.refresh_callback()

        # Error handling
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Failed to update payment: {e}")