# -*- coding: utf-8 -*-
from itertools import count
import json
import re
import time
import os
# import sys
import pandas as pd
from playwright.sync_api import sync_playwright
import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import keyboard
from ui import theme
from tkinter import ttk, messagebox
from config.paths import ICON_PATH
LOG_WIDGET = None

def log(msg):
    text = f"[LOG] {msg}"
    print(text)

    if LOG_WIDGET is not None:
        try:
            LOG_WIDGET.insert("end", text + "\n")
            LOG_WIDGET.see("end")   # auto scroll
            LOG_WIDGET.update_idletasks()
        except:
            pass
def start_browser(profile_dir = None):
    log("start_browser() dùng PROFILE cố định")
    log(f"profile = {profile_dir}")

    if not os.path.exists(profile_dir):
        raise ValueError(f"Không tìm thấy profile: {profile_dir}")

    p = sync_playwright().start()

    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=False,
        slow_mo=50,
        channel="chrome"
    )

    page = context.new_page()

    return p, context, page


def yandex_search(page, id):
    url = f"https://mail.yandex.ru/?uid=1130000045108983#/search?request={id}"
    page.goto(url, wait_until="domcontentloaded")
    time.sleep(6)
def sigh_in(profile_dir = None):
    # p, context, page = start_browser(profile_dir)
    # url = f"https://mail.yandex.ru/?uid=1130000045108983#/inbox"
    # page.goto(url, wait_until="domcontentloaded")
    p, context, page1 = start_browser(profile_dir)
    # Tab 1
    page1.goto(
        "https://mail.yandex.ru/?uid=1130000045108983#/inbox",
        wait_until="domcontentloaded"
    )

    # Tab 2
    page2 = context.new_page()
    page2.goto("https://chat.zalo.me/", wait_until="domcontentloaded")

    # Tab 3
    page3 = context.new_page()
    page3.goto("http://lac.lac.io.vn/", wait_until="domcontentloaded")

    keyboard.wait("o+k")
    safe_close(p,context)

def get_emails_sent(page):
    avatars = page.locator('[data-testid="avatar-tooltip_anchor"]')
    count = avatars.count()

    emails = []

    for i in range(count):
        aria = avatars.nth(i).get_attribute("aria-label")
        if aria:
            emails.append(aria)
    return emails

# ===== MAIN =====
def safe_close(p=None, context=None):
    try:
        if context:
            context.close()
    except:
        pass
    try:
        if p:
            p.stop()
    except:
        pass



def check_dup(file_saved_path=None, id=None, profile_dir = None):
    log("check_dup() START")
    log(f"CSV: {file_saved_path}")
    log(f"ID: {id}")
    log(f"Cookie: {profile_dir}")

    p = context = page = None

    try:
        p, context, page = start_browser(profile_dir)


        log("Đọc CSV")
        df = pd.read_csv(str(file_saved_path), dtype=str)
        df = df.drop_duplicates()
        log(f"Số dòng CSV: {len(df)}")

        if 'email' not in df.columns:
            log("CSV không có cột email")
            emails = []
        else:
            emails = df['email'].astype(str).tolist()
            log(f"Số email: {len(emails)}")

        if not emails:
            log("Không có email → thoát")
            return False

        log("Bắt đầu search Yandex")
        yandex_search(page, id)

        wrapper = page.locator(".index__wrapper--w2exL")
        if wrapper.count() == 0:
            log("Không tìm thấy wrapper")
            return False

        log("Click wrapper")
        wrapper.first.click()

        # scroll
        log("Bắt đầu scroll message")
        count = 0
        check = 0
        max_scroll = 50
        scroll = 1

        for i in range(300):   # ❗ giới hạn cứng
            for _ in range(scroll):
                page.mouse.wheel(0, 1000)
                time.sleep(0.2)

            page.wait_for_timeout(200)

            items = page.locator(".qa-MessagesListItem")
            count_new = items.count()
            print("📩 messages:", count_new)

            if count_new == 0:
                print("❌ Không có message nào → dừng")
                break

            if count_new > count:
                count = count_new
                check = 0
            else:
                check += 1

            if count_new > max_scroll:
                max_scroll = count_new + 50
                scroll += 1
                check = 0

            if check >= 5:
                print("⛔ Không load thêm → break")
                break

        emails_sent = get_emails_sent(page)
        if not emails_sent:
            print("⚠️ Không lấy được email đã gửi")
            return False

        for email in emails:
            if email in emails_sent:
                print(f"⚠️ Trùng email: {email}")
                df = df[df['email'].astype(str) != email]

        df.to_csv(file_saved_path, index=False)
        return True

    except Exception as e:
        print("❌ check_dup error:", e)
        return False
    finally:
        safe_close(p, context)



# ======================
# FILE PICKERS
# ======================
def choose_cookie(var):
    path = filedialog.askopenfilename(
        title="Chọn file cookie",
        filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
    )
    if path:
        var.set(path)


def choose_csv(var):
    path = filedialog.askopenfilename(
        title="Chọn file CSV",
        filetypes=[("CSV files", "*.csv")]
    )
    if path:
        var.set(path)


# ======================
# UI
# ======================

def check_double_app_ui(profile_dir= None, file_saved=None):
    root = tk.Tk()
    root.iconbitmap(ICON_PATH)
    root.title("Kiểm tra mail đã gửi")
    root.geometry("600x280")
    root.resizable(False, False)
    root.configure(bg=theme.BACKGROUND)
    
    style = ttk.Style()
    style.theme_use("default")  # hoặc "clam" nếu muốn dễ chỉnh hơn
    
    style.configure(
        "Custom.TButton",
        fieldbackground=theme.TEXT_LIGHT,   # nền ô nhập
        background=theme.PRIMARY,        # nền nút mũi tên
        foreground="black"
    )

    style.map(
    "Custom.TButton",
    fieldbackground=[("readonly", theme.TEXT_LIGHT)],
    background=[("readonly", theme.BACKGROUND)]
    )

    
    profile_dir = tk.StringVar(value=profile_dir)
    csv_var    = tk.StringVar(value=file_saved)
    id_var     = tk.StringVar(value="KH")

    # result_id = {"value": None}  # để lưu ID trả ra
    result = {
    "continue": False,
    "id": None
    }

    # ===== PROFILE =====
    # tk.Label(root,bg=theme.PRIMARY, text="Profile folder:").grid(row=0, column=0, sticky="w", padx=10, pady=5)
    # tk.Label(
    #     root,
    #     bg=theme.BACKGROUND,
    #     fg=theme.TEXT_DARK,
    #     text="Profile folder:",
    #     width=15,
    #     anchor="w"
    # ).grid(row=0, column=0, sticky="we", padx=10, pady=5)
    # entry_profile = tk.Entry(
    #     root,
    #     textvariable=profile_dir,
    #     width=55,
    #     bg=theme.BACKGROUND_SECOND,
    #     fg=theme.TEXT_DARK,
    #     insertbackground=theme.BACKGROUND,
    #     relief="flat",
    #     highlightthickness=1,
    #     highlightbackground=theme.BACKGROUND,
    #     highlightcolor=theme.BACKGROUND
    # )
    # entry_profile.grid(row=0, column=1, padx=5)
    
    # ttk.Button(
    #     root,
    #     text="Browse",
    #     command=lambda: choose_cookie(profile_dir),
    #     width=18,
    #     style= "Custom.TButton"
        
    # ).grid(row=0, column=2, padx=5)
    
    # # ===== CSV =====
    # # tk.Label(root,bg=theme.PRIMARY, text="File CSV:").grid(row=1, column=0, sticky="w", padx=10, pady=5)
    # tk.Label(
    #     root,
    #     bg=theme.BACKGROUND,
    #     fg=theme.TEXT_DARK,
    #     text="File CSV:",
    #     width=15,
    #     anchor="w"
    # ).grid(row=1, column=0, sticky="we", padx=10, pady=5)
    # entry_csv = tk.Entry(
    #     root,
    #     textvariable=csv_var,
    #     width=55,
    #     bg=theme.BACKGROUND_SECOND,
    #     fg=theme.TEXT_DARK,
    #     insertbackground=theme.BACKGROUND,
    #     relief="flat",
    #     highlightthickness=1,
    #     highlightbackground=theme.BACKGROUND,
    #     highlightcolor=theme.BACKGROUND
    # )

    # entry_csv.grid(row=1, column=1, padx=5)

    # ttk.Button(
    #     root,
    #     text="Browse",
    #     command=lambda: choose_csv(csv_var),
    #     width=18,
    #     style= "Custom.TButton"
    # ).grid(row=1, column=2, padx=5)

    # # ===== ID =====
    # # tk.Label(
    # #     root,
    # #     bg=theme.PRIMARY,
    # #     text="ID cần check:"
    # # ).grid(row=2, column=0, sticky="w", padx=10, pady=5)
    tk.Label(
        root,
        bg=theme.BACKGROUND,
        fg=theme.TEXT_DARK,
        text="Mã Khách hàng DT:",
        width=15,
        anchor="w"
    ).grid(row=2, column=0, sticky="we", padx=10, pady=5)
    entry_id = tk.Entry(
        root,
        textvariable=id_var,
        width=55,
        bg=theme.BACKGROUND_SECOND,
        fg=theme.TEXT_DARK,
        insertbackground=theme.BACKGROUND,
        relief="flat",
        highlightthickness=1,
        highlightbackground=theme.BACKGROUND,
        highlightcolor=theme.BACKGROUND
    )

    entry_id.grid(row=2, column=1, sticky="w", padx=5)
    # =====Thoát=====
    # def on_exit():
    #     root.destroy()
    def on_exit():
        result["continue"] = True
        root.destroy()


    # ===== RUN =====
    def on_run():
        result["id"] = entry_id.get().strip() or None

        ok = check_dup(file_saved_path=csv_var.get(),
            id=result["id"],
            profile_dir = profile_dir.get()
        )

        if ok:
            messagebox.showinfo("Xong", "Đã chạy check_dup", parent=self.root)
        else:
            messagebox.showwarning("Lỗi", "Check không thành công", parent=self.root)

    bottom_frame = tk.Frame(root)
    bottom_frame.configure(bg=theme.BACKGROUND)
    bottom_frame.grid(
        row=99, column=0, columnspan=3,
        sticky="we",
        padx=10, pady=10
    )

    # Cho phép frame giãn ngang
    # root.grid_columnconfigure(0, weight=1)
    # root.grid_columnconfigure(1, weight=1)
    # root.grid_columnconfigure(2, weight=1)
    root.grid_columnconfigure(1, weight=1)


    # ===== LOG BOX =====
    global LOG_WIDGET

    log_box = ScrolledText(
        root,
        height=8,
        width=80,
        state="normal",
        bg=theme.BACKGROUND_SECOND,            # màu nền log
        fg=theme.TEXT_LIGHT,        # màu chữ
        insertbackground="white",   # màu con trỏ nháy
        selectbackground="#555555", # màu khi bôi đen
        relief="flat",              # bỏ viền nổi
        borderwidth=0               # bỏ viền
    )

    log_box.grid(
        row=10, column=0, columnspan=3,
        padx=10, pady=5,
        sticky="we"
    )


    LOG_WIDGET = log_box

    
    tk.Button(
        bottom_frame,
        text="Đăng nhập",
        command=lambda: sigh_in(profile_dir.get()),
        bg= theme.PRIMARY,
        fg= theme.TEXT_LIGHT,
        activebackground=theme.PRIMARY_HOVER,
        font= theme.FONT_SMALL,
        width=18
    ).pack(side="left")
    
    tk.Button(
        bottom_frame,
        text="Tiếp tục >>",
        command=on_exit,
        bg= theme.PRIMARY,
        fg= theme.TEXT_LIGHT,
        activebackground=theme.PRIMARY_HOVER,
        font= theme.FONT_SMALL,
        width=18
    ).pack(side="right", padx=(0, 15))
    
    tk.Button(
        bottom_frame,
        text="▶ Chạy kiểm tra",
        command=on_run,
        bg= theme.PRIMARY,
        fg= theme.TEXT_LIGHT,
        activebackground=theme.PRIMARY_HOVER,
        font= theme.FONT_SMALL,
        width=18
    ).pack(side="right",padx=(0, 10))
    root.mainloop()
    return result
if __name__ == "__main__":
    check_double_app_ui()
