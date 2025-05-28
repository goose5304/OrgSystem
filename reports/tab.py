import tkinter as tk
from tkinter import ttk, messagebox
from .member_reports import run_member_report
from .alumni_reports import run_alumni_report
from .active_reports import run_active_report
from datetime import datetime

class ReportsTab:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor

        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True)

        # Frames for each report section
        self.member_frame = ttk.Frame(self.notebook)
        self.alumni_frame = ttk.Frame(self.notebook)
        self.active_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.member_frame, text="Member Reports")
        self.notebook.add(self.alumni_frame, text="Alumni Reports")
        self.notebook.add(self.active_frame, text="Active Reports")

        self._build_member_tab(self.member_frame)
        self._build_alumni_tab(self.alumni_frame)
        self._build_active_tab(self.active_frame)

    def _get_orgs(self):
        # Order by org_id ascending
        self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
        return self.cursor.fetchall()

    def _get_selected_org_id(self, combobox):
        val = combobox.get()
        if '(ID ' in val:
            return int(val.split('(ID ')[1].split(')')[0])
        return 0  # represents "All Organization"

    def _get_unique_values(self, table, column):
        self.cursor.execute(f"SELECT DISTINCT {column} FROM {table} ORDER BY {column}")
        return [row[0] for row in self.cursor.fetchall() if row[0] is not None]

    def _populate_tree(self, tree, columns, rows):
        tree.delete(*tree.get_children())
        tree["columns"] = columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        for row in rows:
            tree.insert('', 'end', values=row)

    # --- Member Reports ---
    def _build_member_tab(self, frame):
        orgs = self._get_orgs()
        years = self._get_unique_values("serves", "ay")
        degree_programs = self._get_unique_values("member", "degprog")
        batches = self._get_unique_values("serves", "batch")

        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky='w', padx=5, pady=3)
        org_options = ["All Organization"] + [f"{name} (ID {oid})" for oid, name in orgs]
        self.member_org_cb = ttk.Combobox(frame, values=org_options, state="readonly", width=30)
        self.member_org_cb.grid(row=0, column=1, sticky='w', padx=5, pady=3)
        self.member_org_cb.current(0)

        # Filter variables
        self.member_ay = tk.StringVar()
        self.member_status = tk.StringVar()
        self.member_role_type = tk.StringVar()
        self.member_committee = tk.StringVar()
        self.member_degprog = tk.StringVar()
        self.member_batch = tk.StringVar()
        self.member_gender = tk.StringVar()
        self.member_sort_order = tk.StringVar(value="Date: current to past")

        filters = [
            ("Academic Year:", self.member_ay, ["All Acad Year"] + years),
            ("Status:",        self.member_status, ["All Status", "active", "inactive", "expelled", "suspended", "alumni"]),
            ("Role Type:",     self.member_role_type, ["All Roles", "Executive", "Member"]),
            ("Committee:",     self.member_committee, ["All Committee", "President", "Vice President", "Secretary", "Treasurer", "PIO", "Auditor"]),
            ("Degree Program:",self.member_degprog, ["All Degree Program"] + degree_programs),
            ("Batch:",         self.member_batch, ["All Batches"] + [str(b) for b in batches]),
            ("Gender:",        self.member_gender, ["All Gender", "F", "M", "NA"]),
            ("Sort Order:",    self.member_sort_order, ["Date: current to past", "Date: past to current"]),
        ]

        for i, (label, var, opts) in enumerate(filters, start=1):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky='w', padx=5, pady=2)
            cb = ttk.Combobox(frame, textvariable=var, values=opts, state="readonly", width=30)
            cb.grid(row=i, column=1, sticky='w', padx=5, pady=2)
            cb.current(0)

        ttk.Button(frame, text="Run Report", command=self._run_member_report)\
            .grid(row=len(filters)+1, column=0, columnspan=2, pady=10)

        cols = ["Student ID","First Name","Middle Initial","Last Name","Suffix","Gender",
                "Degree Program","Role","Status","Committee","Batch","Academic Year","Semester"]
        self.member_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.member_tree.heading(c, text=c)
            self.member_tree.column(c, width=100, anchor="center")
        self.member_tree.grid(row=len(filters)+2, column=0, columnspan=2, sticky='nsew', padx=5, pady=5)
        frame.rowconfigure(len(filters)+2, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_member_report(self):
        try:
            org_id    = self._get_selected_org_id(self.member_org_cb)
            ay        = "" if self.member_ay.get()=="All Acad Year" else self.member_ay.get()
            status    = "" if self.member_status.get()=="All Status" else self.member_status.get()
            role_type = "" if self.member_role_type.get()=="All Roles" else self.member_role_type.get()
            committee = "" if self.member_committee.get()=="All Committee" else self.member_committee.get()
            degprog   = "" if self.member_degprog.get()=="All Degree Program" else self.member_degprog.get()
            batch     = 0  if self.member_batch.get()=="All Batches" else int(self.member_batch.get())
            gender    = "" if self.member_gender.get()=="All Gender" else self.member_gender.get()
            sort_ord  = "desc" if self.member_sort_order.get()=="Date: current to past" else "asc"

            rows = run_member_report(
                self.cursor,
                org_id, ay, status, role_type,
                committee, degprog, batch, gender, sort_ord
            )
            # Note: run_member_report must accept gender param in this order.
            self._populate_tree(self.member_tree,
                ["Student ID","First Name","Middle Initial","Last Name","Suffix","Gender",
                 "Degree Program","Role","Status","Committee","Batch","Academic Year","Semester"],
                rows
            )
        except Exception as e:
            messagebox.showerror("Member Report Error", str(e))

    # --- Alumni Reports ---
    def _build_alumni_tab(self, frame):
        orgs = self._get_orgs()

        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        opts = ["All Organization"] + [f"{name} (ID {oid})" for oid, name in orgs]
        self.alumni_org_cb = ttk.Combobox(frame, values=opts, state="readonly", width=30)
        self.alumni_org_cb.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.alumni_org_cb.current(0)

        # Set default date to today's date
        self.alumni_date = tk.StringVar()
        self.alumni_date.set(datetime.today().strftime("%Y-%m-%d"))

        ttk.Label(frame, text="As of Date (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        ttk.Entry(frame, textvariable=self.alumni_date, width=30).grid(row=1, column=1, sticky="w", padx=5, pady=3)

        ttk.Button(frame, text="Run Report", command=self._run_alumni_report)\
            .grid(row=2, column=0, columnspan=2, pady=10)

        cols = ["Student ID","First Name","Middle Initial","Last Name","Suffix",
                "Gender","Graduation Date","Organization","Academic Year","Semester","Batch"]
        self.alumni_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.alumni_tree.heading(c, text=c)
            self.alumni_tree.column(c, width=120, anchor="center")
        self.alumni_tree.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        frame.rowconfigure(3, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_alumni_report(self):
        try:
            org_id = self._get_selected_org_id(self.alumni_org_cb)
            date_str = self.alumni_date.get().strip()

            # Validate date format
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Invalid date format. Please use YYYY-MM-DD.")

            # Check if date is in the future
            if date_obj.date() > datetime.today().date():
                raise ValueError("Invalid date. Date cannot be in the future.")

            rows = run_alumni_report(self.cursor, org_id, date_str)
            # run_alumni_report must return columns in this order:
            # student_id, fname, minit, lname, suffix, gender, graduation_date, org_name, ay, semester, batch
            self._populate_tree(self.alumni_tree,
                ["Student ID","First Name","Middle Initial","Last Name","Suffix",
                "Gender","Graduation Date","Organization","Academic Year","Semester","Batch"],
                rows
            )
        except Exception as e:
            messagebox.showerror("Alumni Report Error", str(e))

    # --- Active Reports ---
    def _build_active_tab(self, frame):
        orgs = self._get_orgs()
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky='w', padx=5, pady=3)
        opts = ["All Organization"] + [f"{name} (ID {oid})" for oid, name in orgs]
        self.active_org_cb = ttk.Combobox(frame, values=opts, state="readonly", width=30)
        self.active_org_cb.grid(row=0, column=1, sticky='w', padx=5, pady=3)
        self.active_org_cb.current(0)

        self.active_nsem = tk.StringVar()
        ttk.Label(frame, text="# of Semesters:").grid(row=1, column=0, sticky='w', padx=5, pady=3)
        ttk.Entry(frame, textvariable=self.active_nsem, width=30).grid(row=1, column=1, sticky='w', padx=5, pady=3)

        ttk.Button(frame, text="Run Report", command=self._run_active_report)\
            .grid(row=2, column=0, columnspan=2, pady=10)

        cols = ["Status","Count"]
        self.active_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.active_tree.heading(c, text=c)
            self.active_tree.column(c, width=120, anchor="center")
        self.active_tree.grid(row=3, column=0, columnspan=2, sticky='nsew', padx=5, pady=5)
        frame.rowconfigure(3, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_active_report(self):
        try:
            org_id = self._get_selected_org_id(self.active_org_cb)
            n_sem  = int(self.active_nsem.get())
            rows   = run_active_report(self.cursor, org_id, n_sem)
            self._populate_tree(self.active_tree, ["Status","Count"], rows)
        except Exception as e:
            messagebox.showerror("Active Report Error", str(e))
