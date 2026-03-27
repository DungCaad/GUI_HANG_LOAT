
#++++++++++++++++++++++++++++++++++++++++
import time
import random
import json
import os
import pandas as pd

from playwright.sync_api import sync_playwright

# =========================
# START BROWSER
# =========================
def start_browser(user_data_dir, headless_mode=False):

    p = sync_playwright().start()

    if headless_mode:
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
    page = context.pages[0] if context.pages else context.new_page()

    # page.goto("https://mail.yandex.ru/?uid=1130000045108983#template", wait_until="domcontentloaded")

    return p, context, page



# =========================
# OPEN TEMPLATE
# =========================
def yandex_open_template(page):
    url = "https://mail.yandex.ru/?uid=1130000045108983#template"
    page.goto(url, wait_until="domcontentloaded")
    btn = page.locator('span[title="Gửi hồ sơ"]').first

    page.wait_for_selector(
        'span[title="Gửi hồ sơ"]',
        state="attached",
        timeout=300000
    )

    btn.evaluate("el => el.click()")

    page.wait_for_selector('div[contenteditable="true"]', timeout=20000)
    print("📨 Template Yandex sẵn sàng")


# =========================
# WAIT UPLOAD
# =========================
def wait_upload_done(page, timeout=60000):
    try:
        page.wait_for_selector(
            '.LoadingProgress__progress--10oXR',
            state='detached',
            timeout=timeout
        )
    except:
        pass


# =========================
# SEND MAIL
# =========================
def send_yandex(
    email,
    body,
    subject,
    files_path=None,
    photos_path=None,
    profile_dir=None,
    headless_mode=False
):
    p = context = page = None
    subject = f"21,{subject}"
    try:
        # ===== START BROWSER =====
        p, context, page = start_browser(profile_dir,headless_mode=headless_mode)
        yandex_open_template(page)

        editable_divs = page.locator('div[contenteditable="true"]')
        # ===== TO =====
        email_box = editable_divs.nth(0)
        email_box.click()
        email_box.press("Control+A")
        email_box.press("Delete")
        email_box.type(email)

        # ===== ATTACH FILES =====
        files_to_upload = []
        
        if files_path and os.path.exists(files_path):
            for file_path in files_path:
                files_to_upload.append(file_path)
        
        if photos_path and os.path.exists(photos_path):
            for photo_path in photos_path:
                files_to_upload.append(photo_path)

        if files_to_upload:
            page.set_input_files(
                'input.WithUpload-FileInput',
                files_to_upload
            )
            wait_upload_done(page)

        # ===== SUBJECT =====
        subject_box = page.locator('input[name="subject"]')
        subject_box.click()
        subject_box.press("Control+A")
        subject_box.press("Delete")
        subject_box.type(subject)

        # ===== BODY =====
        # tìm editable cuối cùng (thường là body)
        body_box = editable_divs.last
        body_box.click()
        body_box.press("Control+A")
        body_box.press("Delete")
        body_box.fill(body)

        # ===== SEND =====
        page.locator('div.ComposeSendButton').click()
        print(f"✅ Đã gửi Yandex → {email}")

        time.sleep(3)

    except Exception as e:
        print("❌ Lỗi send_yandex:", e)

    finally:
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

def send_yandex(
    email,
    body,
    subject,
    files_path=None,
    photos_path=None,
    profile_dir=None,
    headless_mode=False
):
    print(f"📤 Đang gửi: {email}")
    p = None
    context = None
    page = None

    try:

        # ===== START BROWSER =====
        p, context, page = start_browser(
            profile_dir,
            headless_mode=headless_mode
        )

        yandex_open_template(page)

        page.wait_for_selector('div[contenteditable="true"]', timeout=20000)

        editable_divs = page.locator('div[contenteditable="true"]')

        # ===== TO =====
        email_box = editable_divs.nth(0)
        email_box.click()
        email_box.press("Control+A")
        email_box.press("Delete")
        email_box.type(email, delay=20)

        # ===== ATTACH FILES =====
        files_to_upload = []

        if files_path:
            for file_path in files_path:
                if os.path.exists(file_path):
                    files_to_upload.append(file_path)

        if photos_path:
            for photo_path in photos_path:
                if os.path.exists(photo_path):
                    files_to_upload.append(photo_path)

        if files_to_upload:

            page.set_input_files(
                'input.WithUpload-FileInput',
                files_to_upload
            )

            wait_upload_done(page)

        # ===== SUBJECT =====
        subject_box = page.locator('input[name="subject"]')
        subject_box.click()
        subject_box.press("Control+A")
        subject_box.press("Delete")
        subject_box.type(subject, delay=20)

        # ===== BODY =====
        body_box = editable_divs.last
        body_box.click()
        body_box.press("Control+A")
        body_box.press("Delete")
        body_box.fill(body)

        # ===== SEND =====
        page.locator('div.ComposeSendButton').click()

        print(f"✅ Đã gửi Yandex → {email}")

        time.sleep(3)

        return True

    except Exception as e:
        print(f"❌ Lỗi send_yandex ({email}):", e)
        return False

    finally:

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

def send_yandex(
    page,
    email,
    body,
    subject,
    files_path=None,
    photos_path=None,
):
    print(f"📤 Đang gửi: {email}")
    try:

        yandex_open_template(page)

        page.wait_for_selector('div[contenteditable="true"]', timeout=20000)

        editable_divs = page.locator('div[contenteditable="true"]')

        # ===== TO =====
        email_box = editable_divs.nth(0)
        email_box.click()
        email_box.press("Control+A")
        email_box.press("Delete")
        email_box.type(email, delay=20)

        # ===== ATTACH FILES =====
        files_to_upload = []

        if files_path:
            for file_path in files_path:
                if os.path.exists(file_path):
                    files_to_upload.append(file_path)

        if photos_path:
            for photo_path in photos_path:
                if os.path.exists(photo_path):
                    files_to_upload.append(photo_path)

        if files_to_upload:

            page.set_input_files(
                'input.WithUpload-FileInput',
                files_to_upload
            )

            wait_upload_done(page)

        # ===== SUBJECT =====
        subject_box = page.locator('input[name="subject"]')
        subject_box.click()
        subject_box.press("Control+A")
        subject_box.press("Delete")
        subject_box.type(subject, delay=20)

        # ===== BODY =====
        body_box = editable_divs.last
        body_box.click()
        body_box.press("Control+A")
        body_box.press("Delete")
        body_box.fill(body)

        # ===== SEND =====
        page.locator('div.ComposeSendButton').click()

        print(f"✅ Đã gửi Yandex → {email}")

        time.sleep(3)

        return True

    except Exception as e:
        print(f"❌ Lỗi send_yandex ({email}):", e)
        return False
