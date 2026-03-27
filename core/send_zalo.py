import os
import time
import random
import csv
import pandas as pd
from tkinter import messagebox
import re
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import os
from config.paths import PROFILES_DIR
# =============================
# CONFIG
# =============================
ZALO_URL    = "https://chat.zalo.me/"


ZALO_BLOCKED_STRANGER_TEXT = (
    "Bạn chưa thể gửi tin nhắn đến người này vì người này chặn không nhận tin nhắn từ người lạ"
)

# =============================
# ERROR
# =============================
class ZaloBlockedStrangerError(RuntimeError):
    def __init__(self, phone: str):
        super().__init__(ZALO_BLOCKED_STRANGER_TEXT)
        self.phone = phone


# =============================
# BROWSER
# =============================
def get_browser_and_page_zalo(user_data_dir=PROFILES_DIR, headless=False):

    p = sync_playwright().start()

    if headless:
        # chạy chrome nhưng đẩy ra ngoài màn hình
        context = p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,  # vẫn chạy UI thật
            channel="chrome",
            viewport=None,
            no_viewport=True,
            args=[
                "--window-size=1200,900",
                "--window-position=30000,30000",  # đẩy ra ngoài màn hình
                "--disable-infobars",
                "--disable-notifications",
            ]
        )
    else:
        # chạy bình thường
        context = p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            channel="chrome",
            viewport=None,
            no_viewport=True,
            args=["--start-maximized"]
        )

    # Không tạo tab thừa
    page_zalo = context.pages[0] if context.pages else context.new_page()

    page_zalo.goto(ZALO_URL, wait_until="domcontentloaded")

    return p, context, page_zalo

# =============================
# CHECK OVERLAY
# =============================
  
def check_modal_and_reload(page):
    try:
        modal = page.locator("div.zl-modal")

        if modal.count() > 0 and modal.first.is_visible():
            print("⚠ Phát hiện modal → Reload")

            page.reload(wait_until="domcontentloaded")
            page.wait_for_selector("#contact-search-input", timeout=30000)
            page.wait_for_timeout(1000)

            return True

    except:
        pass

    return False

def do_step(page, action):
    try:
        action()

        # Sau mỗi thao tác → check modal
        modal = page.locator("div.zl-modal")
        if modal.count() > 0 and modal.first.is_visible():
            print("⚠ Phát hiện modal → Reload bỏ số này")
            page.reload(wait_until="domcontentloaded")
            page.wait_for_selector("#contact-search-input", timeout=30000)
            page.wait_for_timeout(1000)
            return False

        return True

    except Exception as e:
        print("⚠ Lỗi thao tác:", e)
        return False
# =============================
# SEND ZALO
# =============================


def open_chat(page, phone):

    friend = page.locator('[id^="friend-item-"]').first

    steps = [
        lambda: page.locator("#contact-search-input").fill(""),
        lambda: page.locator("#contact-search-input").fill(phone),
        lambda: page.wait_for_timeout(1000),
    ]

    for step in steps:
        step()
        if check_modal_and_reload(page):
            return False

    try:
        friend.wait_for(timeout=3000)
        friend.click()
        page.wait_for_timeout(1000)
    except:
        print(f"❌ Không tìm thấy {phone}")
        return False

    if check_modal_and_reload(page):
        return False

    return True

def send_photos(page, phone, photos):

    for photo in photos:

        retry = 0

        while retry < 3:

            try:
                with page.expect_file_chooser(timeout=3000) as fc:
                    page.locator('.fa-Photo_24_Line').click()

                fc.value.set_files(photo)
                page.wait_for_timeout(1500)

                if check_modal_and_reload(page):
                    retry += 1
                    open_chat(page, phone)
                    continue

                break  # gửi thành công

            except:
                retry += 1
                open_chat(page, phone)

        if retry == 3:
            return False  # ảnh này fail

    return True

def send_text(page, phone, body):

    retry = 0

    while retry < 3:

        try:
            input_box = page.locator(
                "textarea, [contenteditable='true']"
            ).first

            input_box.wait_for(timeout=5000)
            input_box.click()
            input_box.fill(body)

            page.locator(".send-msg-btn").click()

            if check_modal_and_reload(page):
                retry += 1
                open_chat(page, phone)
                continue

            return True

        except:
            retry += 1
            open_chat(page, phone)

    return False
def send_link(page, phone, link_youtube):

    retry = 0

    while retry < 3:

        try:
            input_box = page.locator(
                "textarea, [contenteditable='true']"
            ).first

            input_box.wait_for(timeout=5000)
            input_box.click()
            input_box.type(link_youtube + " ", delay=50)

            page.wait_for_timeout(1000)

            if check_modal_and_reload(page):
                retry += 1
                open_chat(page, phone)
                continue

            page.locator(".send-msg-btn").click()

            if check_modal_and_reload(page):
                retry += 1
                open_chat(page, phone)
                continue

            return True

        except:
            retry += 1
            open_chat(page, phone)

    return False

def create_tag(page, phone):

    retry = 0

    while retry < 3:

        try:
            # Click icon tag
            try:
                page.locator("i.fa-outline-tag").first.click(timeout=1000)
            except:
                page.locator("i.fa-solid-tag").first.click(timeout=1000)

            if check_modal_and_reload(page):
                retry += 1
                open_chat(page, phone)
                continue

            # Click Bản tin
            page.locator(
                "div.truncate",
                has_text="Gửi hồ sơ"
            ).first.click(timeout=1000)

            if check_modal_and_reload(page):
                retry += 1
                open_chat(page, phone)
                continue

            return True

        except:
            retry += 1
            open_chat(page, phone)

    return False

def send_zalo_header(page, phone, title):

    # 1️⃣ Mở chat
    if not open_chat(page, phone):
        return False
    if title:
        if not send_text(page, phone, title):
            return False
    return True
def send_zalo_footer(page, phone, footer1,footer2):
    if not open_chat(page, phone):
        return False
    if footer1:
        if not send_text(page, phone, footer1):
            return False
    if footer2:
        if not send_text(page, phone, footer2):
            return False
    return True

def send_zalo_one(profile, phone, title, photos, body, link_youtube, headless):

    print(f"📤 Đang gửi: {phone}")

    p = None
    context = None
    page = None

    try:
        # mở browser
        p, context, page = get_browser_and_page_zalo(
            user_data_dir=profile,
            headless=headless
        )
        print(f"đã mở cửa sổ")
        page.wait_for_selector("#contact-search-input", timeout=30000)

        # 1️⃣ Mở chat
        if not open_chat(page, phone):
            return False
        print(f"đã mở chat")
        # 2️⃣ Gửi tiêu đề
        # if title:
        #     if not send_text(page, phone, title):
        #         return False

        # 3️⃣ Gửi ảnh
        if photos:
            if not send_photos(page, phone, photos):
                return False
        print("đã gửi ảnh")
        # 4️⃣ Gửi nội dung
        if body:
            if not send_text(page, phone, body):
                return False

        # 5️⃣ Gửi link
        if link_youtube:
            if not send_link(page, phone, link_youtube):
                return False

        # 6️⃣ Divider

        # 7️⃣ Tạo tag
        if not create_tag(page, phone):
            return False

        # 8️⃣ Reload
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector("#contact-search-input", timeout=30000)

        print(f"✅ Hoàn tất: {phone}")

        return True

    except Exception as e:
        print(f"❌ Lỗi {phone}: {e}")
        return False

    finally:
        # đóng browser an toàn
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

def send_zalo_one(profile, phone, title, photos, body, link_youtube, headless):

    print(f"📤 Đang gửi: {phone}")
    page.goto("https://chat.zalo.me", wait_until="domcontentloaded")
    page.wait_for_selector("#contact-search-input", timeout=30000)
    try:
        # mở browser
        
        p, context, page = get_browser_and_page_zalo(
            user_data_dir=profile,
            headless=headless
        )
        print(f"đã mở cửa sổ")
        page.wait_for_selector("#contact-search-input", timeout=30000)

        # 1️⃣ Mở chat
        if not open_chat(page, phone):
            return False
        print(f"đã mở chat")
        # 2️⃣ Gửi tiêu đề
        # if title:
        #     if not send_text(page, phone, title):
        #         return False

        # 3️⃣ Gửi ảnh
        if photos:
            if not send_photos(page, phone, photos):
                return False
        print("đã gửi ảnh")
        # 4️⃣ Gửi nội dung
        if body:
            if not send_text(page, phone, body):
                return False

        # 5️⃣ Gửi link
        if link_youtube:
            if not send_link(page, phone, link_youtube):
                return False

        # 6️⃣ Divider

        # 7️⃣ Tạo tag
        if not create_tag(page, phone):
            return False

        # 8️⃣ Reload
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector("#contact-search-input", timeout=30000)

        print(f"✅ Hoàn tất: {phone}")

        return True

    except Exception as e:
        print(f"❌ Lỗi {phone}: {e}")
        return False


def send_zalo_one(page, phone, photos, body, link_youtube):

    print(f"📤 Đang gửi: {phone}")

    try:
        # mở browser
        print(f"đã mở cửa sổ")
        # page.wait_for_selector("#contact-search-input", timeout=30000)

        # 1️⃣ Mở chat
        if not open_chat(page, phone):
            return False
        print(f"đã mở chat")
        # 2️⃣ Gửi tiêu đề
        # if title:
        #     if not send_text(page, phone, title):
        #         return False

        # 3️⃣ Gửi ảnh
        if photos:
            if not send_photos(page, phone, photos):
                return False
        print("đã gửi ảnh")
        # 4️⃣ Gửi nội dung
        if body:
            if not send_text(page, phone, body):
                return False

        # 5️⃣ Gửi link
        if link_youtube:
            if not send_link(page, phone, link_youtube):
                return False

        # 6️⃣ Divider

        # 7️⃣ Tạo tag
        if not create_tag(page, phone):
            return False

        # 8️⃣ Reload
        page.reload(wait_until="domcontentloaded")
        page.wait_for_selector("#contact-search-input", timeout=30000)

        print(f"✅ Hoàn tất: {phone}")

        return True

    except Exception as e:
        print(f"❌ Lỗi {phone}: {e}")
        return False
