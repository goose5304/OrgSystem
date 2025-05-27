import tkinter as tk
from tkinter import ttk, messagebox

class DeleteMember:
    def __init__(self, parent, conn, cursor, refresh_callback):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self.show_delete_member()


    def show_delete_member(self):
        win = tk.Toplevel(self.parent.winfo_toplevel())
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

            ttk.Button(win, text="Delete", command=delete).grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(win, text="Load Member", command=load_orgs).grid(row=1, column=0, columnspan=2, pady=5)

        