# main.py
import time
from datetime import datetime, date
import psutil
import threading

from database import init_db, log_usage, clear_old_data

# Windows-specific active window → process name
def get_active_app_name():
    try:
        import ctypes
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        pid = ctypes.c_ulong()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        pid_val = pid.value
        if pid_val:
            proc = psutil.Process(pid_val)
            name = proc.name()  # e.g. 'chrome.exe'
            # normalize
            name = name.rsplit('.', 1)[0]  # strip .exe
            return name.capitalize()
    except Exception:
        pass

    # fallback
    try:
        import pygetwindow as gw
        w = gw.getActiveWindow()
        if w and w.title:
            # fallback: use first token (not ideal but fallback)
            return w.title.split(' - ')[-1][:30]
    except Exception:
        pass

    return "Unknown"

def tracker_loop(interval_seconds=5):
    init_db()
    clear_old_data()  # remove previous days' rows (safe)
    current_app = get_active_app_name()
    start_time = datetime.now()
    current_day = date.today()

    while True:
        time.sleep(interval_seconds)
        # Check day rollover
        if date.today() != current_day:
            current_day = date.today()
            clear_old_data()

        active_app = get_active_app_name()
        if active_app != current_app:
            # save duration for previous app
            end_time = datetime.now()
            delta = int((end_time - start_time).total_seconds())
            if delta > 0:
                log_usage(current_app, delta)
            current_app = active_app
            start_time = datetime.now()
        else:
            # same app still active, keep running; we flush durations only when app changes or on stop
            pass

def start_background_tracker(interval_seconds=5):
    t = threading.Thread(target=tracker_loop, args=(interval_seconds,), daemon=True)
    t.start()
    return t

if __name__ == "__main__":
    start_background_tracker()
    print("Tracker started (press Ctrl+C to stop main thread).")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("Stopping.")
