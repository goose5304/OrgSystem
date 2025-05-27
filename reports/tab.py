import tkinter as tk
from tkinter import ttk, messagebox
from .member_reports import run_member_report
from .alumni_reports import run_alumni_report
from .active_reports import run_active_report
from datetime import datetime

class ReportsTab:
    """
    Main ReportsTab UI. Adds three sections (Member, Alumni, Active) as sub-tabs.
    Each section has its own filters, run button, and Treeview for results.
    """
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor

        # Create a notebook for the three report sections
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True)

        # --- Member Reports Tab ---
        self.member_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.member_frame, text="Member Reports")
        self._build_member_tab(self.member_frame)

        # --- Alumni Reports Tab ---
        self.alumni_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.alumni_frame, text="Alumni Reports")
        self._build_alumni_tab(self.alumni_frame)

        # --- Active Reports Tab ---
        self.active_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.active_frame, text="Active Reports")
        self._build_active_tab(self.active_frame)

    def _get_orgs(self):
        """Fetch all organizations for dropdowns."""
        self.cursor.execute("SELECT org_id, name FROM org ORDER BY name")
        return self.cursor.fetchall()

    # --- Member Reports Section ---
    def _build_member_tab(self, frame):
        orgs = self._get_orgs()
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky='w')
        self.member_org_var = tk.IntVar(value=orgs[0][0] if orgs else 0)
        self.member_org_cb = ttk.Combobox(frame, values=[f"{o[1]} (ID {o[0]})" for o in orgs], state="readonly")
        self.member_org_cb.grid(row=0, column=1, sticky='w')
        if orgs:
            self.member_org_cb.current(0)
        # Other filters
        ttk.Label(frame, text="Academic Year:").grid(row=1, column=0, sticky='w')
        self.member_ay = tk.StringVar()
        ttk.Entry(frame, textvariable=self.member_ay).grid(row=1, column=1, sticky='w')
        ttk.Label(frame, text="Status:").grid(row=2, column=0, sticky='w')
        self.member_status = tk.StringVar()
        ttk.Entry(frame, textvariable=self.member_status).grid(row=2, column=1, sticky='w')
        ttk.Label(frame, text="Role Type:").grid(row=3, column=0, sticky='w')
        self.member_role_type = tk.StringVar()
        ttk.Combobox(frame, textvariable=self.member_role_type, values=["Executive", "Member", "All"], state="readonly").grid(row=3, column=1, sticky='w')
        ttk.Label(frame, text="Committee:").grid(row=4, column=0, sticky='w')
        self.member_committee = tk.StringVar()
        ttk.Entry(frame, textvariable=self.member_committee).grid(row=4, column=1, sticky='w')
        ttk.Label(frame, text="Degree Program:").grid(row=5, column=0, sticky='w')
        self.member_degprog = tk.StringVar()
        ttk.Entry(frame, textvariable=self.member_degprog).grid(row=5, column=1, sticky='w')
        ttk.Label(frame, text="Batch:").grid(row=6, column=0, sticky='w')
        self.member_batch = tk.StringVar()
        ttk.Entry(frame, textvariable=self.member_batch).grid(row=6, column=1, sticky='w')
        ttk.Label(frame, text="Sort Order:").grid(row=7, column=0, sticky='w')
        self.member_sort_order = tk.StringVar(value="desc")
        ttk.Combobox(frame, textvariable=self.member_sort_order, values=["asc", "desc"], state="readonly").grid(row=7, column=1, sticky='w')
        ttk.Button(frame, text="Run", command=self._run_member_report).grid(row=8, column=0, columnspan=2, pady=5)
        # Treeview
        self.member_tree = ttk.Treeview(frame, show="headings")
        self.member_tree.grid(row=9, column=0, columnspan=2, sticky='nsew')
        frame.rowconfigure(9, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_member_report(self):
        try:
            org_id = self._get_selected_org_id(self.member_org_cb)
            rows = run_member_report(
                self.cursor,
                org_id,
                self.member_ay.get(),
                self.member_status.get(),
                self.member_role_type.get(),
                self.member_committee.get(),
                self.member_degprog.get(),
                self.member_batch.get(),
                self.member_sort_order.get()
            )
            columns = ["student_id", "fname", "lname", "role", "status", "committee", "gender", "degprog", "batch", "ay", "semester"]
            self._populate_tree(self.member_tree, columns, rows)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- Alumni Reports Section ---
    def _build_alumni_tab(self, frame):
        orgs = self._get_orgs()
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky='w')
        self.alumni_org_cb = ttk.Combobox(frame, values=[f"{o[1]} (ID {o[0]})" for o in orgs], state="readonly")
        self.alumni_org_cb.grid(row=0, column=1, sticky='w')
        if orgs:
            self.alumni_org_cb.current(0)
        ttk.Label(frame, text="As of Date (YYYY-MM-DD):").grid(row=1, column=0, sticky='w')
        self.alumni_date = tk.StringVar()
        ttk.Entry(frame, textvariable=self.alumni_date).grid(row=1, column=1, sticky='w')
        ttk.Button(frame, text="Run", command=self._run_alumni_report).grid(row=2, column=0, columnspan=2, pady=5)
        self.alumni_tree = ttk.Treeview(frame, show="headings")
        self.alumni_tree.grid(row=3, column=0, columnspan=2, sticky='nsew')
        frame.rowconfigure(3, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_alumni_report(self):
        try:
            org_id = self._get_selected_org_id(self.alumni_org_cb)
            as_of_date = self.alumni_date.get()
            # Validate date
            if as_of_date:
                datetime.strptime(as_of_date, "%Y-%m-%d")
            rows = run_alumni_report(self.cursor, org_id, as_of_date)
            columns = ["student_id", "fname", "lname", "ay", "semester", "batch", "graduation_date"]
            self._populate_tree(self.alumni_tree, columns, rows)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    # --- Active Reports Section ---
    def _build_active_tab(self, frame):
        orgs = self._get_orgs()
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky='w')
        self.active_org_cb = ttk.Combobox(frame, values=[f"{o[1]} (ID {o[0]})" for o in orgs], state="readonly")
        self.active_org_cb.grid(row=0, column=1, sticky='w')
        if orgs:
            self.active_org_cb.current(0)
        ttk.Label(frame, text="# of Semesters:").grid(row=1, column=0, sticky='w')
        self.active_nsem = tk.StringVar()
        ttk.Entry(frame, textvariable=self.active_nsem).grid(row=1, column=1, sticky='w')
        ttk.Button(frame, text="Run", command=self._run_active_report).grid(row=2, column=0, columnspan=2, pady=5)
        self.active_tree = ttk.Treeview(frame, show="headings")
        self.active_tree.grid(row=3, column=0, columnspan=2, sticky='nsew')
        frame.rowconfigure(3, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_active_report(self):
        try:
            org_id = self._get_selected_org_id(self.active_org_cb)
            n_sem = int(self.active_nsem.get())
            rows = run_active_report(self.cursor, org_id, n_sem)
            columns = ["status", "count"]
            self._populate_tree(self.active_tree, columns, rows)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _populate_tree(self, tree, columns, rows):
        tree.delete(*tree.get_children())
        tree["columns"] = columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        for row in rows:
            tree.insert('', 'end', values=row)

    def _get_selected_org_id(self, combobox):
        """Extract org_id from combobox selection."""
        val = combobox.get()
        if not val:
            return 0
        # Assumes format: 'Org Name (ID 3)'
        if '(ID ' in val:
            return int(val.split('(ID ')[1].split(')')[0])
        return 0 