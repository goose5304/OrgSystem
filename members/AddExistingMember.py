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
        win.geometry("500x750")

        fields = [
            "Student ID", "First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program",
            "Status", "Role", "Committee", "Academic Year", "Semester", "Batch", "Organization"
        ]

        entries = {}
        gender_options = ["F", "M", "NA"]
        status_options = ["active", "inactive", "expelled", "suspended", "alumni"]
        role_options = ["Member", "Executive Committee"]
        committee_options = ["President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]
        semester_options = ["1", "2"]

        role_var = tk.StringVar()
        committee_var = tk.StringVar()
        semester_var = tk.StringVar()
        status_var = tk.StringVar()
        org_var = tk.StringVar()
        grad_date_var = tk.StringVar()

        def get_org_options():
            try:
                self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
                orgs = [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
                return ["Add New Organization"] + orgs
            except Exception:
                return ["Add New Organization"]

        org_options = get_org_options()

        row = 0
        for field in fields:
            ttk.Label(win, text=f"{field}:").grid(row=row, column=0, sticky="w", padx=5, pady=3)
            if field == "Gender":
                entry = ttk.Combobox(win, values=gender_options, state="disabled")
            elif field == "Status":
                entry = ttk.Combobox(win, textvariable=status_var, values=status_options, state="disabled")
            elif field == "Role":
                entry = ttk.Combobox(win, textvariable=role_var, values=role_options, state="disabled")
            elif field == "Committee":
                entry = ttk.Combobox(win, textvariable=committee_var, values=committee_options, state="disabled")
            elif field == "Semester":
                entry = ttk.Combobox(win, textvariable=semester_var, values=semester_options, state="disabled")
            elif field == "Organization":
                entry = ttk.Combobox(win, textvariable=org_var, values=org_options, state="disabled")
            elif field == "Student ID":
                entry = ttk.Entry(win)
                entries[field] = entry
                entry.grid(row=row, column=1, padx=5, sticky="w")
                search_btn = ttk.Button(win, text="Search", command=lambda: search_member())
                search_btn.grid(row=row, column=2, padx=5)
                row += 1
                continue
            else:
                entry = ttk.Entry(win, state="disabled")
            entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
            entries[field] = entry
            row += 1

        # Graduation Date (shown only when status is 'alumni')
        graduation_label = ttk.Label(win, text="Graduation Date (YYYY-MM-DD):")
        graduation_entry = ttk.Entry(win, textvariable=grad_date_var)
        entries["Graduation Date"] = graduation_entry

        # Organization Type and Name (shown only when 'Add New Organization' is selected)
        org_type_label = ttk.Label(win, text="Organization Type:")
        org_type_entry = ttk.Entry(win)
        org_name_label = ttk.Label(win, text="Organization Name:")
        org_name_entry = ttk.Entry(win)

        def on_status_change(*args):
            if status_var.get().lower() == "alumni":
                graduation_label.grid(row=row, column=0, padx=5, pady=5, sticky="w")
                graduation_entry.grid(row=row, column=1, padx=5, pady=5, sticky="w")
            else:
                graduation_label.grid_remove()
                graduation_entry.grid_remove()
                grad_date_var.set("")

        def on_org_change(event):
            selected = org_var.get()
            if selected == "Add New Organization":
                org_type_label.grid(row=row+1, column=0, padx=5, pady=5, sticky="w")
                org_type_entry.grid(row=row+1, column=1, padx=5, pady=5, sticky="w")
                org_name_label.grid(row=row+2, column=0, padx=5, pady=5, sticky="w")
                org_name_entry.grid(row=row+2, column=1, padx=5, pady=5, sticky="w")
            else:
                org_type_label.grid_remove()
                org_type_entry.grid_remove()
                org_name_label.grid_remove()
                org_name_entry.grid_remove()

        status_var.trace_add("write", on_status_change)
        entries["Organization"].bind("<<ComboboxSelected>>", on_org_change)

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

                    for field in ["Status", "Role", "Committee", "Academic Year", "Semester", "Batch", "Organization"]:
                        entries[field].config(state="readonly" if isinstance(entries[field], ttk.Combobox) else "normal")

                    entries["Student ID"].config(state="disabled")
                    save_btn.config(state="normal")
                else:
                    messagebox.showinfo("Not found", f"No member found with Student ID {sid}")
            except Exception as e:
                messagebox.showerror("Database Error", f"An error occurred: {e}")

        def save_member():
            try:
                student_id = entries["Student ID"].get().strip()
                status = status_var.get().strip()
                role = role_var.get().strip()
                committee = committee_var.get().strip()
                semester = semester_var.get().strip()
                ay = entries["Academic Year"].get().strip()
                batch = entries["Batch"].get().strip()
                grad_date = grad_date_var.get().strip()
                org_selection = org_var.get().strip()

                # Check Student ID exists (since this is Add Existing Member)
                self.cursor.execute("SELECT student_id FROM member WHERE student_id = ?", (student_id,))
                if not self.cursor.fetchone():
                    messagebox.showerror("Validation Error", f"Student ID {student_id} does not exist.")
                    return

                # Required fields validation
                if not role:
                    messagebox.showerror("Validation Error", "Role is required.")
                    return

                if not status:
                    messagebox.showerror("Validation Error", "Status is required.")
                    return

                if not ay or not semester or not batch:
                    messagebox.showerror("Validation Error", "Academic Year, Semester, and Batch are required.")
                    return

                if not batch.isdigit() or len(batch) != 4:
                    messagebox.showerror("Validation Error", "Invalid Batch year.")
                    return

                if not org_selection:
                    messagebox.showerror("Validation Error", "Organization is required.")
                    return

                # Graduation date validations if alumni
                if status.lower() == "alumni":
                    if not grad_date:
                        messagebox.showerror("Validation Error", "Graduation date required for alumni status.")
                        return
                    try:
                        grad_dt = datetime.strptime(grad_date, "%Y-%m-%d").date()
                        today = datetime.today().date()
                        if grad_dt > today:
                            messagebox.showerror("Validation Error", "Graduation date cannot be in the future.")
                            return
                    except ValueError:
                        messagebox.showerror("Validation Error", "Graduation date must be in YYYY-MM-DD format.")
                        return

                # Executive Committee validation
                if role == "Executive Committee":
                    if not committee:
                        messagebox.showerror("Validation Error", "Committee position is required for Executive Committee role.")
                        return

                    if org_selection != "Add New Organization":
                        temp_org_id = int(org_selection.split(" - ")[0])
                        self.cursor.execute("""
                            SELECT * FROM serves WHERE org_id = ? AND ay = ? AND semester = ? AND committee = ?
                        """, (temp_org_id, ay, semester, committee))
                        if self.cursor.fetchone():
                            messagebox.showerror("Validation Error", f"{committee} position already assigned for this organization in {ay} semester {semester}.")
                            return
                else:
                    committee = ""  # Clear committee if role is not Executive Committee

                # Handle org insertion if "Add New Organization"
                if org_selection == "Add New Organization":
                    org_type = org_type_entry.get().strip()
                    org_name = org_name_entry.get().strip()
                    if not org_type or not org_name:
                        messagebox.showerror("Validation Error", "Organization Type and Name are required for new organization.")
                        return

                    self.cursor.execute(
                        "INSERT INTO org (type, name, active_members, total_members) VALUES (?, ?, 0, 0)",
                        (org_type, org_name)
                    )
                    self.conn.commit()
                    org_id = self.cursor.lastrowid
                else:
                    org_id = int(org_selection.split(" - ")[0])

                # Insert into serves table
                self.cursor.execute(
                    "INSERT INTO serves (student_id, org_id, ay, semester, committee, batch, status, role, graduation_date) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (student_id, org_id, ay, semester, committee, batch, status, role, grad_date if status.lower() == "alumni" else None)
                )

                # Update organization member counts
                self.cursor.execute("UPDATE org SET total_members = total_members + 1 WHERE org_id = ?", (org_id,))
                if status.lower() == "active":
                    self.cursor.execute("UPDATE org SET active_members = active_members + 1 WHERE org_id = ?", (org_id,))

                self.conn.commit()
                messagebox.showinfo("Success", "Member successfully added.")
                win.destroy()

            except Exception as e:
                self.conn.rollback()
                messagebox.showerror("Error", f"Failed to save: {e}")


        save_btn = ttk.Button(win, text="Save", command=save_member, state="disabled")
        save_btn.grid(row=row + 3, column=0, columnspan=2, pady=10)
