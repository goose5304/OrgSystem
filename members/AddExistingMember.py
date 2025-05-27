import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

class AddExistingMember:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.show_add_existing_member()

    def show_add_existing_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Add Existing Member")
        win.geometry("500x700")

        fields = ["Student ID", "First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program",
                "Status", "Role", "Committee", "Academic Year", "Semester", "Batch", "Organization"]

        entries = {}
        gender_options = ["F", "M", "NA"]
        status_options = ["active", "inactive", "expelled", "suspended", "alumni"]
        role_options = ["Member", "Executive Committee"]
        committee_options = ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]
        semester_options = ["1", "2"]

        # Vars
        role_var = tk.StringVar()
        committee_var = tk.StringVar()
        semester_var = tk.StringVar()
        status_var = tk.StringVar()
        grad_date_var = tk.StringVar()

        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
                orgs = [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
                return ["Add New Organization"] + orgs
            except Exception:
                return ["Add New Organization"]

        org_options = get_org_options()

        # Graduation Date UI (initially hidden)
        grad_date_label = ttk.Label(win, text="Graduation Date (YYYY-MM-DD):")
        grad_date_entry = ttk.Entry(win, textvariable=grad_date_var, state="disabled")
        entries["Graduation Date"] = grad_date_entry

        def on_status_change(*args):
            status = status_var.get()
            if status == "alumni":
                grad_date_label.grid(row=status_row + 1, column=0, sticky="w", padx=5, pady=3)
                entries["Graduation Date"].grid(row=status_row + 1, column=1, padx=5, sticky="w")
                entries["Graduation Date"].config(state="normal")
            else:
                grad_date_label.grid_remove()
                entries["Graduation Date"].grid_remove()
                entries["Graduation Date"].config(state="disabled")
                grad_date_var.set("")

        status_var.trace_add("write", on_status_change)

        def on_role_change(*args):
            role = role_var.get()
            if role == "Executive Committee":
                entries["Committee"].config(state="readonly")
            else:
                entries["Committee"].set("")
                entries["Committee"].config(state="disabled")

        role_var.trace_add("write", on_role_change)

        def clear_all_fields():
            for field, entry in entries.items():
                if field == "Student ID":
                    continue
                entry.config(state="normal")
                if isinstance(entry, ttk.Combobox):
                    entry.set("")
                else:
                    entry.delete(0, tk.END)
                entry.config(state="disabled")
            grad_date_label.grid_remove()
            entries["Graduation Date"].grid_remove()
            grad_date_var.set("")

        def search_member():
            sid = entries["Student ID"].get().strip()

            if not sid:
                messagebox.showerror("Error", "Please enter a Student ID before searching.")
                return

            try:
                query = "SELECT fname, minit, lname, suffix, gender, degprog FROM member WHERE student_id = %s"
                self.cursor.execute(query, (sid,))
                result = self.cursor.fetchone()

                if result:
                    fname, minit, lname, suffix, gender, degprog = result

                    entries["First Name"].config(state="normal")
                    entries["First Name"].delete(0, tk.END)
                    entries["First Name"].insert(0, fname)
                    entries["First Name"].config(state="disabled")

                    entries["Middle Initial"].config(state="normal")
                    entries["Middle Initial"].delete(0, tk.END)
                    entries["Middle Initial"].insert(0, minit)
                    entries["Middle Initial"].config(state="disabled")

                    entries["Last Name"].config(state="normal")
                    entries["Last Name"].delete(0, tk.END)
                    entries["Last Name"].insert(0, lname)
                    entries["Last Name"].config(state="disabled")

                    entries["Suffix"].config(state="normal")
                    entries["Suffix"].delete(0, tk.END)
                    entries["Suffix"].insert(0, suffix)
                    entries["Suffix"].config(state="disabled")

                    entries["Gender"].config(state="readonly")
                    entries["Gender"].set(gender)
                    entries["Gender"].config(state="disabled")

                    entries["Degree Program"].config(state="normal")
                    entries["Degree Program"].delete(0, tk.END)
                    entries["Degree Program"].insert(0, degprog)
                    entries["Degree Program"].config(state="disabled")

                    entries["Status"].config(state="readonly")
                    status_var.set("")
                    grad_date_label.grid_remove()
                    entries["Graduation Date"].grid_remove()
                    entries["Graduation Date"].config(state="disabled")
                    grad_date_var.set("")

                    entries["Role"].config(state="readonly")
                    entries["Committee"].config(state="readonly")
                    entries["Academic Year"].config(state="normal")
                    entries["Semester"].config(state="readonly")
                    entries["Batch"].config(state="normal")
                    entries["Organization"].config(state="readonly")

                    entries["Student ID"].config(state="disabled")
                    save_btn.config(state="normal")

                else:
                    messagebox.showinfo("Not found", f"No member found with Student ID {sid}")
                    clear_all_fields()

            except Exception as e:
                messagebox.showerror("Database Error", f"An error occurred: {e}")
                clear_all_fields()

        def save_member():
            try:
                student_id = entries["Student ID"].get().strip()
                org_entry = entries["Organization"].get().strip()
                status = status_var.get().strip()
                role = role_var.get().strip()
                committee = committee_var.get().strip()
                semester = semester_var.get().strip()
                ay = entries["Academic Year"].get().strip()
                batch = entries["Batch"].get().strip()
                grad_date = grad_date_var.get().strip()

                # Basic validations
                if not student_id:
                    messagebox.showerror("Input Error", "Student ID is required.")
                    return
                
                if not org_entry:
                    messagebox.showerror("Input Error", "Please select or enter an organization.")
                    return
                
                if not all([status, role, ay, semester, batch]):
                    messagebox.showerror("Input Error", "Please fill out all required fields.")
                    return
                
                if status == "alumni" and not grad_date:
                    messagebox.showerror("Input Error", "Please provide graduation date for alumni.")
                    return

                # Handle organization: either select existing or create new
                if org_entry == "Add New Organization":
                    new_org_name = simpledialog.askstring("New Organization", "Enter new organization name:")
                    if not new_org_name:
                        messagebox.showerror("Input Error", "Organization name cannot be empty.")
                        return
                    
                    # Insert new org, default active_members=0, total_members=0
                    self.cursor.execute(
                        "INSERT INTO org (type, name, active_members, total_members) VALUES (%s, %s, %s, %s)",
                        ("", new_org_name, 0, 0)
                    )
                    self.conn.commit()
                    org_id = self.cursor.lastrowid
                else:
                    # Extract org_id from selected option "id - name"
                    org_id = org_entry.split(" - ")[0]

                # Check duplicate membership in serves for this student/org/ay/semester
                self.cursor.execute(
                    "SELECT * FROM serves WHERE student_id = %s AND org_id = %s AND ay = %s AND semester = %s",
                    (student_id, org_id, ay, semester)
                )
                if self.cursor.fetchone():
                    messagebox.showerror(
                        "Duplicate Entry",
                        "Member already serves in this organization for the specified academic year and semester."
                    )
                    return

                # Check fee duplication (if you want, optional)
                self.cursor.execute(
                    "SELECT * FROM fee WHERE student_id = %s AND org_id = %s AND sem = %s",
                    (student_id, org_id, semester)
                )
                if self.cursor.fetchone():
                    # Just a warning? You can skip this check if fee is handled elsewhere
                    pass

                # If Executive Committee, validate committee and uniqueness constraints
                if role == "Executive Committee":
                    if not committee:
                        messagebox.showerror("Input Error", "Please select a committee role for Executive Committee member.")
                        return
                    
                    # Check if student is already an exec in any org in the same ay/semester
                    self.cursor.execute(
                        "SELECT * FROM serves WHERE student_id = %s AND ay = %s AND semester = %s AND role = 'Executive Committee'",
                        (student_id, ay, semester)
                    )
                    if self.cursor.fetchone():
                        messagebox.showerror(
                            "Role Conflict",
                            "This student is already an executive member in another organization for the same academic year and semester."
                        )
                        return
                    
                    # Check if committee role is already taken in this org/ay/semester
                    self.cursor.execute(
                        "SELECT * FROM serves WHERE org_id = %s AND ay = %s AND semester = %s AND committee = %s",
                        (org_id, ay, semester, committee)
                    )
                    if self.cursor.fetchone():
                        messagebox.showerror(
                            "Duplicate Role",
                            f"The {committee} role is already assigned in this organization for the specified term."
                        )
                        return
                else:
                    # For non-executive roles, committee should be empty string (not NULL)
                    committee = "NULL"

                # Insert into serves table
                self.cursor.execute(
                    """
                    INSERT INTO serves 
                    (student_id, org_id, ay, semester, committee, batch, status, role, graduation_date) 
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (student_id, org_id, ay, semester, committee,
                    batch, status, role, grad_date if status == "alumni" else None)
                )

                # Optionally update org member counts (increment total_members, active_members if status=="active")
                self.cursor.execute(
                    "UPDATE org SET total_members = total_members + 1 WHERE org_id = %s",
                    (org_id,)
                )
                if status == "active":
                    self.cursor.execute(
                        "UPDATE org SET active_members = active_members + 1 WHERE org_id = %s",
                        (org_id,)
                    )

                self.conn.commit()
                messagebox.showinfo("Success", "Existing member successfully added to the organization.")
                win.destroy()

            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Database Error", f"An error occurred while saving: {e}")


        row = 0
        for field in fields:
            ttk.Label(win, text=f"{field}:").grid(row=row, column=0, sticky="w", padx=5, pady=3)
            if field == "Gender":
                entry = ttk.Combobox(win, values=gender_options, state="disabled")
            elif field == "Status":
                entry = ttk.Combobox(win, textvariable=status_var, values=status_options, state="disabled")
                status_row = row
            elif field == "Role":
                entry = ttk.Combobox(win, textvariable=role_var, values=role_options, state="disabled")
            elif field == "Committee":
                entry = ttk.Combobox(win, textvariable=committee_var, values=committee_options, state="disabled")
            elif field == "Semester":
                entry = ttk.Combobox(win, textvariable=semester_var, values=semester_options, state="disabled")
            elif field == "Organization":
                entry = ttk.Combobox(win, values=org_options, state="disabled")
            elif field == "Student ID":
                entry = ttk.Entry(win)
                entries[field] = entry
                entry.grid(row=row, column=1, padx=5, sticky="w")
                search_btn = ttk.Button(win, text="Search", command=search_member)
                search_btn.grid(row=row, column=2, padx=5)
                row += 1
                continue
            else:
                entry = ttk.Entry(win, state="disabled")
            entry.grid(row=row, column=1, padx=5, sticky="w")
            entries[field] = entry
            row += 1

        save_btn = ttk.Button(win, text="Save", command=save_member, state="disabled")
        save_btn.grid(row=row + 1, column=0, columnspan=2, pady=10) 