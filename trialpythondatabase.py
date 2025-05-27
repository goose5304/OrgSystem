import sys
import tkinter as tk
from tkinter import ttk, messagebox
import mariadb
import datetime

class StudentOrgApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Organization Management System")
        self.root.geometry("1000x600")

        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=1)

        try:
            self.conn = mariadb.connect(
                user="admin",
                password="admin",
                host="127.0.0.1",
                database="127proj"
            )
            self.cursor = self.conn.cursor()
        except mariadb.Error as e:
            messagebox.showerror("Database Error", f"Error connecting to MariaDB: {e}")
            sys.exit(1)

        self.member_notebook = ttk.Notebook(self.root)
        self.member_notebook.grid(row=0, column=0, sticky="nsew")

        self.members_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.members_tab, text="Members")

        self.payments_tab = ttk.Frame(self.member_notebook)
        self.member_notebook.add(self.payments_tab, text="Fees and Payments")

        # Remove these lines as we're using a single notebook
        # self.payments_notebook = ttk.Notebook(self.root)
        # self.payments_notebook.grid(row=0, column=0, sticky="nsew")
        # self.payments_tab = ttk.Frame(self.payments_notebook)
        # self.payments_notebook.add(self.members_tab, text="Fees and Payments")

        self._init_members_tab()
        self._init_payments_tab()


    def _init_members_tab(self):
        frame = ttk.Frame(self.members_tab, padding="10")
        frame.grid(row=0, column=0, sticky="nsew")
        self.members_tab.rowconfigure(0, weight=1)
        self.members_tab.columnconfigure(0, weight=1)

        ttk.Button(frame, text="Add New Member", command=self.show_add_member).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Add Existing Member", command=self.show_add_existing_member).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Search Member", command=self.show_search_member).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Edit Member", command=self.show_edit_member).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Delete Member", command=self.show_delete_member).grid(row=0, column=4, padx=5, pady=5, sticky="w")

        cols = ("ID", "First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, columnspan=5, sticky="nsew", pady=10)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=5, sticky="ns")

        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        self.refresh_data()

    def refresh_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            self.cursor.execute("SELECT * FROM member")
            for row in self.cursor:
                self.tree.insert("", "end", values=row)
        except mariadb.Error as e:
            messagebox.showerror("Error", f"Error fetching data: {e}")

    def show_add_member(self):
        win = tk.Toplevel(self.root)
        win.title("Add New Member")
        win.geometry("500x850")

        def get_org_options():
            try:
                # Modified query to select distinct organizations
                self.cursor.execute("""
                    SELECT DISTINCT o.org_id, o.name 
                    FROM org o 
                    JOIN serves s ON o.org_id = s.org_id 
                    ORDER BY o.name
                """)
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except mariadb.Error:
                return ["New Organization"]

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
                entry = ttk.Combobox(win, textvariable=semester_var, values=semester_options, state="disabled")
            elif field == "Status":
                entry = ttk.Combobox(win, textvariable=status_var, values=status_options, state="readonly")
            elif field == "Organization":
                entry = ttk.Combobox(win, values=org_options, state="readonly")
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
            if selected == "New Organization":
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
            entries["Academic Year"].config(state="normal" if is_exec else "disabled")
            entries["Semester"].config(state="readonly" if is_exec else "disabled")
            if not is_exec:
                entries["Committee"].set("")
                entries["Academic Year"].delete(0, tk.END)
                entries["Semester"].set("")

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
                grad_date = graduation_entry.get().strip() if status == "alumni" else "NULL"
                role = entries["Role"].get().strip()
                committee = entries["Committee"].get().strip()
                ay = entries["Academic Year"].get().strip()
                semester = entries["Semester"].get().strip()
                batch = entries["Batch"].get().strip()
                org_selection = entries["Organization"].get().strip()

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

                if role == "Executive Committee" and (not committee or not ay or not semester):
                    messagebox.showerror("Validation Error", "Executive Committee must have Committee, Academic Year, and Semester.")
                    return

                if org_selection == "New Organization":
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
                    self.cursor.execute("UPDATE org SET total_members = total_members + 1 WHERE org_id = ?", (org_id,))
                    self.conn.commit()

                self.cursor.execute("INSERT INTO member VALUES (?, ?, ?, ?, ?, ?, ?)", (
                    int(sid), fname, minit, lname, suffix, gender, degprog
                ))
                self.conn.commit()

                if role == "Executive Committee":
                    self.cursor.execute("""
                        SELECT * FROM serves WHERE org_id = ? AND ay = ? AND semester = ? AND committee = ?
                    """, (org_id, ay, semester, committee))
                    if self.cursor.fetchone():
                        messagebox.showerror("Validation Error", f"{committee} already assigned for this org/year/sem.")
                        return

                    self.cursor.execute("""
                        SELECT org_id FROM serves WHERE student_id = ? AND role = 'Executive Committee'
                    """, (int(sid),))
                    rows = self.cursor.fetchall()
                    if rows and all(r[0] != org_id for r in rows):
                        messagebox.showerror("Validation Error", "Student is already an Executive Committee member in another org.")
                        return

                    self.cursor.execute("""
                        INSERT INTO serves (student_id, org_id, ay, semester, committee, batch, status, role, graduation_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (int(sid), org_id, ay, semester, committee, int(batch), status, role, grad_date))
                    self.conn.commit()

                messagebox.showinfo("Success", "Member added successfully!")
                win.destroy()
                self.refresh_data()

            except mariadb.Error as e:
                messagebox.showerror("Error", f"Database error: {e}")

        ttk.Button(win, text="Save", command=save).grid(row=row+4, column=0, columnspan=2, pady=15)

    def show_add_existing_member(self):
        win = tk.Toplevel(self.root)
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
                # Modified query to select distinct organizations
                self.cursor.execute("""
                    SELECT DISTINCT o.org_id, o.name 
                    FROM org o 
                    JOIN serves s ON o.org_id = s.org_id 
                    ORDER BY o.name
                """)
                return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
            except:
                return []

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
                if org_entry.lower().startswith("new org") or org_entry == "":
                    # Ask for new org name input - you may want a popup or additional UI for this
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

    def show_search_member(self):
        win = tk.Toplevel(self.root)
        win.title("Search Student Member")
        win.geometry("600x600")

        ttk.Label(win, text="Enter Student ID:").grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
        sid_entry = ttk.Entry(win)
        sid_entry.grid(row=0, column=1, padx=10, pady=10)

        result_box = tk.Text(win, width=70, height=30)
        result_box.grid(row=2, column=0, columnspan=2, padx=10, pady=10)

        def search():
            result_box.delete("1.0", tk.END)
            sid = sid_entry.get().strip()

            if not sid.isdigit():
                messagebox.showerror("Error", "Please enter a valid numeric Student ID.")
                return

            try:
                self.cursor.execute("SELECT * FROM member WHERE student_id = ?", (int(sid),))
                member = self.cursor.fetchone()

                if not member:
                    result_box.insert(tk.END, f"No student found with ID {sid}\n")
                    return

                student_id, fname, minit, lname, suffix, gender, degprog = member
                result_box.insert(tk.END, f"Student ID: {student_id}\n")
                result_box.insert(tk.END, f"Name: {fname} {minit + '.' if minit else ''} {lname} {suffix if suffix else ''}\n")
                result_box.insert(tk.END, f"Gender: {gender}\n")
                result_box.insert(tk.END, f"Degree Program: {degprog}\n\n")

                self.cursor.execute("""
                    SELECT s.org_id, o.name, o.type, s.role, s.committee, s.ay, s.semester,
                        s.batch, s.status, s.graduation_date
                    FROM serves s
                    JOIN org o ON s.org_id = o.org_id
                    WHERE s.student_id = ?
                """, (int(sid),))

                orgs = self.cursor.fetchall()
                if not orgs:
                    result_box.insert(tk.END, "This student is not a member of any organization.\n")
                else:
                    for i, org in enumerate(orgs, 1):
                        (org_id, org_name, org_type, role, committee, ay, semester, batch,
                        status, grad_date) = org
                        result_box.insert(tk.END, f"--- Organization #{i} ---\n")
                        result_box.insert(tk.END, f"Org ID: {org_id} | Name: {org_name} | Type: {org_type}\n")
                        result_box.insert(tk.END, f"Role: {role}\n")
                        if role == "Executive Committee":
                            result_box.insert(tk.END, f"  Committee: {committee}\n")
                            result_box.insert(tk.END, f"  AY: {ay}, Semester: {semester}\n")
                        result_box.insert(tk.END, f"Batch: {batch}\n")
                        result_box.insert(tk.END, f"Status: {status}\n")
                        if grad_date:
                            result_box.insert(tk.END, f"Graduation Date: {grad_date}\n")
                        result_box.insert(tk.END, "\n")

            except mariadb.Error as e:
                messagebox.showerror("Database Error", f"Error: {e}")

        ttk.Button(win, text="Search", command=search).grid(row=1, column=0, columnspan=2, pady=10)

    def show_edit_member(self):
        win = tk.Toplevel(self.root)
        win.title("Edit Member")
        win.geometry("500x750")

        ttk.Label(win, text="Enter Student ID:").grid(row=0, column=0, padx=5, pady=5)
        sid_entry = ttk.Entry(win)
        sid_entry.grid(row=0, column=1, padx=5, pady=5)

        def load_member():
            sid = sid_entry.get().strip()
            if not sid:
                messagebox.showerror("Error", "Please enter a student ID.")
                return

            try:
                self.cursor.execute("SELECT * FROM member WHERE student_id = ?", (sid,))
                student = self.cursor.fetchone()
                if not student:
                    messagebox.showerror("Error", "Student not found.")
                    return

                # Display personal info
                fields = ["First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program"]
                values = student[1:]
                entries = {}

                for i, (label, value) in enumerate(zip(fields, values), start=1):
                    ttk.Label(win, text=f"{label}:").grid(row=i, column=0, padx=5, pady=5, sticky=tk.W)
                    e = ttk.Entry(win)
                    e.insert(0, value)
                    e.grid(row=i, column=1, padx=5, pady=5)
                    entries[label] = e

                # Fetch orgs joined
                self.cursor.execute("""
                    SELECT s.org_id, o.name FROM serves s
                    JOIN org o ON s.org_id = o.org_id
                    WHERE s.student_id = ?
                """, (sid,))
                orgs = self.cursor.fetchall()
                if not orgs:
                    messagebox.showinfo("Info", "Student has no org memberships.")
                    return

                ttk.Label(win, text="Select Organization:").grid(row=7, column=0, padx=5, pady=5)
                org_var = tk.StringVar()
                org_dropdown = ttk.Combobox(win, textvariable=org_var, values=[f"{org_id} - {name}" for org_id, name in orgs], state="readonly")
                org_dropdown.grid(row=7, column=1, padx=5, pady=5)

                form_fields = {
                    "Status": ["active", "inactive", "expelled", "suspended", "alumni"],
                    "Role": ["Member", "Executive Committee"],
                    "Committee": ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"],
                    "Academic Year": [],
                    "Semester": ["1", "2"],
                    "Batch": [],
                    "Graduation Date": [],
                }

                widgets = {}
                row = 8
                for label, options in form_fields.items():
                    ttk.Label(win, text=f"{label}:").grid(row=row, column=0, padx=5, pady=5)
                    if options:
                        widget = ttk.Combobox(win, values=options, state="readonly")
                    else:
                        widget = ttk.Entry(win)
                    widget.grid(row=row, column=1, padx=5, pady=5)
                    widgets[label] = widget
                    row += 1

                def populate_org_data(event=None):
                    selected = org_var.get()
                    if not selected:
                        return
                    org_id = int(selected.split(" - ")[0])
                    self.cursor.execute("""
                        SELECT status, role, committee, ay, semester, batch, graduation_date
                        FROM serves WHERE student_id = ? AND org_id = ?
                    """, (sid, org_id))
                    record = self.cursor.fetchone()
                    if not record:
                        messagebox.showerror("Error", "No org-specific data found.")
                        return
                    for (key, val) in zip(widgets.keys(), record):
                        if isinstance(widgets[key], ttk.Combobox):
                            widgets[key].set(val if val is not None else "")
                        else:
                            widgets[key].delete(0, tk.END)
                            if val is not None:
                                widgets[key].insert(0, val)

                org_dropdown.bind("<<ComboboxSelected>>", populate_org_data)

                def save_changes():
                    org_id = int(org_var.get().split(" - ")[0])
                    updates = {
                        "first_name": entries["First Name"].get(),
                        "minit": entries["Middle Initial"].get(),
                        "last_name": entries["Last Name"].get(),
                        "suffix": entries["Suffix"].get(),
                        "gender": entries["Gender"].get(),
                        "degprog": entries["Degree Program"].get(),
                    }

                    try:
                        self.cursor.execute("""
                            UPDATE member SET first_name=?, minit=?, last_name=?, suffix=?, gender=?, degprog=?
                            WHERE student_id = ?
                        """, (*updates.values(), sid))

                        self.cursor.execute("""
                            UPDATE serves SET status=?, role=?, committee=?, ay=?, semester=?, batch=?, graduation_date=?
                            WHERE student_id = ? AND org_id = ?
                        """, (
                            widgets["Status"].get(),
                            widgets["Role"].get(),
                            widgets["Committee"].get(),
                            widgets["Academic Year"].get() or None,
                            widgets["Semester"].get() or None,
                            widgets["Batch"].get(),
                            widgets["Graduation Date"].get() or None,
                            sid, org_id
                        ))

                        self.conn.commit()
                        messagebox.showinfo("Success", "Member updated.")
                        win.destroy()
                        self.refresh_data()
                    except mariadb.Error as e:
                        self.conn.rollback()
                        messagebox.showerror("Database Error", str(e))

                ttk.Button(win, text="Save Changes", 
                           command=save_changes).grid(row=row+1, column=0, columnspan=2, pady=15)

            except mariadb.Error as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Load Member", command=load_member).grid(row=1, column=0, columnspan=2, pady=5)

    def show_delete_member(self):
        win = tk.Toplevel(self.root)
        win.title("Delete Member")
        win.geometry("400x300")

        ttk.Label(win, text="Enter Student ID:").grid(row=0, column=0, padx=5, pady=5)
        sid_entry = ttk.Entry(win)
        sid_entry.grid(row=0, column=1, padx=5, pady=5)

        def load_orgs():
            sid = sid_entry.get().strip()
            if not sid:
                messagebox.showerror("Error", "Please enter a student ID.")
                return

            self.cursor.execute("""
                SELECT s.org_id, o.name FROM serves s
                JOIN org o ON s.org_id = o.org_id
                WHERE s.student_id = ?
            """, (sid,))
            orgs = self.cursor.fetchall()
            if not orgs:
                messagebox.showinfo("Info", "No organization memberships found.")
                return

            org_var = tk.StringVar()
            org_dropdown = ttk.Combobox(win, textvariable=org_var, state="readonly")
            org_dropdown['values'] = ["All Organizations"] + [f"{oid} - {name}" for oid, name in orgs]
            org_dropdown.grid(row=2, column=1, padx=5, pady=5)
            ttk.Label(win, text="Select Organization:").grid(row=2, column=0, padx=5, pady=5)

            def delete():
                org_val = org_var.get()
                confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this member's record?")
                if not confirm:
                    return
                try:
                    if org_val == "All Organizations":
                        self.cursor.execute("DELETE FROM serves WHERE student_id = ?", (sid,))
                        self.cursor.execute("DELETE FROM member WHERE student_id = ?", (sid,))
                    else:
                        org_id = int(org_val.split(" - ")[0])
                        self.cursor.execute("DELETE FROM serves WHERE student_id = ? AND org_id = ?", (sid, org_id))
                        self.cursor.execute("SELECT * FROM serves WHERE student_id = ?", (sid,))
                        if not self.cursor.fetchone():
                            self.cursor.execute("DELETE FROM member WHERE student_id = ?", (sid,))
                    self.conn.commit()
                    messagebox.showinfo("Deleted", "Record deleted.")
                    win.destroy()
                    self.refresh_data()
                except mariadb.Error as e:
                    self.conn.rollback()
                    messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Load Member", command=load_orgs).grid(row=1, column=0, columnspan=2, pady=5)


    def _init_payments_tab(self):
        self.payments_tab.rowconfigure(0, weight=1)
        self.payments_tab.columnconfigure(0, weight=1)

        self.fees_frame = ttk.Frame(self.payments_tab, padding="10")
        self.fees_frame.grid(row=0, column=0, sticky="nsew")

        # Create left and right button frames
        left_button_frame = ttk.Frame(self.fees_frame)
        left_button_frame.grid(row=0, column=0, sticky="w")

        right_button_frame = ttk.Frame(self.fees_frame)
        right_button_frame.grid(row=0, column=1, sticky="e")

        # Add buttons to left frame (CRUD operations)
        ttk.Button(left_button_frame, text="Add Payment", 
                   command=self.show_add_fee).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(left_button_frame, text="Update Payment", 
                   command=self.show_update_payment).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(left_button_frame, text="Delete Payment", 
                   command=self.show_delete_payment).grid(row=0, column=2, padx=5, pady=5)

        # Add buttons to right frame (View operations)
        ttk.Button(right_button_frame, text="View Unpaid Fees", 
                   command=self.show_unpaid_fees).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(right_button_frame, text="View Late Payments", 
                   command=self.show_late_payments).grid(row=0, column=1, padx=5, pady=5)
        # Add a new button to right_button_frame
        ttk.Button(right_button_frame, text="Payment Summary", 
                   command=self.show_payment_summary).grid(row=0, column=2, padx=5, pady=5)

        # Treeview for Fees
        cols = ("Bill No", "Student ID", "Org Name", "Semester", "Transaction Date", "Due Date",
                "Payment Date", "Status", "Amount", "Purpose")
        self.fee_tree = ttk.Treeview(self.fees_frame, columns=cols, show="headings")
        for col in cols:
            self.fee_tree.heading(col, text=col)
            self.fee_tree.column(col, width=100, anchor=tk.CENTER)
        self.fee_tree.grid(row=1, column=0, columnspan=2, sticky="nsew", pady=10)

        # Configure layout weights
        self.fees_frame.rowconfigure(1, weight=1)
        self.fees_frame.columnconfigure(1, weight=1)  # This will push the right buttons to the right

        self.refresh_fee_data()

    def refresh_fee_data(self):
        for row in self.fee_tree.get_children():
            self.fee_tree.delete(row)
        try:
            self.cursor.execute("""
                SELECT f.bill_num, f.student_id, o.name, f.sem, f.transaction_date, f.due_date,
                    f.date_of_payment, f.status, f.amount, f.purpose
                FROM fee f
                JOIN org o ON f.org_id = o.org_id
            """)
            for row in self.cursor.fetchall():
                self.fee_tree.insert("", "end", values=row)
        except mariadb.Error as e:
            messagebox.showerror("Database Error", f"Error loading fees: {e}")

    def show_add_fee(self):
        win = tk.Toplevel(self.root)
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
        win = tk.Toplevel(self.root)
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
        win = tk.Toplevel(self.root)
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
        win = tk.Toplevel(self.root)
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
        win = tk.Toplevel(self.root)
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
        win = tk.Toplevel(self.root)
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


def main():
    root = tk.Tk()
    app = StudentOrgApp(root)
    root.mainloop()

main()
