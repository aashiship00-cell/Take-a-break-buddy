import time
import tkinter as tk
import sys
import os
import threading
from playsound3 import playsound

# -------------------- CONFIG --------------------
ALERT_SOUND = "alert.wav"  # Make sure this file is in the same folder
# ------------------------------------------------

def get_resource_path(filename):
    """Get the path to resources when running as .exe or script."""
    if getattr(sys, 'frozen', False):  # If running as compiled exe
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base_path, filename)

def beep(root):
    """Play alert sound in background (non-blocking)."""
    def _play():
        try:
            playsound(get_resource_path(ALERT_SOUND))
        except Exception as e:
            print("Error playing sound:", e)
    threading.Thread(target=_play, daemon=True).start()

    # Bring window to front
    root.lift()
    root.attributes('-topmost', True)
    root.after(500, lambda: root.attributes('-topmost', False))

def center_window(win, width=600, height=350):
    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()
    x = (screen_w // 2) - (width // 2)
    y = (screen_h // 2) - (height // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")

# ----------- SHADOW LABEL FUNCTION --------------
def shadow_label(parent, text, font, fg="white", shadowcolor="black", bg=None, offset=(2, 2)):
    """Create a text label with shadow effect."""
    x, y = offset
    shadow = tk.Label(parent, text=text, font=font, fg=shadowcolor, bg=bg, wraplength=400, justify="left")
    shadow.place(relx=0.5, rely=0.5, anchor="center", x=x, y=y)

    label = tk.Label(parent, text=text, font=font, fg=fg, bg=bg, wraplength=400, justify="center")
    label.place(relx=0.5, rely=0.5, anchor="center")

    return label, shadow
# ------------------------------------------------

def start_cycle(root, label, shadow, work_duration, break_duration):
    """Main work/break loop inside Tkinter after startup."""

    def update_text(msg):
        label.config(text=msg)
        shadow.config(text=msg)

    def work_phase():
        update_text("Working... Timer started!")
        root.after(work_duration * 1000, break_phase)

    def break_phase():
        beep(root)
        countdown(break_duration)

    def countdown(remaining):
        if remaining > 0:
            update_text(f"Take a break buddy!\n\n{remaining} sec left")
            root.after(1000, countdown, remaining - 1)
        else:
            beep(root)
            work_phase()  # go back to work phase

    work_phase()

def start_app(root, work_entry, break_entry, config_frame):
    """Start app after user enters durations."""
    try:
        work_duration = int(work_entry.get()) * 60  # minutes → seconds
        break_duration = int(break_entry.get())    # already seconds
    except ValueError:
        work_duration = 20 * 60
        break_duration = 20

    # Remove input frame
    config_frame.destroy()

    # Create shadowed label
    label, shadow = shadow_label(root, "Starting...", ("Forte", 28),
                                 fg="white", shadowcolor="black", bg="#5E463B")

    # Start loop after UI loads
    root.after(100, lambda: start_cycle(root, label, shadow, work_duration, break_duration))

def main():
    root = tk.Tk()
    root.title("Take a break buddy")
    center_window(root)
    root.configure(bg="#5E463B")
    root.resizable(False, False)

    # --- Input Frame ---
    config_frame = tk.Frame(root, bg="#5E463B")
    config_frame.pack(expand=True)

    tk.Label(config_frame, text="Work duration (minutes):", font=("Arial", 14), bg="#5E463B", fg="white").pack(pady=5)
    work_entry = tk.Entry(config_frame, font=("Arial", 14))
    work_entry.insert(0, "20")  # default value
    work_entry.pack(pady=5)

    tk.Label(config_frame, text="Break duration (seconds):", font=("Arial", 14), bg="#5E463B", fg="white").pack(pady=5)
    break_entry = tk.Entry(config_frame, font=("Arial", 14))
    break_entry.insert(0, "20")  # default value
    break_entry.pack(pady=5)

    start_button = tk.Button(config_frame, text="Start", font=("Arial", 14),
                             command=lambda: start_app(root, work_entry, break_entry, config_frame))
    start_button.pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    main()
