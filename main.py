from core.send_yandex import send_yandex
import os
import tkinter as tk
from tkinter import filedialog
import pandas as pd
import random
from tkinter import messagebox
import csv
from datetime import datetime
import subprocess
import threading
from tkinter import ttk
import os
import shutil
import time

from core.start import sigh_in
from core.set_profile import creat_profile_app
from core.send_zalo import get_browser_and_page_zalo,send_zalo_one
from config.paths import PROFILES_DIR,CUSTOMER_FOLDER,DATA_DIR,MODERN_CSV_PATH,ICON_PATH
from core.task_crm import set_task
from core.filter_data import run_filter


from ui.shape import RoundedButton, ToggleSwitch, RoundedCard,OverlayManager
import ui.theme as theme

stop_event = threading.Event()
LISTBOX_WIDTH = 30
LISTBOX_HEIGHT = 4
ANIMATION_SPEED = 1
STEP = 1
left_data ={
    "profiles":[],
    "excel_file":[] 
}
right_data_list = []
is_running = False


import requests
import sys
from tkinter import messagebox

GITHUB_STATUS_URL = "https://raw.githubusercontent.com/DungCaad/hope-tool/refs/heads/main/status.json"


def check_app_status():
    try:
        response = requests.get(GITHUB_STATUS_URL, timeout=5)

        if response.status_code != 200:
            return False, "Không thể xác minh ứng dụng (Status Code lỗi)."

        try:
            data = response.json()
        except ValueError:
            return False, "Dữ liệu kiểm tra không hợp lệ."

        # Bắt buộc phải có key enabled
        if "enabled" not in data:
            return False, "Thiếu cấu hình kiểm tra."

        if data["enabled"] is not True:
            message = data.get("message", "Ứng dụng đã bị khóa.")
            return False, message

        return True, ""

    except requests.exceptions.Timeout:
        return False, "Máy chủ kiểm tra không phản hồi (Timeout)."

    except requests.exceptions.ConnectionError:
        return False, "Không thể kết nối tới máy chủ kiểm tra."

    except Exception as e:
        return False, f"Lỗi không xác định: {str(e)}"

# =========================
# Load profile folders
# =========================
selected_profiles = set()
def load_profiles():
    listbox.delete(0, tk.END)

    if os.path.exists(PROFILES_DIR):
        folders = [
            f for f in os.listdir(PROFILES_DIR)
            if os.path.isdir(os.path.join(PROFILES_DIR, f))
        ]
    else:
        folders = []

    for folder in folders:
        listbox.insert(tk.END, folder)


    # 👇 restore selection
    for i in range(listbox.size()):
        if listbox.get(i) in selected_profiles:
            listbox.selection_set(i)


# =========================
# Handle select
# =========================
def on_select(event):
    global selected_profiles

    selected_indices = listbox.curselection()
    selected_profiles = {
        listbox.get(i)
        for i in selected_indices
    }

# =========================
# ROOT
# =========================
run_filter()
ok, msg = check_app_status()


root = tk.Tk()
root.title("Profile Manager")
root.iconbitmap(ICON_PATH)
root.state("zoomed")
root.configure(bg=theme.BACKGROUND)

if not ok:
    root.after(0, lambda: messagebox.showerror("Thông báo", msg))
    sys.exit()

show_browser_var = tk.BooleanVar(value=True)  # mặc định là hiện web
profiles_visible = False
target_height = 200

if not ok:
    root.after(0, lambda: messagebox.showerror("Thông báo", msg))
    sys.exit()
if not ok:
    root.after(0, lambda: messagebox.showerror("Thông báo", msg))
    sys.exit()
for folder in [PROFILES_DIR, DATA_DIR, CUSTOMER_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)
# =========================
# Main container chia 2 cột
# =========================
main_container = tk.Frame(root, bg=theme.BACKGROUND)
main_container.pack(fill="both", expand=True)

main_container.columnconfigure(0, weight=0)  # left không giãn
main_container.columnconfigure(1, weight=1)  # right giãn full

main_container.rowconfigure(0, weight=1)
# =========================
# LEFT PANEL
# =========================
left_panel = tk.Frame(
    main_container,
    bg=theme.BACKGROUND,
    width=340
)
left_panel.grid(row=0, column=0, sticky="ns")
left_panel.grid_propagate(False)

# chia 2 hàng
left_panel.rowconfigure(0, weight=1)  # content
left_panel.rowconfigure(1, weight=0)  # bottom
left_panel.columnconfigure(0, weight=1)

# =========================
# RIGHT PANEL (Scrollable + Bottom Fixed)
# =========================
right_panel = tk.Frame(main_container, bg=theme.BACKGROUND_SECOND)
right_panel.grid(row=0, column=1, sticky="nsew", padx=20, pady=0)

# Chia 2 hàng
right_panel.rowconfigure(0, weight=1)  # scroll/content
right_panel.rowconfigure(1, weight=0)  # progress
right_panel.rowconfigure(2, weight=0)  # bottom_bar
right_panel.columnconfigure(0, weight=1)

if not ok:
    root.after(0, lambda: messagebox.showerror("Thông báo", msg))
    sys.exit()

# =========================
# Scrollable Area
# =========================
scroll_area = tk.Frame(right_panel, bg=theme.BACKGROUND_SECOND)
scroll_area.grid(row=0, column=0, sticky="nsew", pady=0)
overlay = OverlayManager(root, scroll_area)
right_canvas = tk.Canvas(
    scroll_area,
    bg=theme.BACKGROUND_SECOND,
    highlightthickness=0
)
right_canvas.pack(side="left", fill="both", expand=True)

right_scrollbar = tk.Scrollbar(
    scroll_area,
    orient="vertical",
    command=right_canvas.yview
)
right_scrollbar.pack(side="right", fill="y")

right_canvas.configure(yscrollcommand=right_scrollbar.set)

right_content = tk.Frame(right_canvas, bg=theme.BACKGROUND_SECOND)

canvas_window = right_canvas.create_window(
    (0, 0),
    window=right_content,
    anchor="nw"
)

def resize_content(event):
    right_canvas.itemconfig(canvas_window, width=event.width)

right_canvas.bind("<Configure>", resize_content)

def update_scroll_region(event):
    right_canvas.configure(scrollregion=right_canvas.bbox("all"))

right_content.bind("<Configure>", update_scroll_region)

def _on_mousewheel(event):
    right_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

def _on_mousewheel(event):
    right_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


def _bind_mousewheel(event):
    widget = event.widget
    if str(widget).startswith(str(right_panel)):
        right_canvas.bind_all("<MouseWheel>", _on_mousewheel)


def _unbind_mousewheel(event):
    right_canvas.unbind_all("<MouseWheel>")


right_panel.bind("<Enter>", _bind_mousewheel)
right_panel.bind("<Leave>", _unbind_mousewheel)
# =========================
# Thanh tiến trình
# =========================
# Frame chứa progress (ẩn mặc định)
progress_frame = tk.Frame(right_panel, bg=theme.BACKGROUND_SECOND)

progress_var = tk.DoubleVar()

progress_bar = ttk.Progressbar(
    progress_frame,
    variable=progress_var,
    maximum=100
)
progress_bar.pack(fill="x", padx=20, pady=(5, 0))

progress_label = tk.Label(
    progress_frame,
    text="0%",
    font=("Arial", 10),
    bg=theme.BACKGROUND_SECOND
)
progress_label.pack(pady=(0, 5))


def show_progress():
    root.after(0, lambda: progress_frame.grid(
        row=1,
        column=0,
        sticky="ew"
    ))

def hide_progress():
    root.after(0, lambda: progress_frame.grid_forget())

def update_progress(percent, current, total):
    def _update():
        progress_var.set(percent)
        progress_label.config(text=f"{current}/{total}  ({percent:.1f}%)")
    root.after(0, _update)
# =========================
# Bottom Fixed Buttons
# =========================
bottom_bar = tk.Frame(right_panel, bg=theme.BACKGROUND_THIRD, height=70)
bottom_bar.grid(row=2, column=0, sticky="ew")
bottom_bar.grid_propagate(False)

bottom_bar.columnconfigure((0,1), weight=1)

# ======================================================
# COLLECT DATA
# ======================================================

def load_phone_numbers_from_excel(file_path):
    df = pd.read_csv(file_path, dtype=str)

    phones_email = df[["id","phone", "email"]].dropna().astype(str).to_dict("records")

    return phones_email


phones_email = []
objects = []
current_index = 0
total_tasks = 0

p = None
context = None
page_zalo = None
page_yandex = None
page_crm = None
def start_send():

    global phones_email, objects, current_index, total_tasks
    global p, context, page_zalo, page_yandex, page_crm

    stop_event.clear()

    objects = collect_data()

    profiles = left_data["profiles"]
    excel_file = left_data["excel_file"][0]

    phones_email = load_phone_numbers_from_excel(excel_file)

    current_index = 0
    total_tasks = len(phones_email)

    profile = profiles[0]
    user_data_dir = os.path.join(PROFILES_DIR, profile)

    # 🔥 MỞ BROWSER 1 LẦN
    p, context, page_zalo = get_browser_and_page_zalo(
        user_data_dir=user_data_dir,
        headless=not browser_toggle.get()
    )
    page_yandex = context.new_page()
    page_crm = context.new_page()

    show_progress()

    process_phone()
def process_phone():

    global current_index

    if current_index >= total_tasks:
        finish_send()
        return

    phone_email = phones_email[current_index]

    phone = phone_email["phone"]
    email = phone_email["email"]
    id_NN = phone_email["id"]

    overlay.update(f"📨 Đang gửi {phone}")

    try:

        obj = objects[0]

        result = send_zalo_one(
            page_zalo,
            phone=phone,
            photos=obj["photos"],
            body=obj["content"],
            link_youtube=obj["youtube_link"],
        )

        send_yandex(
            page_yandex,
            email=email,
            body=obj["content"],
            subject=obj["title"],
            files_path=obj["files"],
            photos_path=obj["photos"],
        )
        set_task(
            page_crm,
            id_main=obj["customer_id"],
            id_task=id_NN,
            name= "Khách hàng",
            rank_text=obj["rank_text"],
            rank_type= 2,
            time_delta= 2,
            comment= None,
            # profile_dir=user_data_dir,
            # headless_mode=not browser_toggle.get()
        )
        set_task(
            page_crm,
            id_main=id_NN,
            id_task=obj["customer_id"],
            name= "Khách hàng",
            rank_text= "thường",
            rank_type= 2,
            time_delta= 2,
            comment= None,
            # profile_dir=user_data_dir,
            # headless_mode=not browser_toggle.get()
        )

    except Exception as e:
        print("Lỗi:", e)

    current_index += 1

    percent = (current_index / total_tasks) * 100
    update_progress(percent, current_index, total_tasks)

    delay = random.randint(1,3)

    overlay.countdown(delay, "Đổi phone")

    root.after(delay * 1000, process_phone)
def finish_send():

    global p, context

    hide_progress()
    overlay.stop()

    try:
        context.close()
        p.stop()
    except:
        pass

    messagebox.showinfo("Hoàn tất", "Gửi xong")

def open_selected_profiles_login():
    collect_data()
    profiles = left_data["profiles"]

    if not profiles:
        root.after(0, lambda: messagebox.showwarning("Lỗi", "Chưa chọn profile"))
        return

    for profile in profiles:
        profile_path = os.path.join(PROFILES_DIR, profile)

        threading.Thread(
            target=sigh_in,
            args=(profile_path,),
            daemon=True
        ).start()

# Chia đều 4 cột
for i in range(4):
    bottom_bar.columnconfigure(i, weight=1)

# Chia đều 3 cột
for i in range(3):
    bottom_bar.columnconfigure(i, weight=1)

bottom_bar.rowconfigure(0, weight=1)

def start_send_thread():
    global is_running

    if is_running:
        return

    is_running = True
    set_stop_mode()
    stop_event.clear()

    threading.Thread(
        target=send_zalo_wrapper,
        daemon=True
    ).start()


def stop_sending():
    stop_event.set()

def set_send_mode():
    global is_running
    is_running = False

    zalo_btn.update_button(
        text="Gửi hàng loạt",
        bg=theme.PRIMARY,
        hover=theme.PRIMARY_HOVER,
        command=start_send#start_send_thread
    )
def set_stop_mode():
    global is_running
    is_running = True

    zalo_btn.update_button(
        text="DỪNG GỬI",
        bg=theme.DANGER,
        hover=theme.DANGER_HOVER,
        command=stop_sending
    )



# ==============================
# Nút Đăng nhập
# ==============================
login_btn = RoundedButton(
    bottom_bar,
    text="Đăng nhập",
    fixed_width=180,
    fixed_height=40,
    command=open_selected_profiles_login
)
login_btn.grid(row=0, column=0, pady=15, padx=20)

# ==============================
# Nút Gửi hàng loạt
# ==============================
zalo_btn = RoundedButton(
    bottom_bar,
    text="Gửi hàng loạt",
    fixed_width=180,
    fixed_height=40,
    command=start_send#start_send_thread
)
zalo_btn.grid(row=0, column=2, pady=15, padx=20)

# ==============================
# Nút Dừng gửi
# ==============================
# def open_filter_app():
#     root.destroy()  # đóng main
#     run_filter()
# stop_btn = RoundedButton(
#     bottom_bar,
#     text="Lọc dữ liệu",
#     fixed_width=180,
#     fixed_height=40,
#     bg=theme.PRIMARY,
#     hover_color=theme.PRIMARY_HOVER,
#     command=open_filter_app
# )
# stop_btn.grid(row=0, column=1, pady=15, padx=20)
# ===============================================================
# RIGHT CONTENT
# ===============================================================

# ===============================
# KHỐI: NÚT THÊM ĐỐI TƯỢNG
# ===============================

object_blocks = []

block_container = tk.Frame(right_content, bg=theme.BACKGROUND_SECOND)
block_container.pack(fill="both", expand=True)

def add_object_block():

    block_frame = tk.Frame(
        block_container,
        bg=theme.BACKGROUND_SECOND,
        bd=1,
        relief="solid"
    )
    block_frame.pack(fill="x", padx=20, pady=15)

    image_entries = []

    # =========================
    # Customer ID Input
    # =========================

    # customer_label = tk.Label(
    #     block_frame,
    #     text="Mã Khách hàng của đối tượng (VD: KH1234):",
    #     font=theme.FONT_NORMAL,
    #     bg=theme.BACKGROUND_SECOND
    # )
    # customer_label.pack(anchor="nw", pady=(10,5), padx=20)

    # customer_entry = tk.Entry(
    #     block_frame,
    #     font=theme.FONT_NORMAL
    # )
    # customer_entry.pack(fill="x", padx=20, pady=(0,15))

    customer_row = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    customer_row.pack(fill="x", padx=20, pady=(10,15))

    # label
    customer_label = tk.Label(
        customer_row,
        text="Mã Khách hàng đối tượng:",
        font=theme.FONT_NORMAL,
        bg=theme.BACKGROUND_SECOND
    )
    customer_label.pack(side="left")

    # entry mã KH
    customer_entry = tk.Entry(
        customer_row,
        font=theme.FONT_NORMAL,
        width=20
    )
    customer_entry.pack(side="left", padx=(10,20))

    # label rank
    rank_label = tk.Label(
        customer_row,
        text="Cấp bậc:",
        font=theme.FONT_NORMAL,
        bg=theme.BACKGROUND_SECOND
    )
    rank_label.pack(side="left")

    # combobox rank
    rank_values = ["kim cương", "vàng", "bạc", "đồng", "thường", "test"]

    rank_combo = ttk.Combobox(
        customer_row,
        values=rank_values,
        state="readonly",
        width=12
    )
    rank_combo.set("thường")
    rank_combo.pack(side="left", padx=10)

    # =========================
    # Title Input
    # =========================

    title_label = tk.Label(
        block_frame,
        text="Tiêu đề:",
        font=theme.FONT_NORMAL,
        bg=theme.BACKGROUND_SECOND
    )
    title_label.pack(anchor="nw", pady=(0,5), padx=20)

    title_entry = tk.Entry(
        block_frame,
        font=theme.FONT_NORMAL
    )
    title_entry.pack(fill="x", padx=20, pady=(0, 15))

    # =========================
    # Dynamic Image Path Fields
    # =========================

    image_container = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    image_container.pack(fill="x", pady=10)

    def add_image_field():
        index = len(image_entries) + 1

        row_frame = tk.Frame(image_container, bg=theme.BACKGROUND_SECOND)
        row_frame.pack(fill="x", pady=5)

        label = tk.Label(
            row_frame,
            text=f"Ảnh {index}:",
            font=theme.FONT_NORMAL,
            bg=theme.BACKGROUND_SECOND,
            width=8,
            anchor="w"
        )
        label.pack(side="left",padx=20)

        entry = tk.Entry(
            row_frame,
            font=theme.FONT_NORMAL
        )
        entry.pack(side="left", fill="x", expand=True, padx=20)

        def browse_file(e=entry):
            file_path = filedialog.askopenfilename(
                filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif")]
            )
            if file_path:
                e.delete(0, tk.END)
                e.insert(0, file_path)

        browse_btn = tk.Button(
            row_frame, text="Browse", command=browse_file
        )
        browse_btn.pack(side="right",padx= 20)

        image_entries.append((row_frame, entry))

    def remove_image_field():
        if image_entries:
            row_frame, entry = image_entries.pop()
            row_frame.destroy()

    # =========================
    # Control Buttons
    # =========================

    button_row = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    button_row.pack(fill="x", pady=5)

    add_btn = RoundedButton(
        button_row,
        text="➕ Thêm ảnh",
        fixed_width=140,
        fixed_height=35,
        command=add_image_field
    )
    add_btn.pack(side="left", padx=20)

    remove_btn = RoundedButton(
        button_row,
        text="➖ Bớt ảnh",
        fixed_width=140,
        fixed_height=35,
        bg = theme.DANGER,
        hover_color= theme.DANGER_HOVER,
        command=remove_image_field
    )
    remove_btn.pack(side="left", padx=20)
    # =========================
    # Attachment Files Section
    # =========================

    file_entries = []

    file_container = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    file_container.pack(fill="x", pady=10)

    def add_file_field():
        index = len(file_entries) + 1

        row_frame = tk.Frame(file_container, bg=theme.BACKGROUND_SECOND)
        row_frame.pack(fill="x", pady=5)

        label = tk.Label(
            row_frame,
            text=f"File {index}:",
            font=theme.FONT_NORMAL,
            bg=theme.BACKGROUND_SECOND,
            width=8,
            anchor="w"
        )
        label.pack(side="left",padx=20)

        entry = tk.Entry(
            row_frame,
            font=theme.FONT_NORMAL
        )
        entry.pack(side="left", fill="x", expand=True, padx=20)

        def browse_file(e=entry):
            file_path = filedialog.askopenfilename(
                filetypes=[("All Files", "*.*")]
            )
            if file_path:
                e.delete(0, tk.END)
                e.insert(0, file_path)

        browse_btn = tk.Button(
            row_frame,
            text="Browse",
            command=browse_file
        )
        browse_btn.pack(side="right",padx= 20)

        file_entries.append((row_frame, entry))

    def remove_file_field():
        if file_entries:
            row_frame, entry = file_entries.pop()
            row_frame.destroy()
    file_button_row = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    file_button_row.pack(fill="x", pady=5)

    add_file_btn = RoundedButton(
        file_button_row,
        text="➕ Thêm file",
        fixed_width=140,
        fixed_height=35,
        command=add_file_field
    )
    add_file_btn.pack(side="left", padx=20)

    remove_file_btn = RoundedButton(
        file_button_row,
        text="➖ Bớt file",
        fixed_width=140,
        fixed_height=35,
        bg = theme.DANGER,
        hover_color= theme.DANGER_HOVER,
        command=remove_file_field
    )
    remove_file_btn.pack(side="left", padx=20)
    # =========================
    # Content
    # =========================

    input_label = tk.Label(
        block_frame,
        text="Nhập nội dung:",
        font=theme.FONT_NORMAL,
        bg=theme.BACKGROUND_SECOND
    )
    input_label.pack(anchor="w", padx=20, pady=(10, 5))

    text_frame = tk.Frame(block_frame, bg=theme.BACKGROUND_SECOND)
    text_frame.pack(fill="both", expand=False)

    scrollbar_text = tk.Scrollbar(text_frame)
    scrollbar_text.pack(side=tk.RIGHT, fill=tk.Y)

    content_text = tk.Text(
        text_frame,
        height=10,
        font=theme.FONT_NORMAL,
        wrap="word",
        yscrollcommand=scrollbar_text.set
    )
    content_text.pack(side=tk.LEFT, fill="both", expand=True, padx=20, pady=10)
    scrollbar_text.config(command=content_text.yview)
    # =========================
    # Youtube Link Input
    # =========================

    youtube_label = tk.Label(
        block_frame,
        text="Link Youtube:",
        font=theme.FONT_NORMAL,
        bg=theme.BACKGROUND_SECOND
    )
    youtube_label.pack(anchor="nw", pady=(0,5), padx=20)

    youtube_entry = tk.Entry(
        block_frame,
        font=theme.FONT_NORMAL
    )
    youtube_entry.pack(fill="x", padx=20, pady=(0, 15))
    # =========================
    # Delete Block Button
    # =========================

    def delete_block():
        block_frame.destroy()
        object_blocks.remove(block_data)

    delete_btn = RoundedButton(
        block_frame,
        text="❌ Xóa đối tượng",
        fixed_width=200,
        fixed_height=35,
        bg = theme.DANGER,
        hover_color= theme.DANGER_HOVER,
        command=delete_block
    )
    delete_btn.pack(pady=10)

    # =========================
    # SAVE STRUCTURE
    # =========================

    block_data = {
        "customer_entry": customer_entry,
        "rank_combo": rank_combo,
        "title_entry": title_entry,
        "youtube_entry": youtube_entry,   # ✅ thêm dòng này
        "image_entries": image_entries,
        "image_container": image_container,
        "file_entries": file_entries,
        "content_text": content_text
    }

    object_blocks.append(block_data)
    # Cập nhật layout trước khi scroll
    right_content.update_idletasks()

    # Scroll xuống block mới
    right_canvas.yview_moveto(1.0)


# ===============================
# KHỐI: NÚT THÊM FILE ĐỐI TƯỢNG 
# ===============================

def create_block_with_data(data_row):

    add_object_block()
    block = object_blocks[-1]

    # ===== Fill dữ liệu cơ bản =====
    block["customer_entry"].insert(0, data_row.get("customer_id", ""))
    block["title_entry"].insert(0, data_row.get("title", ""))
    block["youtube_entry"].insert(0, data_row.get("youtube_link", ""))
    block["content_text"].insert("1.0", data_row.get("content", ""))

    # ===== Thêm ảnh nếu có =====
    image_container = block["image_container"]  # ✅ an toàn

    for key, value in data_row.items():
        if key.lower().startswith("photo") and value.strip():

            row_frame = tk.Frame(image_container, bg=theme.BACKGROUND_SECOND)
            row_frame.pack(fill="x", pady=5)

            label = tk.Label(
                row_frame,
                text="Ảnh:",
                font=theme.FONT_NORMAL,
                bg=theme.BACKGROUND_SECOND,
                width=8,
                anchor="w"
            )
            label.pack(side="left", padx=20)

            entry = tk.Entry(row_frame, font=theme.FONT_NORMAL)
            entry.pack(side="left", fill="x", expand=True, padx=20)
            entry.insert(0, value)

            tk.Button(
                row_frame,
                text="Browse",
                command=lambda e=entry: None
            ).pack(side="right")

            block["image_entries"].append((row_frame, entry))

def create_block_with_data(data_row):

    add_object_block()
    block = object_blocks[-1]

    # ===== Fill dữ liệu cơ bản =====
    block["customer_entry"].insert(
        0, str(data_row.get("customer_id", "")).strip()
    )
    block["title_entry"].insert(
        0, str(data_row.get("title", "")).strip()
    )
    block["youtube_entry"].insert(
        0, str(data_row.get("youtube_link", "")).strip()
    )
    block["content_text"].insert(
        "1.0", str(data_row.get("content", "")).strip()
    )

    image_container = block["image_container"]

    # =====================================================
    # 🔥 TRƯỜNG HỢP 1: IMPORT TỪ FOLDER (photos = list)
    # =====================================================
    if "photos" in data_row and isinstance(data_row["photos"], list):

        for value in data_row["photos"]:
            if not value:
                continue

            row_frame = tk.Frame(image_container, bg=theme.BACKGROUND_SECOND)
            row_frame.pack(fill="x", pady=5)

            label = tk.Label(
                row_frame,
                text="Ảnh:",
                font=theme.FONT_NORMAL,
                bg=theme.BACKGROUND_SECOND,
                width=8,
                anchor="w"
            )
            label.pack(side="left", padx=20)

            entry = tk.Entry(row_frame, font=theme.FONT_NORMAL)
            entry.pack(side="left", fill="x", expand=True, padx=20)
            entry.insert(0, value)

            tk.Button(
                row_frame,
                text="Browse",
                command=lambda e=entry: None
            ).pack(side="right")

            block["image_entries"].append((row_frame, entry))

    # =====================================================
    # 🔥 TRƯỜNG HỢP 2: IMPORT TỪ CSV (photo1, photo2…)
    # =====================================================
    else:
        for key, value in data_row.items():

            if key.lower().startswith("photo"):
                value = str(value).strip()
                if not value:
                    continue

                row_frame = tk.Frame(image_container, bg=theme.BACKGROUND_SECOND)
                row_frame.pack(fill="x", pady=5)

                label = tk.Label(
                    row_frame,
                    text="Ảnh:",
                    font=theme.FONT_NORMAL,
                    bg=theme.BACKGROUND_SECOND,
                    width=8,
                    anchor="w"
                )
                label.pack(side="left", padx=20)

                entry = tk.Entry(row_frame, font=theme.FONT_NORMAL)
                entry.pack(side="left", fill="x", expand=True, padx=20)
                entry.insert(0, value)

                tk.Button(
                    row_frame,
                    text="Browse",
                    command=lambda e=entry: None
                ).pack(side="right")

                block["image_entries"].append((row_frame, entry))

def import_objects_from_folder():

    folder_path = filedialog.askdirectory(
        title="Chọn thư mục ds_dt...",
        initialdir=CUSTOMER_FOLDER
    )

    if not folder_path:
        return

    try:
        # ===== XÓA BLOCK CŨ =====
        for block in object_blocks[:]:
            block["customer_entry"].master.destroy()
        object_blocks.clear()

        # ===== LẤY DANH SÁCH object_x =====
        object_folders = sorted([
            f for f in os.listdir(folder_path)
            if os.path.isdir(os.path.join(folder_path, f))
        ])

        for obj_name in object_folders:

            obj_path = os.path.join(folder_path, obj_name)

            def read_txt(filename):
                file_path = os.path.join(obj_path, filename)
                if os.path.exists(file_path):
                    with open(file_path, "r", encoding="utf-8") as f:
                        return f.read().strip()
                return ""

            # ===== ĐỌC FILE TEXT =====
            data = {
                "customer_id": read_txt("customer_id.txt"),
                "title": read_txt("title.txt"),
                "content": read_txt("contents.txt"),
                "youtube_link": read_txt("link_youtube.txt"),
                "photos": []
            }

            # ===== ĐỌC ẢNH =====
            images_folder = os.path.join(obj_path, "images")
            if os.path.exists(images_folder):
                image_files = sorted(os.listdir(images_folder))
                for img in image_files:
                    data["photos"].append(
                        os.path.join(images_folder, img)
                    )

            # ===== TẠO BLOCK =====
            create_block_with_data(data)

        print(f"✅ Đã import {len(object_folders)} đối tượng từ folder")

    except Exception as e:
        root.after(0, lambda: messagebox.showwarning(
            "Lỗi import",
            f"❌ Không đọc được folder:\n{e}"
        ))
# ===============================
# KHỐI: NÚT TẠO FILE ĐỐI TƯỢNG 
# ===============================


def create_sample_excel():

    folder_path = CUSTOMER_FOLDER

    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    now = datetime.now().strftime("%d%m%Y%H%M%S")
    file_name = f"ds_doi_tuong{now}.csv"
    file_path = os.path.join(folder_path, file_name)

    headers = [
        "customer_id",
        "title",
        "photo1",
        "photo2",
        "photo3",
        "photo4",
        "photo5",
        "content",
        "youtube_link"
    ]

    with open(file_path, mode="w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(headers)

    # 🔥 MỞ BẰNG MODERN CSV
    if MODERN_CSV_PATH:
        subprocess.Popen([str(MODERN_CSV_PATH), file_path])
    else:
        root.after(0, lambda: messagebox.showerror(
            "Không tìm thấy Modern CSV",
            "Không tìm thấy Modern CSV trong Program Files."
        ))
        return

    root.after(0, lambda: messagebox.showinfo(
        "Thành công",
        f"Đã tạo và mở file:\n{file_name}"
    ))
# =========================
# KHỐI NÚT XUẤT FILE
# =========================

def export_objects_to_folder():
    collect_data()

    if not object_blocks:
        root.after(0, lambda: messagebox.showwarning("Thông báo", "Chưa có đối tượng nào để xuất!"))
        return

    # ===== TẠO FOLDER CHA =====
    timestamp = datetime.now().strftime("%d%m%Y_%H%M%S")
    root_folder = os.path.join(CUSTOMER_FOLDER, f"ds_dt{timestamp}")

    os.makedirs(root_folder, exist_ok=True)

    try:
        for index, block in enumerate(object_blocks, start=1):

            object_folder = os.path.join(root_folder, f"object_{index}")
            images_folder = os.path.join(object_folder, "images")
            files_folder = os.path.join(object_folder, "files")

            os.makedirs(images_folder, exist_ok=True)
            os.makedirs(files_folder, exist_ok=True)

            # ===== LẤY DỮ LIỆU =====
            customer_id = block["customer_entry"].get().strip()
            rank_text = block["rank_combo"].get().strip()
            title = block["title_entry"].get().strip()
            youtube_link = block["youtube_entry"].get().strip()
            content = block["content_text"].get("1.0", tk.END).strip()

            # ===== GHI FILE TEXT =====
            def write_txt(filename, data):
                with open(os.path.join(object_folder, filename),
                          "w", encoding="utf-8") as f:
                    f.write(data)

            write_txt("customer_id.txt", customer_id)
            write_txt("title.txt", title)
            write_txt("contents.txt", content)
            write_txt("link_youtube.txt", youtube_link)

            # ===== COPY ẢNH =====
            for i, (_, entry) in enumerate(block["image_entries"], start=1):
                path = entry.get().strip()
                if path and os.path.exists(path):
                    ext = os.path.splitext(path)[1]
                    new_name = f"image_{i}{ext}"
                    shutil.copy(path, os.path.join(images_folder, new_name))

            # ===== COPY FILE ĐÍNH KÈM (nếu có block["file_entries"]) =====
            if "file_entries" in block:
                for i, (_, entry) in enumerate(block["file_entries"], start=1):
                    path = entry.get().strip()
                    if path and os.path.exists(path):
                        ext = os.path.splitext(path)[1]
                        new_name = f"file_{i}{ext}"
                        shutil.copy(path, os.path.join(files_folder, new_name))

        root.after(0, lambda:messagebox.showinfo("Thành công", "Xuất thư mục thành công!"))
    except Exception as e:
        root.after(0, lambda: messagebox.showerror("Lỗi", f"Lỗi xuất dữ liệu:\n{e}"))
# =========================
# ROW CHỨA 4 NÚT
# =========================
button_row_top = tk.Frame(right_content, bg=theme.BACKGROUND_SECOND)
button_row_top.pack(pady=20)

add_object_btn = RoundedButton(
    button_row_top,
    text="➕ Thêm đối tượng",
    fixed_width=200,
    fixed_height=40,
    command=add_object_block
)
add_object_btn.pack(side="left", padx=10)

import_btn = RoundedButton(
    button_row_top,
    text="Mở file đối tượng",
    fixed_width=200,
    fixed_height=40,
    command=import_objects_from_folder
)
import_btn.pack(side="left", padx=10)

create_file_btn = RoundedButton(
    button_row_top,
    text="Tạo danh sách ĐT",
    fixed_width=180,
    fixed_height=40,
    command=create_sample_excel
)
create_file_btn.pack(side="left", padx=10)

export_btn = RoundedButton(
    button_row_top,
    text="Lưu file",
    fixed_width=180,
    fixed_height=40,
    command=export_objects_to_folder
)
export_btn.pack(side="left", padx=10)

# ======================================================
# LEFT CONTENT (STACK LAYOUT)
# ======================================================

left_container = tk.Frame(left_panel, bg=theme.BACKGROUND)
left_container.grid(row=0, column=0, sticky="n", pady=20)



# ======================================================
# PROFILE SECTION
# ======================================================

profiles_visible = False

profile_section = tk.Frame(left_container, bg=theme.BACKGROUND)
profile_section.pack(fill="x", pady=5)

btn_text = tk.StringVar(value="Mở danh sách Profile")

def toggle_profiles():
    global profiles_visible

    if not profiles_visible:
        profile_dropdown.pack(fill="x", pady=5)
        load_profiles()
        btn_text.set("Ẩn danh sách Profile")
        profiles_visible = True
    else:
        profile_dropdown.pack_forget()
        btn_text.set("Mở danh sách Profile")
        profiles_visible = False


profile_btn = RoundedButton(
    profile_section,
    text=btn_text.get(),
    fixed_width=300,
    fixed_height=45,
    command=toggle_profiles
)
profile_btn.pack()

def update_button_text(*args):
    profile_btn.text = btn_text.get()
    profile_btn._draw()

btn_text.trace_add("write", update_button_text)

# ---------- Dropdown ----------
profile_dropdown = tk.Frame(profile_section, bg=theme.BACKGROUND_SECOND)

listbox_container = tk.Frame(profile_dropdown, bg=theme.BACKGROUND_SECOND)
listbox_container.pack(fill="both", expand=True)

scrollbar = tk.Scrollbar(listbox_container)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(
    listbox_container,
    height=4,
    selectmode=tk.MULTIPLE,
    yscrollcommand=scrollbar.set,
    font=theme.FONT_NORMAL
)
listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.config(command=listbox.yview)
listbox.bind("<<ListboxSelect>>", on_select)

add_profile_btn = RoundedButton(
    profile_dropdown,
    text="➕ Thêm tài khoản",
    fixed_width=250,
    fixed_height=35,
    # fg= theme.TEXT_DARK,
    bg= theme.SECONDARY,
    hover_color=theme.SECONDARY_HOVER,
    command=lambda: [
        creat_profile_app(root),
        load_profiles()
    ]
)
add_profile_btn.pack(pady=5, padx=25)


# ======================================================
# PHONE DATA SECTION
# ======================================================

excel_visible = False
selected_excel_file = None

excel_section = tk.Frame(left_container, bg=theme.BACKGROUND)
excel_section.pack(fill="x", pady=5)

def toggle_excel_section():
    global excel_visible

    if excel_visible:
        excel_dropdown.pack_forget()
        excel_visible = False
    else:
        excel_dropdown.pack(fill="x", pady=5)
        load_excel_files()
        excel_visible = True

excel_btn = RoundedButton(
    excel_section,
    text="Chọn file excel NN",
    fixed_width=300,
    fixed_height=45,
    command=toggle_excel_section
)
excel_btn.pack()

excel_dropdown = tk.Frame(excel_section, bg=theme.BACKGROUND_SECOND)

excel_listbox_container = tk.Frame(excel_dropdown, bg=theme.BACKGROUND_SECOND)
excel_listbox_container.pack(fill="both", expand=True)

excel_scrollbar = tk.Scrollbar(excel_listbox_container)
excel_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

excel_listbox = tk.Listbox(
    excel_listbox_container,
    height=4,
    font=theme.FONT_NORMAL,
    yscrollcommand=excel_scrollbar.set,
    exportselection=False   # 🔥 QUAN TRỌNG
)
excel_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
excel_scrollbar.config(command=excel_listbox.yview)

def on_excel_select(event):
    global selected_excel_file

    selection = excel_listbox.curselection()
    if selection:
        filename = excel_listbox.get(selection[0])
        full_path = os.path.join(DATA_DIR, filename)

        selected_excel_file = full_path
        selected_file_var.set(full_path)

excel_listbox.bind("<<ListboxSelect>>", on_excel_select)

def load_excel_files():
    excel_listbox.delete(0, tk.END)

    if os.path.exists(DATA_DIR):
        files = [
            f for f in os.listdir(DATA_DIR)
            if os.path.isfile(os.path.join(DATA_DIR, f))
        ]
    else:
        files = []

    for file in files:
        excel_listbox.insert(tk.END, file)


def choose_excel_file():
    global selected_excel_file

    file_path = filedialog.askopenfilename(
        title="Chọn file",
        initialdir= DATA_DIR,
        filetypes=[("All files", "*.*")]
    )

    if file_path:
        selected_excel_file = file_path
        selected_file_var.set(file_path)

# Biến lưu path
selected_file_var = tk.StringVar()

# Entry hiển thị file path
selected_file_entry = tk.Entry(
    excel_dropdown,
    textvariable=selected_file_var,
    font=theme.FONT_NORMAL
)

selected_file_entry.pack(fill="x", padx=20, pady=(5, 5))


choose_btn = RoundedButton(
    excel_dropdown,
    text="Chọn file",
    fixed_width=250,
    fixed_height=35,
    # fg= theme.TEXT_DARK,
    bg= theme.SECONDARY,
    hover_color=theme.SECONDARY_HOVER,
    command=choose_excel_file
)
choose_btn.pack(pady=5, padx=25)

# ======================================================
# ZALO DELAY SECTION
# ======================================================

delay_visible = False

delay_section = tk.Frame(left_container, bg=theme.BACKGROUND)
delay_section.pack(fill="x", pady=5)

def toggle_delay_section():
    global delay_visible

    if delay_visible:
        delay_dropdown.pack_forget()
        delay_visible = False
    else:
        delay_dropdown.pack(fill="x", pady=5)
        delay_visible = True


delay_btn = RoundedButton(
    delay_section,
    text="Chỉnh thời gian chờ",
    fixed_width=300,
    fixed_height=45,
    command=toggle_delay_section
)
delay_btn.pack()


delay_dropdown = tk.Frame(delay_section, bg=theme.BACKGROUND_SECOND)

# ===== SINGLE ROW DELAY =====
delay_dropdown.grid_columnconfigure(0, weight=0)
delay_dropdown.grid_columnconfigure(1, weight=0)
delay_dropdown.grid_columnconfigure(2, weight=0)
delay_dropdown.grid_columnconfigure(3, weight=0)

tk.Label(
    delay_dropdown,
    text="Delay (s):",
    bg=theme.BACKGROUND_SECOND,
    font=theme.FONT_NORMAL
).grid(row=0, column=0, sticky="w", padx=10, pady=10)

delay_min_entry = tk.Entry(
    delay_dropdown,
    font=theme.FONT_NORMAL,
    width=8
)
delay_min_entry.grid(row=0, column=1, padx=(5, 3), pady=10)
delay_min_entry.insert(0, "1")

tk.Label(
    delay_dropdown,
    text="-",
    bg=theme.BACKGROUND_SECOND,
    font=theme.FONT_NORMAL
).grid(row=0, column=2, padx=3)

delay_max_entry = tk.Entry(
    delay_dropdown,
    font=theme.FONT_NORMAL,
    width=8
)
delay_max_entry.grid(row=0, column=3, padx=(3, 10), pady=10)
delay_max_entry.insert(0, "2")
def collect_data():
    global left_data

    # =========================
    # LEFT DATA (profiles + excel)
    # =========================
    left_data["profiles"] = list(selected_profiles)

    if selected_excel_file:
        left_data["excel_file"] = [selected_excel_file]
    else:
        left_data["excel_file"] = []

    # =========================
    # RIGHT DATA (object blocks)
    # =========================
    all_objects = []

    for block in object_blocks:

        customer_id = block["customer_entry"].get().strip()
        rank_text = block["rank_combo"].get().strip()
        title = block["title_entry"].get().strip()
        youtube_link = block["youtube_entry"].get().strip()

        photos = []
        for row_frame, entry in block["image_entries"]:
            value = entry.get().strip()
            if value:
                photos.append(value)
        files = []
        for row_frame, entry in block.get("file_entries", []):
            value = entry.get().strip()
            if value:
                files.append(value)

        content = block["content_text"].get("1.0", tk.END).strip()

        all_objects.append({
            "customer_id": customer_id,
            "rank_text": rank_text,
            "title": title,
            "youtube_link": youtube_link,   # ✅ thêm dòng này
            "photos": photos,
            "files": files,
            "content": content
        })

    print("LEFT DATA:", left_data)
    print("ALL OBJECTS:", all_objects)

    return all_objects
# ======================================================
# BROWSER MODE CARD
# ======================================================

browser_wrapper = tk.Frame(left_container, bg=theme.BACKGROUND)
browser_wrapper.pack(pady=10)

browser_card = RoundedCard(
    browser_wrapper,
    width=300,
    height=45,
    bg_color=theme.PRIMARY,
)
browser_card.pack()

content_frame = tk.Frame(browser_card, bg=theme.PRIMARY)
content_frame.place(relx=0.5, rely=0.5, anchor="center")

tk.Label(
    content_frame,
    text="Xem chạy:",
    font=theme.FONT_NORMAL,
    bg=theme.PRIMARY,
    fg=theme.TEXT_LIGHT
).pack(side="left", padx=(10,100))


def on_browser_toggle(value):
    print(f"\nTrạng thái mới:{value}\n")

browser_toggle = ToggleSwitch(
    content_frame,
    initial=True,
    bg_off= theme.BACKGROUND_SECOND,
    bg_on= theme.BACKGROUND,
    command = on_browser_toggle   
)
browser_toggle.pack(side="right", padx=0)
# ======================================================
root.mainloop()

# python -m PyInstaller main.spec --distpath "D:\MindX\GUI_HANG_LOAT_\dist" --workpath "D:\MindX\GUI_HANG_LOAT_\build"