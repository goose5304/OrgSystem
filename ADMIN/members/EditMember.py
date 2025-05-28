import tkinter as tk
from tkinter import ttk, messagebox
import datetime
import re

class EditMember:
    def __init__(self, parent, conn, cursor, refresh_callback):
        self.parent           = parent
        self.conn             = conn
        self.cursor           = cursor
        self.refresh_callback = refresh_callback
        self.show_edit_member()

    def show_edit_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
        win.title("Edit Member")
        win.geometry("700x800")

        ttk.Label(win, text="Student ID:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        sid_entry = ttk.Entry(win)
        sid_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        ttk.Button(win, text="Load Member", command=lambda: load_member()).grid(row=0, column=2, padx=5, pady=5)

        self.widgets = {}  # membership editable widgets
        self.widgets_personal = {}  # personal info widgets (names, gender, degree, etc.)

        def clear_personal_info():
            for w in self.widgets_personal.values():
                w.destroy()
            self.widgets_personal.clear()

        def clear_membership_widgets():
            for w in self.widgets.values():
                w.destroy()
            self.widgets.clear()

        def validate_ay_format(ay):
            # Check if academic year follows the format 'YY-YY' with no spaces
            pattern = r'^\d{2}-\d{2}$'
            return bool(re.match(pattern, ay))

        def load_member():
            sid = sid_entry.get().strip()
            if not sid.isdigit():
                return messagebox.showerror("Error", "Enter a numeric Student ID.")

            clear_personal_info()
            clear_membership_widgets()

            # Fetch personal info
            self.cursor.execute(
                "SELECT fname, minit, lname, suffix, gender, degprog FROM member WHERE student_id=?",
                (sid,),
            )
            student = self.cursor.fetchone()
            if not student:
                return messagebox.showerror("Error", "Student not found.")

            # Display personal info (disabled)
            personal_labels = ["First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program"]
            for i, (lbl, val) in enumerate(zip(personal_labels, student), start=1):
                ttk.Label(win, text=f"{lbl}:").grid(row=i, column=0, sticky="w", padx=5, pady=2)
                e = ttk.Entry(win, width=40)
                e.grid(row=i, column=1, columnspan=2, sticky="w", padx=5, pady=2)
                e.config(state="normal")
                e.delete(0, tk.END)
                e.insert(0, val or "")
                e.config(state="disabled")
                self.widgets_personal[lbl] = e

            # After personal info, load memberships starting below last personal info row
            load_memberships(sid, dropdown_row=len(personal_labels) + 2)

        def load_memberships(sid, dropdown_row):
            # Clear old membership widgets first (dropdown, forms)
            clear_membership_widgets()

            self.cursor.execute("""
                SELECT s.org_id, o.name, s.ay, s.semester, s.batch,
                    s.status, s.role, s.committee, s.graduation_date
                FROM serves s
                JOIN org o ON s.org_id = o.org_id
                WHERE s.student_id=?
                ORDER BY s.ay DESC, s.semester DESC
            """, (sid,))
            membs = self.cursor.fetchall()
            if not membs:
                return messagebox.showinfo("Info", "No memberships for this student.")

            # Check for invalid academic year formats
            invalid_ay = [m[2] for m in membs if not validate_ay_format(m[2])]
            if invalid_ay:
                messagebox.showwarning("Warning", 
                    f"Found invalid academic year formats: {', '.join(invalid_ay)}\n"
                    "Please ensure all academic years follow the format 'YY-YY' with no spaces.")

            opts = []
            self.map = {}
            for i, (org_id, name, ay, sem, batch, status, role, comm, grad) in enumerate(membs):
                key = str(i)
                self.map[key] = {
                    "org_id": org_id, "name": name, "ay": ay, "semester": sem, "batch": batch,
                    "status": status, "role": role,
                    "committee": comm or "", "graduation_date": grad or ""
                }
                opts.append(f"{name} | AY: {ay} | Sem: {sem} | Batch: {batch} | Role: {role}")

            self.mvar = tk.StringVar()
            mcb = ttk.Combobox(win, values=opts, textvariable=self.mvar, state="readonly", width=80)
            mcb.grid(row=dropdown_row, column=1, columnspan=2, sticky="w", padx=5, pady=(5,2))
            mcb.bind("<<ComboboxSelected>>", on_select)

            build_form(dropdown_row + 1)

        def build_form(start_row):
            row = start_row
            labels = ["Status", "Role", "Committee", "Academic Year", "Semester", "Batch", "Graduation Date"]

            for lbl in labels:
                ttk.Label(win, text=f"{lbl}:").grid(row=row, column=0, sticky="w", padx=5, pady=3)

                if lbl == "Status":
                    w = ttk.Combobox(win, values=["active", "inactive", "expelled", "suspended", "alumni"],
                                    state="disabled", width=30)
                    w.bind("<<ComboboxSelected>>", lambda e: on_status_change())
                elif lbl == "Role":
                    w = ttk.Combobox(win, values=["Member", "Executive Committee"],
                                    state="disabled", width=30)
                    w.bind("<<ComboboxSelected>>", lambda e: on_role_change())
                elif lbl == "Committee":
                    w = ttk.Combobox(win, values=["", "President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"],
                                    state="disabled", width=30)
                elif lbl == "Academic Year":
                    ay_s = ttk.Entry(win, width=5, state="disabled")
                    ay_s.grid(row=row, column=1, padx=(5, 0), sticky="w")
                    ttk.Label(win, text="—").grid(row=row, column=1, padx=(50, 0), sticky="w")
                    ay_e = ttk.Entry(win, width=5, state="disabled")
                    ay_e.grid(row=row, column=1, padx=(70, 0), sticky="w")
                    self.widgets["AY Start"] = ay_s
                    self.widgets["AY End"] = ay_e
                    row += 1
                    continue
                elif lbl == "Semester":
                    w = ttk.Combobox(win, values=["1", "2"], state="disabled", width=30)
                elif lbl == "Batch":
                    w = ttk.Entry(win, state="disabled", width=30)
                else:  # Graduation Date
                    w = ttk.Entry(win, state="disabled", width=30)

                w.grid(row=row, column=1, columnspan=2, sticky="w", padx=5, pady=3)
                self.widgets[lbl] = w
                row += 1

            ttk.Button(win, text="Save Changes", command=save_changes).grid(row=row, column=0, columnspan=3, pady=15)

        def on_status_change():
            st = self.widgets["Status"].get()
            gd = self.widgets["Graduation Date"]
            if st == "alumni":
                gd.config(state="normal")
            else:
                gd.delete(0, tk.END)
                gd.config(state="disabled")

        def on_role_change():
            rl = self.widgets["Role"].get()
            cb = self.widgets["Committee"]
            if rl == "Executive Committee":
                cb.config(state="normal")
            else:
                cb.set("")  # clear selection
                cb.config(state="disabled")

        def on_select(event):
            val = self.mvar.get()
            sel_index = next((k for k, v in self.map.items() if
                            f"{v['name']} | AY: {v['ay']} | Sem: {v['semester']} | Batch: {v['batch']} | Role: {v['role']}" == val), None)
            if sel_index is None:
                return
            d = self.map[sel_index]

            editable = {"Status", "Role", "Committee", "Graduation Date"}
            for fld, w in self.widgets.items():
                if fld in editable:
                    w.config(state="normal")
                else:
                    w.config(state="disabled")

            start, end = d["ay"].split("-")
            self.widgets["AY Start"].config(state="normal")
            self.widgets["AY Start"].delete(0, tk.END)
            self.widgets["AY Start"].insert(0, start)
            self.widgets["AY Start"].config(state="disabled")

            self.widgets["AY End"].config(state="normal")
            self.widgets["AY End"].delete(0, tk.END)
            self.widgets["AY End"].insert(0, end)
            self.widgets["AY End"].config(state="disabled")

            self.widgets["Status"].set(d["status"])
            self.widgets["Role"].set(d["role"])
            self.widgets["Committee"].set(d["committee"])
            self.widgets["Semester"].set(d["semester"])

            # Batch field is always disabled and cannot be changed
            self.widgets["Batch"].config(state="normal")
            self.widgets["Batch"].delete(0, tk.END)
            self.widgets["Batch"].insert(0, d["batch"])
            self.widgets["Batch"].config(state="disabled")

            self.widgets["Graduation Date"].delete(0, tk.END)
            self.widgets["Graduation Date"].insert(0, d["graduation_date"])

            on_status_change()
            on_role_change()

        def save_changes():
            sid = sid_entry.get().strip()
            val = self.mvar.get()
            if not val:
                return messagebox.showerror("Error", "Select a membership to save.")

            sel_index = next((k for k, v in self.map.items() if
                            f"{v['name']} | AY: {v['ay']} | Sem: {v['semester']} | Batch: {v['batch']} | Role: {v['role']}" == val), None)
            if sel_index is None:
                return messagebox.showerror("Error", "Selected membership not found.")

            d = self.map[sel_index]

            status = self.widgets["Status"].get()
            role = self.widgets["Role"].get()
            committee = self.widgets["Committee"].get()
            raw_grad_date = self.widgets["Graduation Date"].get().strip()
            grad_date = raw_grad_date if raw_grad_date else None

            if status == "alumni":
                if not grad_date:
                    return messagebox.showerror("Validation Error", "Graduation date required for alumni.")
                try:
                    gd = datetime.datetime.strptime(grad_date, "%Y-%m-%d").date()
                    if gd > datetime.date.today():
                        return messagebox.showerror("Validation Error", "Graduation date cannot be in the future.")
                except ValueError:
                    return messagebox.showerror("Validation Error", "Graduation date must be YYYY-MM-DD.")

            if role == "Executive Committee" and not committee:
                return messagebox.showerror("Validation Error", "Committee position is required for Executive Committee.")

            # Update DB - Note that batch is not included in the UPDATE statement
            self.cursor.execute("""
                UPDATE serves SET status=?, role=?, committee=?, graduation_date=?
                WHERE student_id=? AND org_id=? AND ay=? AND semester=?
            """, (status, role, committee, grad_date, sid, d["org_id"], d["ay"], d["semester"]))
            self.conn.commit()

            messagebox.showinfo("Success", "Membership updated.")
            load_member()


        win.grab_set()
