import time
import random
import csv
import pandas as pd
import json
import os
import re
from datetime import datetime, timedelta

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError
)

# from config.paths import PROFILE_DIR, RESULT_DATA_DIR
from pathlib import Path

# =============================
# PATHS (FROM paths.py)
# =============================
# FILE_SAVED = Path(RESULT_DATA_DIR) / "ketqua_test.csv"
PROFILE_DIR = r"C:\Users\Welcome to Windows10\Downloads\MindX\ABI99\Appspace\Hope_Tool_3.0\profile"
def start_browser(profile_dir=PROFILE_DIR,headless_mode=False):

    p = sync_playwright().start()

    context = p.chromium.launch_persistent_context(
        user_data_dir=str(profile_dir),
        headless=headless_mode,
        slow_mo=50,
        channel="chrome"
    )

    page = context.new_page()

    return p, context, page



def scaler_rank(rank_text, type_index):
    rank_text = rank_text.lower()

    if rank_text == "kim cương":
        return ['709', '657', '659', '535'][type_index]

    if rank_text == "vàng":
        return ['662', '886', '738', '500'][type_index]

    if rank_text == "bạc":
        return ['551', '601', '613', '498'][type_index]

    if rank_text == "đồng":
        return ['614', '624', '654', '499'][type_index]

    if rank_text == "thường":
        return ['655', '917', '883', '496'][type_index]
    if rank_text == "test":
        return '915'

    return None
def open_crm(id, profile_dir=PROFILE_DIR,headless_mode=False):
    p, context, page = start_browser(profile_dir,headless_mode=headless_mode)
    page.goto(f"http://lac.lac.io.vn/index.php?r=customer%2Fview&id={id}",timeout=15000000)
    return p, context, page




def task_crm(page,title,rank_text,rank_type,time_delta):
    rank = scaler_rank(rank_text,rank_type)
    # Nhiệm vụ
        # Tiêu đề
    page.locator('[id^="task-title-"]').fill(title)
    page.locator('[id^="task-title-"]').fill(title)
        # Nhiệm vụ
    time_str = (datetime.now() + timedelta(days=time_delta)).strftime("%m/%d/%Y %I:%M %p")
    
    print(time_str)
    page.locator('[id^="expired-date-"]').click()
    page.locator('[id^="expired-date-"]').press("Control+A")
    page.locator('[id^="expired-date-"]').press("Delete")
    page.locator('[id^="expired-date-"]').type(time_str)
        #Ngày
    page.select_option('[id^="user-id-"]', value=rank)
    
    # Tạo
    page.locator("button[id^='btn_create_task_']").click()
    
def comment_crm(page,comment):
    # Bình luận
    page.locator("textarea#comment-form_comment-comment").fill(comment)
    page.locator("button#btn-comment-submit").click()
    time.sleep(2) 


def set_task(id_main = '134330',id_task='12234',name = 'Dũng',rank_text = 'test',rank_type = 2,time_delta = 2,comment = '123', profile_dir=PROFILE_DIR,headless_mode=False):
    id_main = str(id_main).lower().replace("kh","")
    id_task = str(id_task).lower().replace("kh","")
    p = context = page = None
    print(f"tạo nhiệm vụ cho KH{id_main}")
    try:
        p, context, page = open_crm(id_main, profile_dir,headless_mode=headless_mode)
        task_crm(page,f'Chốt đồng ý không {name} KH{id_task}',rank_text,rank_type,time_delta)
        if comment:    
            comment_crm(page,comment)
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

def set_task(page,id_main = '134330',id_task='12234',name = 'Dũng',rank_text = 'test',rank_type = 2,time_delta = 2,comment = '123'):
    id_main = str(id_main).lower().replace("kh","")
    id_task = str(id_task).lower().replace("kh","")
    p = context = page = None
    print(f"tạo nhiệm vụ cho KH{id_main}")
    try:
        p, context, page = open_crm(id_main, profile_dir,headless_mode=headless_mode)
        task_crm(page,f'Chốt đồng ý không {name} KH{id_task}',rank_text,rank_type,time_delta)
        if comment:    
            comment_crm(page,comment)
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
def set_task(page,id_main = '134330',id_task='12234',name = 'Dũng',rank_text = 'test',rank_type = 2,time_delta = 2,comment = '123'):
    id_main = str(id_main).lower().replace("kh","")
    id_task = str(id_task).lower().replace("kh","")
    print(f"tạo nhiệm vụ cho KH{id_main}")
    try:
        page.goto(f"http://lac.lac.io.vn/index.php?r=customer%2Fview&id={id_main}",timeout=15000000)
        task_crm(page,f'Chốt đồng ý không {name} KH{id_task}',rank_text,rank_type,time_delta)
        if comment:    
            comment_crm(page,comment)
    except Exception as e:
        print(f"❌ Lỗi send_yandex ({email}):", e)
        return False