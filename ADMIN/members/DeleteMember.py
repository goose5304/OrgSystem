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
        win.geometry("500x400")

        ttk.Label(win, text="Enter Student ID:").grid(row=0, column=0, padx=5, pady=5)
        sid_entry = ttk.Entry(win)
        sid_entry.grid(row=0, column=1, padx=5, pady=5)


        def load_memberships():
            sid = sid_entry.get().strip()
            if not sid:
                messagebox.showerror("Error", "Please enter a student ID.")
                return

            self.cursor.execute("""
                SELECT s.org_id, o.name, s.ay, s.semester, s.role 
                FROM serves s
                JOIN org o ON s.org_id = o.org_id
                WHERE s.student_id = ?
                ORDER BY s.ay DESC, s.semester DESC
            """, (sid,))
            memberships = self.cursor.fetchall()
            
            if not memberships:
                messagebox.showinfo("Info", "No organization memberships found.")
                return

            # Create a frame for the membership list
            list_frame = ttk.Frame(win)
            list_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="nsew")
            
            # Create a treeview to display memberships
            columns = ("org_id", "org_name", "ay", "semester", "role")
            tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=5)
            
            # Define headings
            tree.heading("org_id", text="Org ID")
            tree.heading("org_name", text="Organization")
            tree.heading("ay", text="Academic Year")
            tree.heading("semester", text="Semester")
            tree.heading("role", text="Role")
            
            # Define columns
            tree.column("org_id", width=50)
            tree.column("org_name", width=150)
            tree.column("ay", width=80)
            tree.column("semester", width=80)
            tree.column("role", width=100)
            
            # Add scrollbar
            scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side="right", fill="y")
            tree.pack(side="left", fill="both", expand=True)
            
            # Insert data
            for membership in memberships:
                tree.insert("", "end", values=membership)

            def delete_selected():
                selected = tree.selection()
                if not selected:
                    messagebox.showerror("Error", "Please select a membership record to delete.")
                    return
                
                confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this membership record?")
                if not confirm:
                    return
                
                try:
                    values = tree.item(selected[0])['values']
                    org_id, _, ay, semester, role = values
                    
                    # self.cursor.execute("""
                    #     DELETE FROM serves 
                    #     WHERE student_id = ? AND org_id = ? AND ay = ? AND semester = ? AND role = ?
                    # """, (sid, org_id, ay, semester, role))
                    self.cursor.execute("UPDATE serves SET status = 'Suspended' WHERE student_id = ?", (sid,))
                    
                    # Check if student has any remaining memberships
                    self.cursor.execute("SELECT COUNT(*) FROM serves WHERE student_id = ?", (sid,))
                    remaining = self.cursor.fetchone()[0]
                    
                    if remaining == 0:
                        # self.cursor.execute("DELETE FROM member WHERE student_id = ?", (sid,))
                        self.cursor.execute("UPDATE serves SET status = 'Suspended' WHERE student_id = ?", (sid,))
                    self.conn.commit()
                    messagebox.showinfo("Success", "Membership record deleted successfully.")
                    win.destroy()
                    self.refresh_callback()
                except Exception as e:
                    self.conn.rollback()
                    messagebox.showerror("Error", f"Failed to delete record: {str(e)}")

            ttk.Button(win, text="Delete Selected", command=delete_selected).grid(row=3, column=0, columnspan=2, pady=10)

        ttk.Button(win, text="Search Member", command=load_memberships).grid(row=1, column=0, columnspan=2, pady=5)

        