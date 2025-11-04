# ui.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import init_db, get_daily_usage_raw
from main import start_background_tracker
from datetime import datetime
import sqlite3

REFRESH_MS = 5000  # refresh every 5 seconds

def format_seconds(seconds):
    seconds = int(seconds)
    hrs = seconds // 3600
    mins = (seconds % 3600) // 60
    secs = seconds % 60
    if hrs > 0:
        return f"{hrs} hr {mins} min"
    if mins > 0:
        return f"{mins} min {secs} sec"
    return f"{secs} sec"

class AppUI:
    def __init__(self, root):
        self.root = root
        root.title("Today's Screen Time")
        root.geometry("480x520")

        header = tk.Label(root, text="🕒 Today's Screen Time", font=("Arial", 16, "bold"))
        header.pack(pady=8)

        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=6)

        self.start_btn = ttk.Button(btn_frame, text="Start Tracking", command=self.start_tracking)
        self.start_btn.grid(row=0, column=0, padx=6)

        self.refresh_btn = ttk.Button(btn_frame, text="Refresh Now", command=self.refresh_table)
        self.refresh_btn.grid(row=0, column=1, padx=6)

        columns = ("App Name", "Duration")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=18)
        self.tree.heading("App Name", text="App Name")
        self.tree.heading("Duration", text="Duration")
        self.tree.column("App Name", width=260)
        self.tree.column("Duration", width=180, anchor="center")
        self.tree.pack(padx=8, pady=8, fill="both", expand=True)

        # initialize DB
        init_db()

        # start with current data
        self.refresh_table()
        # schedule periodic refresh
        root.after(REFRESH_MS, self.periodic_refresh)

        self.tracker_started = False

    def start_tracking(self):
        if not self.tracker_started:
            start_background_tracker()
            self.tracker_started = True
            self.start_btn.config(text="Tracking...")
            messagebox.showinfo("Started", "Background tracking started.")
        else:
            messagebox.showinfo("Already running", "Tracker is already running.")

    def refresh_table(self):
        rows = get_daily_usage_raw()  # returns (app_name, seconds)
        # clear
        for i in self.tree.get_children():
            self.tree.delete(i)
        # insert formatted
        for app, seconds in rows:
            self.tree.insert("", "end", values=(app, format_seconds(seconds)))

    def periodic_refresh(self):
        self.refresh_table()
        self.root.after(REFRESH_MS, self.periodic_refresh)

if __name__ == "__main__":
    root = tk.Tk()
    app = AppUI(root)
    root.mainloop()
