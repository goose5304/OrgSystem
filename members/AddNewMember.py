import tkinter as tk
from tkinter import ttk, messagebox
import datetime

class AddNewMember:
    def __init__(self, parent, conn, cursor, refresh_callback):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self.show_add_member()

    def show_add_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Add New Member")
        win.geometry("500x850")

        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
                orgs = [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
                return ["Add New Organization"] + orgs
            except Exception:
                return ["Add New Organization"]

        labels = {
            "Student ID": None,
            "First Name": None,
            "Middle Initial": None,
            "Last Name": None,
            "Suffix": None,
            "Gender": None,
            "Degree Program": None,
            "Status": None,
            "Role": None,
            "Committee": None,
            "Academic Year": None,
            "Semester": None,
            "Batch": None,
            "Organization": None
        }

        entries = {}

        gender_options = ["F", "M", "NA"]
        role_options = ["Member", "Executive Committee"]
        committee_options = ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]
        semester_options = ["1", "2"]
        status_options = ["active", "inactive", "expelled", "suspended", "alumni"]

        org_options = get_org_options()

        row = 0
        role_var = tk.StringVar()
        committee_var = tk.StringVar()
        semester_var = tk.StringVar()
        status_var = tk.StringVar()

        for field in labels:
            ttk.Label(win, text=f"{field}:").grid(row=row, column=0, padx=5, pady=5, sticky=tk.W)
            if field == "Gender":
                entry = ttk.Combobox(win, values=gender_options, state="readonly")
            elif field == "Role":
                entry = ttk.Combobox(win, textvariable=role_var, values=role_options, state="readonly")
            elif field == "Committee":
                entry = ttk.Combobox(win, textvariable=committee_var, values=committee_options, state="disabled")
            elif field == "Semester":
                entry = ttk.Combobox(win, textvariable=semester_var, values=semester_options, state="readonly")
            elif field == "Status":
                entry = ttk.Combobox(win, textvariable=status_var, values=status_options, state="readonly")
            elif field == "Organization":
                entry = ttk.Combobox(win, values=org_options, state="readonly")
            elif field == "Academic Year":
                entry = ttk.Entry(win)
            else:
                entry = ttk.Entry(win)

            entry.grid(row=row, column=1, padx=5, pady=5, sticky=tk.W)
            entries[field] = entry
            row += 1

        graduation_label = ttk.Label(win, text="Graduation Date (YYYY-MM-DD):")
        graduation_entry = ttk.Entry(win)

        def on_status_change(*args):
            if status_var.get().lower() == "alumni":
                graduation_label.grid(row=row, column=0, padx=5, pady=5, sticky=tk.W)
                graduation_entry.grid(row=row, column=1, padx=5, pady=5, sticky=tk.W)
            else:
                graduation_label.grid_remove()
                graduation_entry.grid_remove()

        status_var.trace_add("write", on_status_change)

        new_org_type_label = ttk.Label(win, text="Organization Type:")
        new_org_type_entry = ttk.Entry(win)
        new_org_name_label = ttk.Label(win, text="Organization Name:")
        new_org_name_entry = ttk.Entry(win)

        def on_org_change(event):
            selected = entries["Organization"].get()
            if selected == "Add New Organization":
                new_org_type_label.grid(row=row+1, column=0, padx=5, pady=5, sticky=tk.W)
                new_org_type_entry.grid(row=row+1, column=1, padx=5, pady=5, sticky=tk.W)
                new_org_name_label.grid(row=row+2, column=0, padx=5, pady=5, sticky=tk.W)
                new_org_name_entry.grid(row=row+2, column=1, padx=5, pady=5, sticky=tk.W)
            else:
                new_org_type_label.grid_remove()
                new_org_type_entry.grid_remove()
                new_org_name_label.grid_remove()
                new_org_name_entry.grid_remove()

        entries["Organization"].bind("<<ComboboxSelected>>", on_org_change)

        def on_role_change(*args):
            role = role_var.get()
            is_exec = role == "Executive Committee"
            entries["Committee"].config(state="readonly" if is_exec else "disabled")
            if not is_exec:
                entries["Committee"].set("")

        role_var.trace_add("write", on_role_change)

        def save():
            try:
                sid = entries["Student ID"].get().strip()
                fname = entries["First Name"].get().strip()
                minit = entries["Middle Initial"].get().strip()
                lname = entries["Last Name"].get().strip()
                suffix = entries["Suffix"].get().strip()
                gender = entries["Gender"].get().strip()
                degprog = entries["Degree Program"].get().strip()
                status = status_var.get().strip()
                grad_date = graduation_entry.get().strip() if status == "alumni" else None
                role = entries["Role"].get().strip()
                committee = entries["Committee"].get().strip()
                ay = entries["Academic Year"].get().strip()
                semester = entries["Semester"].get().strip()
                batch = entries["Batch"].get().strip()
                org_selection = entries["Organization"].get().strip()

                # Validation
                if not sid.isdigit() or len(sid) != 9:
                    messagebox.showerror("Validation Error", "Invalid Student ID.")
                    return

                self.cursor.execute("SELECT student_id FROM member WHERE student_id = ?", (int(sid),))
                if self.cursor.fetchone():
                    messagebox.showerror("Validation Error", "Student ID already exists.")
                    return

                if not fname or not lname or not degprog:
                    messagebox.showerror("Validation Error", "First Name, Last Name, and Degree Program are required.")
                    return

                if not role:
                    messagebox.showerror("Validation Error", "Role is required.")
                    return

                if not status:
                    messagebox.showerror("Validation Error", "Status is required.")
                    return

                if not ay or not semester or not batch:
                    messagebox.showerror("Validation Error", "Academic Year, Semester, and Batch are required.")
                    return

                if status == "alumni":
                    if not grad_date:
                        messagebox.showerror("Validation Error", "Graduation date required for alumni status.")
                        return
                    try:
                        grad_dt = datetime.datetime.strptime(grad_date, "%Y-%m-%d").date()
                        today = datetime.date.today()
                        if grad_dt > today:
                            messagebox.showerror("Validation Error", "Graduation date cannot be in the future.")
                            return
                    except ValueError:
                        messagebox.showerror("Validation Error", "Graduation date must be in YYYY-MM-DD format.")
                        return

                if not batch.isdigit() or len(batch) != 4:
                    messagebox.showerror("Validation Error", "Invalid Batch year.")
                    return

                if not org_selection:
                    messagebox.showerror("Validation Error", "Organization is required.")
                    return

                # Additional validation for Executive Committee
                if role == "Executive Committee":
                    if not committee:
                        messagebox.showerror("Validation Error", "Committee position is required for Executive Committee role.")
                        return
                    
                    # Check if committee position already exists for this org/ay/semester
                    if org_selection != "Add New Organization":
                        temp_org_id = int(org_selection.split(" - ")[0])
                        self.cursor.execute("""
                            SELECT * FROM serves WHERE org_id = ? AND ay = ? AND semester = ? AND committee = ?
                        """, (temp_org_id, ay, semester, committee))
                        if self.cursor.fetchone():
                            messagebox.showerror("Validation Error", f"{committee} position already assigned for this organization in {ay} semester {semester}.")
                            return
                    
                    # Check if student is already an exec in another org for same ay/semester
                    self.cursor.execute("""
                        SELECT org_id FROM serves WHERE student_id = ? AND ay = ? AND semester = ? AND role = 'Executive Committee'
                    """, (int(sid), ay, semester))
                    existing_exec = self.cursor.fetchone()
                    if existing_exec:
                        messagebox.showerror("Validation Error", "Student is already an Executive Committee member in another organization for this academic year and semester.")
                        return

                # Handle organization creation or selection
                if org_selection == "Add New Organization":
                    org_type = new_org_type_entry.get().strip()
                    org_name = new_org_name_entry.get().strip()
                    if not org_type or not org_name:
                        messagebox.showerror("Validation Error", "New organization type and name are required.")
                        return
                    self.cursor.execute("INSERT INTO org (type, name, active_members, total_members) VALUES (?, ?, 1, 1)", (org_type, org_name))
                    self.conn.commit()
                    org_id = self.cursor.lastrowid
                else:
                    org_id = int(org_selection.split(" - ")[0])
                    # Update organization member counts
                    self.cursor.execute("UPDATE org SET total_members = total_members + 1 WHERE org_id = ?", (org_id,))
                    if status == "active":
                        self.cursor.execute("UPDATE org SET active_members = active_members + 1 WHERE org_id = ?", (org_id,))
                    self.conn.commit()

                # Insert into member table
                self.cursor.execute("INSERT INTO member VALUES (?, ?, ?, ?, ?, ?, ?)", (
                    int(sid), fname, minit, lname, suffix, gender, degprog
                ))
                self.conn.commit()

                committee_value = committee if role == "Executive Committee" else ""

                self.cursor.execute("""
                    INSERT INTO serves (
                        student_id, org_id, ay, semester, committee,
                        batch, status, role, graduation_date
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    int(sid),
                    org_id,
                    ay,
                    semester,
                    committee_value,
                    int(batch),
                    status,
                    role,
                    grad_date  # can be None or a real date, as before
                ))
                self.conn.commit()

                messagebox.showinfo("Success", "Member added successfully!")
                win.destroy()
                self.refresh_callback()

            except Exception as e:
                messagebox.showerror("Error", f"Database error: {e}")

        ttk.Button(win, text="Save", command=save).grid(row=row+4, column=0, columnspan=2, pady=15)