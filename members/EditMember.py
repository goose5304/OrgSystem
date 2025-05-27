import tkinter as tk
from tkinter import ttk, messagebox

class EditMember:
    def __init__(self, parent, conn, cursor, refresh_callback):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self.show_edit_member()


    def show_edit_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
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

                ttk.Button(win, text="Save Changes", command=save_changes).grid(row=row, column=0, columnspan=2, pady=15)

            except mariadb.Error as e:
                messagebox.showerror("Error", str(e))

        ttk.Button(win, text="Load Member", command=load_member).grid(row=1, column=0, columnspan=2, pady=5)

   