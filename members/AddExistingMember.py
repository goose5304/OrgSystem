import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime

class AddExistingMember:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.show_add_existing_member()


    def show_add_existing_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Add Existing Member")
        win.geometry("500x800")

        # Helper to fetch organizations
        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
                return ["Add New Organization"] + [f"{oid} - {nm}" for oid, nm in self.cursor.fetchall()]
            except:
                return ["Add New Organization"]

        # Options and StringVars
        gender_opts    = ["F", "M", "NA"]
        status_opts    = ["active", "inactive", "expelled", "suspended", "alumni"]
        role_opts      = ["Member", "Executive Committee"]
        committee_opts = ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]
        sem_opts       = ["1", "2"]
        org_opts       = get_org_options()

        status_var    = tk.StringVar()
        role_var      = tk.StringVar()
        committee_var = tk.StringVar()
        sem_var       = tk.StringVar()
        org_var       = tk.StringVar()
        grad_var      = tk.StringVar()

        entries = {}
        row = 0

        # Form fields
        fields = [
            "Student ID", "First Name", "Middle Initial", "Last Name", "Suffix",
            "Gender", "Degree Program", "Status", "Role", "Committee",
            "Academic Year", "Semester", "Batch", "Organization"
        ]

        for field in fields:
            ttk.Label(win, text=f"{field}:").grid(row=row, column=0, sticky="w", padx=5, pady=3)

            if field == "Student ID":
                ent = ttk.Entry(win)
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Gender":
                ent = ttk.Combobox(win, values=gender_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Degree Program":
                ent = ttk.Entry(win, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Status":
                ent = ttk.Combobox(win, textvariable=status_var, values=status_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent
                status_row = row

            elif field == "Role":
                ent = ttk.Combobox(win, textvariable=role_var, values=role_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Committee":
                ent = ttk.Combobox(win, textvariable=committee_var, values=committee_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Academic Year":
                # Two small entries with a dash
                ay_start = ttk.Entry(win, width=5, state="disabled")
                ay_start.grid(row=row, column=1, padx=(5,0), pady=3, sticky="w")
                ttk.Label(win, text="—").grid(row=row, column=1, padx=(50,0), pady=3, sticky="w")
                ay_end = ttk.Entry(win, width=5, state="disabled")
                ay_end.grid(row=row, column=1, padx=(70,0), pady=3, sticky="w")
                entries["AY Start"] = ay_start
                entries["AY End"]   = ay_end

            elif field == "Semester":
                ent = ttk.Combobox(win, textvariable=sem_var, values=sem_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Batch":
                ent = ttk.Entry(win, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            elif field == "Organization":
                ent = ttk.Combobox(win, textvariable=org_var, values=org_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            else:
                # First, Middle, Last, Suffix
                ent = ttk.Entry(win, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                entries[field] = ent

            row += 1

        # Graduation Date (hidden initially)
        grad_label = ttk.Label(win, text="Graduation Date (YYYY-MM-DD):")
        grad_entry = ttk.Entry(win, textvariable=grad_var, state="disabled")

        def on_status_change(*_):
            if status_var.get() == "alumni":
                grad_label.grid(row=row, column=0, padx=5, pady=3, sticky="w")
                grad_entry.grid(row=row, column=1, padx=5, pady=3, sticky="w")
                grad_entry.config(state="normal")
            else:
                grad_label.grid_remove()
                grad_entry.grid_remove()
                grad_var.set("")

        status_var.trace_add("write", on_status_change)

        # New Organization fields (hidden initially)
        new_type_lbl = ttk.Label(win, text="Organization Type:")
        new_type_ent = ttk.Entry(win)
        new_name_lbl = ttk.Label(win, text="Organization Name:")
        new_name_ent = ttk.Entry(win)

        def on_org_change(event=None):
            if org_var.get() == "Add New Organization":
                new_type_lbl.grid(row=row+1, column=0, padx=5, pady=3, sticky="w")
                new_type_ent.grid(row=row+1, column=1, padx=5, pady=3, sticky="w")
                new_name_lbl.grid(row=row+2, column=0, padx=5, pady=3, sticky="w")
                new_name_ent.grid(row=row+2, column=1, padx=5, pady=3, sticky="w")
            else:
                for w in (new_type_lbl, new_type_ent, new_name_lbl, new_name_ent):
                    w.grid_remove()
                new_type_ent.delete(0, tk.END)
                new_name_ent.delete(0, tk.END)

        entries["Organization"].bind("<<ComboboxSelected>>", on_org_change)

        # Role → Committee enable/disable
        def on_role_change(*_):
            if role_var.get() == "Executive Committee":
                entries["Committee"].config(state="readonly")
            else:
                entries["Committee"].set("")
                entries["Committee"].config(state="disabled")

        role_var.trace_add("write", on_role_change)

        # Search button (to unlock form)
        def search_member():
            sid = entries["Student ID"].get().strip()
            if not sid:
                return messagebox.showerror("Error", "Please enter a Student ID before searching.")
            self.cursor.execute("SELECT fname, minit, lname, suffix, gender, degprog FROM member WHERE student_id=?", (sid,))
            result = self.cursor.fetchone()
            if not result:
                return messagebox.showinfo("Not found", f"No member with ID {sid}.")

            fname, minit, lname, suffix, gender, degprog = result
            # Populate fields
            for fld, val in [("First Name", fname), ("Middle Initial", minit),
                            ("Last Name", lname), ("Suffix", suffix),
                            ("Gender", gender), ("Degree Program", degprog)]:
                e = entries[fld]
                e.config(state="normal")
                if isinstance(e, ttk.Combobox):
                    e.set(val)
                else:
                    e.delete(0, tk.END)
                    e.insert(0, val)
                e.config(state="disabled")

            # Enable remaining fields
            for fld in ["Status","Role","Committee","AY Start","AY End","Semester","Batch","Organization"]:
                e = entries.get(fld)
                if e:
                    e.config(state="normal")

            entries["Organization"].config(state="readonly")
            entries["Gender"].config(state="disabled")
            search_btn.config(state="disabled")
            save_btn.config(state="normal")

        search_btn = ttk.Button(win, text="Search", command=search_member)
        search_btn.grid(row=0, column=2, padx=5, pady=3)

        # Save logic
        def save_member():
            try:
                sid    = entries["Student ID"].get().strip()
                status = status_var.get().strip()
                role   = role_var.get().strip()
                comm   = committee_var.get().strip()
                ay_s   = entries["AY Start"].get().strip()
                ay_e   = entries["AY End"].get().strip()
                sem    = sem_var.get().strip()
                batch  = entries["Batch"].get().strip()
                org_sel= org_var.get().strip()
                grad   = grad_var.get().strip() if status=="alumni" else None

                # Student exists?
                self.cursor.execute("SELECT 1 FROM member WHERE student_id=?", (sid,))
                if not self.cursor.fetchone():
                    return messagebox.showerror("Validation Error", f"Student ID {sid} does not exist.")

                # Required
                if not (status and role):
                    return messagebox.showerror("Validation Error", "Status and Role are required.")

                # AY validation (two-digit)
                if not (ay_s.isdigit() and ay_e.isdigit() and len(ay_s)==2 and len(ay_e)==2 and int(ay_s)<int(ay_e)):
                    return messagebox.showerror("Validation Error", "AY must be YY — YY, start < end.")

                ay = f"{ay_s}-{ay_e}"

                # Semester & Batch
                if not (sem and batch.isdigit() and len(batch)==4):
                    return messagebox.showerror("Validation Error", "Semester and 4-digit Batch required.")

                # Graduation date if alumni
                if status=="alumni":
                    if not grad:
                        return messagebox.showerror("Validation Error","Graduation date required for alumni.")
                    try:
                        gd = datetime.datetime.strptime(grad,"%Y-%m-%d").date()
                        if gd > datetime.date.today():
                            return messagebox.showerror("Validation Error","Graduation date cannot be in the future.")
                    except ValueError:
                        return messagebox.showerror("Validation Error","Graduation date must be YYYY-MM-DD.")

                # Organization
                if not org_sel:
                    return messagebox.showerror("Validation Error","Organization is required.")

                # Exec checks
                if role=="Executive Committee":
                    if not comm:
                        return messagebox.showerror("Validation Error","Committee role required for exec.")
                    if org_sel!="Add New Organization":
                        oid = int(org_sel.split(" - ")[0])
                        self.cursor.execute(
                            "SELECT 1 FROM serves WHERE org_id=? AND ay=? AND semester=? AND committee=?",
                            (oid, ay, sem, comm)
                        )
                        if self.cursor.fetchone():
                            return messagebox.showerror("Validation Error",f"{comm} already assigned.")
                    self.cursor.execute(
                        "SELECT 1 FROM serves WHERE student_id=? AND ay=? AND semester=? AND role='Executive Committee'",
                        (sid, ay, sem)
                    )
                    if self.cursor.fetchone():
                        return messagebox.showerror("Validation Error","Student already exec elsewhere this term.")
                else:
                    comm = ""

                # Handle new org
                if org_sel=="Add New Organization":
                    typ = new_type_ent.get().strip()
                    nm  = new_name_ent.get().strip()
                    if not (typ and nm):
                        return messagebox.showerror("Validation Error","New org Type & Name required.")
                    self.cursor.execute(
                        "INSERT INTO org(type,name,active_members,total_members) VALUES(?,?,1,1)",
                        (typ, nm)
                    )
                    self.conn.commit()
                    org_id = self.cursor.lastrowid
                else:
                    org_id = int(org_sel.split(" - ")[0])
                    self.cursor.execute("UPDATE org SET total_members=total_members+1 WHERE org_id=?", (org_id,))
                    if status=="active":
                        self.cursor.execute("UPDATE org SET active_members=active_members+1 WHERE org_id=?", (org_id,))
                    self.conn.commit()

                # Insert serves record
                self.cursor.execute(
                    "INSERT INTO serves(student_id,org_id,ay,semester,committee,batch,status,role,graduation_date)"
                    " VALUES(?,?,?,?,?,?,?,?,?)",
                    (sid, org_id, ay, sem, comm, batch, status, role, grad)
                )
                self.conn.commit()

                messagebox.showinfo("Success","Member added successfully!")
                win.destroy()
            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error",f"Failed to save: {e}")

        save_btn = ttk.Button(win, text="Save", command=save_member, state="disabled")
        save_btn.grid(row=row+1, column=0, columnspan=2, pady=10)
