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

        # top-level notebook
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill="both", expand=True)

        # create three frames
        self.member_frame = ttk.Frame(self.notebook)
        self.alumni_frame = ttk.Frame(self.notebook)
        self.active_frame = ttk.Frame(self.notebook)

        self.notebook.add(self.member_frame, text="Member Reports")
        self.notebook.add(self.alumni_frame, text="Alumni Reports")
        self.notebook.add(self.active_frame, text="Active Reports")

        # build each tab
        self._build_member_tab(self.member_frame)
        self._build_alumni_tab(self.alumni_frame)
        self._build_active_tab(self.active_frame)


    # helpers ----------------------------------------------------------------

    def _get_orgs(self):
        self.cursor.execute("SELECT org_id, name FROM org ORDER BY org_id")
        return self.cursor.fetchall()

    def _get_unique(self, table, col):
        self.cursor.execute(f"SELECT DISTINCT {col} FROM {table} WHERE {col} IS NOT NULL ORDER BY {col}")
        return [row[0] for row in self.cursor.fetchall()]

    def _get_selected_org_id(self, cb):
        val = cb.get()
        if val.startswith("All Organization"):
            return 0
        if "(ID " in val:
            return int(val.split("(ID ")[1].split(")")[0])
        return 0

    def _populate_tree(self, tree, columns, rows):
        tree.delete(*tree.get_children())
        tree["columns"] = columns
        for c in columns:
            tree.heading(c, text=c)
            tree.column(c, width=120, anchor="center")
        for r in rows:
            tree.insert("", "end", values=r)


    # --- Member Reports -----------------------------------------------------

    def _build_member_tab(self, frame):
        orgs   = self._get_orgs()
        years  = self._get_unique("serves", "ay")
        dps    = self._get_unique("member", "degprog")
        batches= self._get_unique("serves", "batch")

        # organization dropdown
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        org_opts = ["All Organization"] + [f"{name} (ID {oid})" for oid, name in orgs]
        self.member_org_cb = ttk.Combobox(frame, values=org_opts, state="readonly", width=30)
        self.member_org_cb.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.member_org_cb.current(0)

        # filter variables
        self.member_ay          = tk.StringVar()
        self.member_status      = tk.StringVar()
        self.member_role_type   = tk.StringVar()
        self.member_committee   = tk.StringVar()
        self.member_degprog     = tk.StringVar()
        self.member_batch       = tk.StringVar()
        self.member_gender      = tk.StringVar()
        self.member_sort_order  = tk.StringVar(value="Date: current to past")

        # filter definitions
        filters = [
            ("Academic Year:",  self.member_ay,        ["All Acad Year"] + years),
            ("Status:",         self.member_status,    ["All Status","active","inactive","expelled","suspended","alumni"]),
            ("Role Type:",      self.member_role_type, ["All Roles","Executive","Member"]),
            ("Committee:",      self.member_committee, ["All Committee","President","Vice President","Secretary","Treasurer","PIO","Auditor"]),
            ("Degree Program:", self.member_degprog,   ["All Degree Program"] + dps),
            ("Batch:",          self.member_batch,     ["All Batches"] + [str(b) for b in batches]),
            ("Gender:",         self.member_gender,    ["All Gender","F","M","NA"]),
            ("Sort Order:",     self.member_sort_order,["Date: current to past","Date: past to current"]),
        ]

        # render filters
        for i, (lbl, var, opts) in enumerate(filters, start=1):
            ttk.Label(frame, text=lbl).grid(row=i, column=0, sticky="w", padx=5, pady=2)
            cb = ttk.Combobox(frame, textvariable=var, values=opts, state="readonly", width=30)
            cb.grid(row=i, column=1, sticky="w", padx=5, pady=2)
            cb.current(0)

        # run button
        btn_row = len(filters) + 1
        ttk.Button(frame, text="Run Report", command=self._run_member_report)\
            .grid(row=btn_row, column=0, columnspan=2, pady=10)

        # result tree
        tree_row = btn_row + 1
        cols = ["Student ID","First Name","Middle Initial","Last Name","Suffix",
                "Gender","Degree Program","Role","Status","Committee",
                "Batch","Academic Year","Semester"]
        self.member_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.member_tree.heading(c, text=c)
            self.member_tree.column(c, width=100, anchor="center")
        self.member_tree.grid(row=tree_row, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        frame.rowconfigure(tree_row, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_member_report(self):
        try:
            org_id    = self._get_selected_org_id(self.member_org_cb)
            ay        = "" if self.member_ay.get()=="All Acad Year"     else self.member_ay.get()
            status    = "" if self.member_status.get()=="All Status"    else self.member_status.get()
            role_type = "" if self.member_role_type.get()=="All Roles"  else self.member_role_type.get()
            committee = "" if self.member_committee.get()=="All Committee" else self.member_committee.get()
            degprog   = "" if self.member_degprog.get()=="All Degree Program" else self.member_degprog.get()
            batch     = 0  if self.member_batch.get()=="All Batches"    else int(self.member_batch.get())
            gender    = "" if self.member_gender.get()=="All Gender"    else self.member_gender.get()
            sort_ord  = "desc" if self.member_sort_order.get()=="Date: current to past" else "asc"

            rows = run_member_report(
                self.cursor,
                org_id, ay, status, role_type,
                committee, degprog, batch, gender, sort_ord
            )
            if not rows:
                raise ValueError("No members found for the selected filters.")

            self._populate_tree(self.member_tree,
                ["Student ID","First Name","Middle Initial","Last Name","Suffix",
                 "Gender","Degree Program","Role","Status","Committee",
                 "Batch","Academic Year","Semester"],
                rows
            )
        except Exception as e:
            messagebox.showerror("Member Report Error", str(e))


    # --- Alumni Reports -----------------------------------------------------

    def _build_alumni_tab(self, frame):
        orgs = self._get_orgs()
        opts = ["All Organization"] + [f"{n} (ID {i})" for i,n in orgs]
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        self.alumni_org_cb = ttk.Combobox(frame, values=opts, state="readonly", width=30)
        self.alumni_org_cb.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.alumni_org_cb.current(0)

        # default date = today
        self.alumni_date = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))
        ttk.Label(frame, text="As of Date:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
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
            org_id   = self._get_selected_org_id(self.alumni_org_cb)
            date_str = self.alumni_date.get().strip()

            # validate format
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            if date_obj.date() > datetime.today().date():
                raise ValueError("Date cannot be in the future.")

            rows = run_alumni_report(self.cursor, org_id, date_str)
            if not rows:
                raise ValueError("No alumni found for the selected filters.")

            self._populate_tree(self.alumni_tree,
                ["Student ID","First Name","Middle Initial","Last Name","Suffix",
                 "Gender","Graduation Date","Organization","Academic Year","Semester","Batch"],
                rows
            )
        except Exception as e:
            messagebox.showerror("Alumni Report Error", str(e))


    # --- Active Reports -----------------------------------------------------
    
    def _build_active_tab(self, frame):
        orgs = self._get_orgs()
        ttk.Label(frame, text="Organization:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
        opts = ["All Organizations"] + [f"{name} (ID {oid})" for oid, name in orgs]
        self.active_org_cb = ttk.Combobox(frame, values=opts, state="readonly", width=30)
        self.active_org_cb.grid(row=0, column=1, sticky="w", padx=5, pady=3)
        self.active_org_cb.current(0)

        self.active_nsem = tk.StringVar()
        ttk.Label(frame, text="# of Semesters:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
        ttk.Entry(frame, textvariable=self.active_nsem, width=10).grid(row=1, column=1, sticky="w", padx=5, pady=3)

        ttk.Button(frame, text="Run Report", command=self._run_active_report)\
            .grid(row=2, column=0, columnspan=2, pady=10)

        cols = ["Organization", "Active Members", "Total Members", "Percentage (%)"]
        self.active_tree = ttk.Treeview(frame, columns=cols, show="headings", height=15)
        for c in cols:
            self.active_tree.heading(c, text=c)
            self.active_tree.column(c, width=140, anchor="center")
        self.active_tree.grid(row=3, column=0, columnspan=2, sticky="nsew", padx=5, pady=5)
        frame.rowconfigure(3, weight=1)
        frame.columnconfigure(1, weight=1)

    def _run_active_report(self):
        org_text = self.active_org_cb.get()
        nsem = self.active_nsem.get().strip()

        # validate n_semesters
        if not nsem.isdigit() or int(nsem) < 1:
            return messagebox.showerror("Invalid Input", "# of Semesters must be a positive integer.")
        n_sem = int(nsem)

        # determine org_ids list
        all_orgs = self._get_orgs()
        if org_text == "All Organizations":
            org_ids = [oid for oid, _ in all_orgs]
        else:
            parts = org_text.rsplit("(ID ", 1)
            if len(parts) < 2:
                return messagebox.showerror("Invalid Organization", "Please select a valid organization.")
            org_ids = [int(parts[1].rstrip(")"))]

        # run report
        rows = run_active_report(self.cursor, org_ids, n_sem)
        if not rows:
            return messagebox.showerror("No Data", f"No active/inactive data found for last {n_sem} semester(s).")

        # populate
        self._populate_tree(self.active_tree,
            ["Organization", "Active Members", "Total Members", "Percentage (%)"],
            rows
        )
