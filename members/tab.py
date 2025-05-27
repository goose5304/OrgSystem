import tkinter as tk
from tkinter import ttk, messagebox
import datetime
from .AddNewMember import AddNewMember
from .AddExistingMember import AddExistingMember
from .SearchMember import SearchMember
from .EditMember import EditMember
from .DeleteMember import DeleteMember

class MembersTab:
    def __init__(self, parent, conn, cursor):
        self.parent = parent
        self.conn = conn
        self.cursor = cursor
        self._init_ui()

    def _init_ui(self):
        frame = ttk.Frame(self.parent, padding="10")
        frame.grid(row=0, column=0, sticky="nsew")
        self.parent.rowconfigure(0, weight=1)
        self.parent.columnconfigure(0, weight=1)

        ttk.Button(frame, text="Add New Member", command=self.show_add_member).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Add Existing Member", command=self.show_add_existing_member).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Search Member", command=self.show_search_member).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Edit Member", command=self.show_edit_member).grid(row=0, column=3, padx=5, pady=5, sticky="w")
        ttk.Button(frame, text="Delete Member", command=self.show_delete_member).grid(row=0, column=4, padx=5, pady=5, sticky="w")

        cols = ("ID", "First Name", "Middle Initial", "Last Name", "Suffix", "Gender", "Degree Program")
        self.tree = ttk.Treeview(frame, columns=cols, show="headings")
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, anchor=tk.CENTER)
        self.tree.grid(row=1, column=0, columnspan=5, sticky="nsew", pady=10)

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.grid(row=1, column=5, sticky="ns")

        frame.rowconfigure(1, weight=1)
        frame.columnconfigure(0, weight=1)

        self.refresh_data()

    def refresh_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            self.cursor.execute("SELECT * FROM member")
            for row in self.cursor:
                self.tree.insert("", "end", values=row)
        except Exception as e:
            messagebox.showerror("Error", f"Error fetching data: {e}")

    def show_add_member(self):
        AddNewMember(self.parent, self.conn, self.cursor, self.refresh_data)

    def show_add_existing_member(self):
        AddExistingMember(self.parent, self.conn, self.cursor)

    def show_search_member(self):
        SearchMember(self.parent, self.conn, self.cursor)

    def show_edit_member(self):
        EditMember(self.parent, self.conn, self.cursor, self.refresh_data)

    def show_delete_member(self):
        DeleteMember(self.parent, self.conn, self.cursor, self.refresh_data)

        