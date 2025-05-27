import tkinter as tk
from tkinter import ttk

class BasePaymentWindow:
    def __init__(self, parent, conn, cursor, refresh_callback=None):
        self.win = tk.Toplevel(parent)
        self.conn = conn
        self.cursor = cursor
        self.refresh_callback = refresh_callback
        self._init_ui()

    def _init_ui(self):
        raise NotImplementedError("Subclasses must implement _init_ui")

    def get_org_options(self):
        try:
            self.cursor.execute("SELECT org_id, name FROM org")
            return [f"{org_id} - {name}" for org_id, name in self.cursor.fetchall()]
        except:
            return []