import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import re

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
        win.geometry("500x900")

        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
                return ["Add New Organization"] + [f"{oid} - {nm}" for oid, nm in self.cursor.fetchall()]
            except:
                return ["Add New Organization"]

        gender_opts = ["F", "M", "NA"]
        status_opts = ["Active", "Inactive", "Expelled", "Suspended", "Alumni"]
        role_opts = ["Member", "Executive Committee"]
        committee_opts = ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]
        sem_opts = ["1", "2"]
        org_opts = get_org_options()

        status_var = tk.StringVar()
        role_var = tk.StringVar()
        committee_var = tk.StringVar()
        sem_var = tk.StringVar()
        org_var = tk.StringVar()
        grad_var = tk.StringVar()

        entries = {}
        row = 0

        fields = [
            "Student ID", "First Name", "Middle Initial", "Last Name", "Suffix",
            "Gender", "Degree Program", "Status", "Role", "Committee",
            "Academic Year", "Semester", "Batch", "Organization"
        ]

        for field in fields:
            ttk.Label(win, text=f"{field}:").grid(row=row, column=0, sticky="w", padx=5, pady=5)

            if field == "Student ID":
                ent = ttk.Entry(win)
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Gender":
                ent = ttk.Combobox(win, values=gender_opts, state="readonly")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Degree Program":
                ent = ttk.Entry(win)
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Status":
                ent = ttk.Combobox(win, textvariable=status_var, values=status_opts, state="readonly")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Role":
                ent = ttk.Combobox(win, textvariable=role_var, values=role_opts, state="readonly")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Committee":
                ent = ttk.Combobox(win, textvariable=committee_var, values=committee_opts, state="disabled")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Academic Year":
                ay_start = ttk.Entry(win, width=5)
                ay_start.grid(row=row, column=1, padx=(5, 0), pady=5, sticky="w")
                ttk.Label(win, text="—").grid(row=row, column=1, padx=(50, 0), pady=5, sticky="w")
                ay_end = ttk.Entry(win, width=5)
                ay_end.grid(row=row, column=1, padx=(70, 0), pady=5, sticky="w")
                entries["AY Start"] = ay_start
                entries["AY End"] = ay_end

            elif field == "Semester":
                ent = ttk.Combobox(win, textvariable=sem_var, values=sem_opts, state="readonly")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            elif field == "Batch":
                ent = ttk.Entry(win, validate="key")
                ent['validatecommand'] = (ent.register(lambda x: x.isdigit() and len(x) <= 4), '%P')
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent
                ent.config(validate="key")

            elif field == "Organization":
                ent = ttk.Combobox(win, textvariable=org_var, values=org_opts, state="readonly")
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            else:
                ent = ttk.Entry(win)
                ent.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                entries[field] = ent

            row += 1

        grad_label = ttk.Label(win, text="Graduation Date (YYYY-MM-DD):")
        grad_entry = ttk.Entry(win, textvariable=grad_var, state="disabled")

        def on_status_change(*_):
            if status_var.get() == "alumni":
                grad_label.grid(row=row, column=0, padx=5, pady=5, sticky="w")
                grad_entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
                grad_entry.config(state="normal")
            else:
                grad_label.grid_remove()
                grad_entry.grid_remove()
                grad_var.set("")

        status_var.trace_add("write", on_status_change)

        new_type_lbl = ttk.Label(win, text="Organization Type:")
        new_type_ent = ttk.Entry(win)
        new_name_lbl = ttk.Label(win, text="Organization Name:")
        new_name_ent = ttk.Entry(win)

        def on_org_change(event=None):
            if org_var.get() == "Add New Organization":
                new_type_lbl.grid(row=row + 1, column=0, padx=5, pady=5, sticky="w")
                new_type_ent.grid(row=row + 1, column=1, padx=5, pady=5, sticky="w")
                new_name_lbl.grid(row=row + 2, column=0, padx=5, pady=5, sticky="w")
                new_name_ent.grid(row=row + 2, column=1, padx=5, pady=5, sticky="w")
            else:
                for w in (new_type_lbl, new_type_ent, new_name_lbl, new_name_ent):
                    w.grid_remove()
                new_type_ent.delete(0, tk.END)
                new_name_ent.delete(0, tk.END)

        entries["Organization"].bind("<<ComboboxSelected>>", on_org_change)

        def on_role_change(*_):
            if role_var.get() == "Executive Committee":
                entries["Committee"].config(state="readonly")
            else:
                entries["Committee"].set("")
                entries["Committee"].config(state="disabled")

        role_var.trace_add("write", on_role_change)

        def validate_ay_format(ay):
            return bool(re.match(r'^\d{2}-\d{2}$', ay))

        def save():
            try:
                sid = entries["Student ID"].get().strip()
                fname = entries["First Name"].get().strip()
                minit = entries["Middle Initial"].get().strip()
                lname = entries["Last Name"].get().strip()
                suffix = entries["Suffix"].get().strip()
                gender = entries["Gender"].get().strip()
                prog = entries["Degree Program"].get().strip()
                status = status_var.get().strip()
                role = role_var.get().strip()
                comm = committee_var.get().strip()
                ay_s = entries["AY Start"].get().strip()
                ay_e = entries["AY End"].get().strip()
                sem = sem_var.get().strip()
                batch = entries["Batch"].get().strip()
                org_sel = org_var.get().strip()
                grad = grad_var.get().strip() if status == "alumni" else None

                if not sid.isdigit() or len(sid) != 9:
                    return messagebox.showerror("Validation Error", "Invalid Student ID.")
                self.cursor.execute("SELECT 1 FROM member WHERE student_id=?", (int(sid),))
                if self.cursor.fetchone():
                    return messagebox.showerror("Validation Error", "Student ID already exists.")

                if not (fname and lname and prog):
                    return messagebox.showerror("Validation Error", "First Name, Last Name, and Degree Program are required.")

                if not (role and status):
                    return messagebox.showerror("Validation Error", "Role and Status are required.")

                if not (ay_s.isdigit() and ay_e.isdigit() and len(ay_s) == 2 and len(ay_e) == 2):
                    return messagebox.showerror("Validation Error", "Academic Year must be two-digit numbers.")
                if int(ay_s) >= int(ay_e):
                    return messagebox.showerror("Validation Error", "Academic Year start must be less than end.")
                if int(ay_e) - int(ay_s) != 1:
                    return messagebox.showerror("Validation Error", "Academic Year must be consecutive years (e.g., 22-23).")
                ay = f"{ay_s.zfill(2)}-{ay_e.zfill(2)}"
                if not validate_ay_format(ay):
                    return messagebox.showerror("Validation Error", "Academic Year must follow format 'YY-YY'.")

                if not sem or not batch.isdigit() or len(batch) != 4:
                    return messagebox.showerror("Validation Error", "Semester and 4-digit Batch are required.")
                batch_year = int(batch)
                if batch_year > datetime.date.today().year:
                    return messagebox.showerror("Validation Error", f"Batch year cannot be in the future.")

                if status == "alumni":
                    if not grad:
                        return messagebox.showerror("Validation Error", "Graduation date required for alumni.")
                    try:
                        gd = datetime.datetime.strptime(grad, "%Y-%m-%d").date()
                        if gd > datetime.date.today():
                            return messagebox.showerror("Validation Error", "Graduation date cannot be in the future.")
                    except ValueError:
                        return messagebox.showerror("Validation Error", "Graduation date must be YYYY-MM-DD.")

                if not org_sel:
                    return messagebox.showerror("Validation Error", "Organization is required.")

                if role == "Executive Committee":
                    if not comm:
                        return messagebox.showerror("Validation Error", "Committee required for Executive Committee.")
                    if org_sel != "Add New Organization":
                        oid = int(org_sel.split(" - ")[0])
                        self.cursor.execute(
                            "SELECT 1 FROM serves WHERE org_id=? AND ay=? AND semester=? AND committee=?",
                            (oid, ay, sem, comm)
                        )
                        if self.cursor.fetchone():
                            return messagebox.showerror("Validation Error", f"{comm} already assigned this term.")
                    self.cursor.execute(
                        "SELECT 1 FROM serves WHERE student_id=? AND ay=? AND semester=? AND role='Executive Committee'",
                        (int(sid), ay, sem)
                    )
                    if self.cursor.fetchone():
                        return messagebox.showerror("Validation Error", "Student already exec elsewhere this term.")
                else:
                    comm = ""

                try:
                    self.cursor.execute("""
                        INSERT INTO member (student_id, fname, minit, lname, suffix, gender, degprog)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (int(sid), fname, minit, lname, suffix, gender, prog))

                    if org_sel == "Add New Organization":
                        org_type = new_type_ent.get().strip()
                        org_name = new_name_ent.get().strip()
                        if not (org_type and org_name):
                            raise ValueError("Organization type and name required for new org.")
                        self.cursor.execute("INSERT INTO org (type, name) VALUES (?, ?)", (org_type, org_name))
                        oid = self.cursor.lastrowid
                    else:
                        oid = int(org_sel.split(" - ")[0])

                    self.cursor.execute("""
                        INSERT INTO serves (student_id, org_id, ay, semester, batch, status, role, committee, graduation_date)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (int(sid), oid, ay, sem, int(batch), status, role, comm, grad))

                    self.conn.commit()
                    messagebox.showinfo("Success", "Member added successfully.")
                    win.destroy()
                    self.refresh_callback()

                except Exception as e:
                    self.conn.rollback()
                    messagebox.showerror("Error", f"Failed to add member: {str(e)}")

            except Exception as e:
                messagebox.showerror("Error", f"An error occurred: {str(e)}")

        ttk.Button(win, text="Save", command=save).grid(row=row + 3, column=0, columnspan=2, pady=15)
        win.grab_set()
