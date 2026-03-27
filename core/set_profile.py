import threading
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from config.paths import PROFILES_DIR,ICON_PATH
from ui.shape import RoundedButton
from ui.theme import FONT_LARGE,TEXT_DARK
from core.start import sigh_in
def creat_new_profile(profile_dir_name):
    profile_path = Path(PROFILES_DIR) / profile_dir_name
    profile_path.mkdir(parents=True, exist_ok=True)
    return str(profile_path)

# ===============================
# UI (Grid Layout)
# ===============================

def run_signin(entry_widget):
    profile_name = entry_widget.get().strip()

    if not profile_name:
        messagebox.showerror("Error", "Please enter profile name")
        return

    profile_path = creat_new_profile(profile_name)

    threading.Thread(
        target=sigh_in,
        args=(profile_path,),
        daemon=True
    ).start()


def creat_profile_app(parent):

    window = tk.Toplevel(parent)
    window.title("Tạo Profile")
    window.iconbitmap(ICON_PATH)
    window.geometry("400x150")

    # Modal
    window.transient(parent)
    window.grab_set()
    window.focus()

    # ====== Chia layout 3 phần: trên - giữa - dưới ======
    window.rowconfigure(0, weight=1)   # đẩy nội dung xuống giữa
    window.rowconfigure(1, weight=0)   # phần input
    window.rowconfigure(2, weight=1)   # đẩy nội dung lên giữa
    window.rowconfigure(3, weight=0)   # phần nút

    window.columnconfigure(0, weight=1)

    # ====== Frame giữa (Label + Entry) ======
    center_frame = tk.Frame(window)
    center_frame.grid(row=1, column=0)

    tk.Label(center_frame, text="Profile name:",font=FONT_LARGE,fg=TEXT_DARK).grid(row=0, column=0, padx=10, pady=10)

    entry = tk.Entry(center_frame, width=35)
    entry.grid(row=0, column=1, padx=10, pady=10)

    # ====== Frame dưới (2 nút sát đáy) ======
    bottom_bar = tk.Frame(window)
    bottom_bar.grid(row=3, column=0, pady=10)

    login_btn = RoundedButton(
        bottom_bar,
        text="Đăng nhập",
        fixed_width=150,
        fixed_height=40,
        command=lambda: run_signin(entry)
    )
    login_btn.grid(row=0, column=0, padx=10)

    done_btn = RoundedButton(
        bottom_bar,
        text="Xong",
        fixed_width=150,
        fixed_height=40,
        command=window.destroy
    )
    done_btn.grid(row=0, column=1, padx=10)

    window.wait_window()