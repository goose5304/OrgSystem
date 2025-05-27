import tkinter as tk
from tkinter import ttk, messagebox

class SearchMember:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.show_search_member()



    def show_search_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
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
