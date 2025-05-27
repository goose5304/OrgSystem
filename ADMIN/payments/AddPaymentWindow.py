import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class AddPaymentWindow:
    def __init__(self, parent, conn, cursor, refresh_callback=None):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self._init_ui()

    #Fetches the list of registered organizations from the database
    def get_org_options(self):
        try:
            self.cursor.execute("SELECT org_id, name FROM org")
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except Exception:
            return []

    def _init_ui(self):
        self.win.title("Add Payment")
        self.win.geometry("400x500")  
        
        # Add form fields
        self.labels = [
            "Student ID", "Organization", "Academic Year", "Semester", 
            "Transaction Date (YYYY-MM-DD)", "Due Date (YYYY-MM-DD)", 
            "Date of Payment (optional)", "Status", "Amount", "Purpose"
        ]
        # Initialize entries Dictionary
        self.entries = {}
        
        # Create form fields
        for i, label in enumerate(self.labels):
            ttk.Label(self.win, text=label).grid(row=i, column=0, padx=5, pady=5, sticky=tk.E)
            
            if label == "Academic Year":
                # Create frame for academic year entries
                ay_frame = ttk.Frame(self.win)
                ay_frame.grid(row=i, column=1, padx=5, pady=5, sticky=tk.W)
                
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

            #Drop down input for registered orgs    
            if label == "Organization":
                ent = ttk.Combobox(self.win, values=self.get_org_options(), state="readonly")
            elif label == "Status":
                ent = ttk.Combobox(self.win, values=["paid", "unpaid", "late"], state="readonly")
            elif label == "Semester":
                ent = ttk.Combobox(self.win, values=["1", "2"], state="readonly")
            else:
                ent = ttk.Entry(self.win)
            ent.grid(row=i, column=1, padx=5, pady=5, sticky=tk.W)
            self.entries[label] = ent

        ttk.Button(self.win, text="Save", command=self._save).grid(
            row=len(self.labels), column=0, columnspan=2, pady=15)

    # To validate that student exists 
    def _validate_student(self):
        try:
            student_id = self.entries["Student ID"].get().strip()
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

    #Records and saves the payment record in the database
    def _save(self):
        if not self._validate_student():
            return

        try:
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
            
            # Get attributes
            student_id = self.entries["Student ID"].get().strip()
            org_selection = self.entries["Organization"].get().strip()
            semester = self.entries["Semester"].get()
            trans_date = self.entries["Transaction Date (YYYY-MM-DD)"].get().strip()
            due_date = self.entries["Due Date (YYYY-MM-DD)"].get().strip()
            payment_date = self.entries["Date of Payment (optional)"].get().strip()
            status = self.entries["Status"].get()
            amount = self.entries["Amount"].get().strip()
            purpose = self.entries["Purpose"].get().strip()

            # If there are blanks
            if not org_selection or not all([semester, trans_date, due_date, status, amount, purpose]):
                messagebox.showerror("Error", "Please fill all required fields")
                return

            org_id = int(org_selection.split(" - ")[0])

            # Makes sure amount is a valid input
            try:
                amount = float(amount)
            except ValueError:
                messagebox.showerror("Error", "Amount must be a number")
                return

            # Validate date formats
            for date_str in [trans_date, due_date]:
                try:
                    datetime.datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format. Use YYYY-MM-DD")
                    return

            if payment_date:
                try:
                    datetime.datetime.strptime(payment_date, "%Y-%m-%d")
                except ValueError:
                    messagebox.showerror("Error", "Invalid payment date format. Use YYYY-MM-DD")
                    return

            # Insert payment record into database
            self.cursor.execute("""
                INSERT INTO fee (student_id, org_id, ay, sem, transaction_date, due_date,
                               date_of_payment, status, amount, purpose)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (student_id, org_id, academic_year, semester, trans_date, due_date,
                  payment_date if payment_date else None, status, amount, purpose))
        
            self.conn.commit()
            messagebox.showinfo("Success", "Payment added successfully")
            self.win.destroy() #close the window
            if self.refresh_callback:
                self.refresh_callback()
            
        #Error handling 
        except Exception as e:
            self.conn.rollback()
            messagebox.showerror("Error", f"Failed to add payment: {e}")