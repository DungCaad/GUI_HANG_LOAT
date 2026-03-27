import keyboard
from playwright.sync_api import sync_playwright


def start_browser(profile_dir):

    p = sync_playwright().start()

    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=False,
        slow_mo=50,
        channel="chrome",
        viewport=None,  # ✅ Tắt viewport cố định
        args=["--start-maximized"] 
    )

    page = context.new_page()

    return p, context, page

from playwright.sync_api import sync_playwright

def start_browser(profile_dir):

    p = sync_playwright().start()

    context = p.chromium.launch_persistent_context(
        user_data_dir=profile_dir,
        headless=False,
        slow_mo=50,
        channel="chrome",
        # viewport=None,              # ✅ dùng kích thước thật của cửa sổ
        # no_viewport=True,           # ✅ đảm bảo không bị ép viewport
        # args=[
        #     "--start-maximized",    # ✅ mở full theo máy
        #     "--disable-infobars",
        #     "--disable-blink-features=AutomationControlled"
        # ]
    )

    # ✅ Không tạo page mới nếu đã có sẵn page
    if context.pages:
        page = context.pages[0]
    else:
        page = context.new_page()

    return p, context, page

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
def sigh_in(profile_dir):

    p, context, page1 = start_browser(profile_dir)
    page1.goto("https://mail.yandex.ru/?uid=1130000045108983#/inbox", wait_until="domcontentloaded")

    # Tab 2 - Zalo
    page2 = context.new_page()
    page2.goto("https://chat.zalo.me/", wait_until="domcontentloaded")
    # Tab 3 - Zalo
    page3 = context.new_page()
    page3.goto("http://lac.lac.io.vn/index.php", wait_until="domcontentloaded")
    

    # KHÔNG đóng browser ở đây
    keyboard.wait("o+k")   # Chờ người dùng nhấn O + K

    print("✅ Đã nhấn O + K, tiếp tục chạy...")
    safe_close(p,context)