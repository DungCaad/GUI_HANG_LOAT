import os
import sys
from pathlib import Path

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "main.ico")
TOOLTIP_ICON = os.path.join(BASE_DIR, "Tooltip.ico")
# ==========================================
# BASE DIRECTORY
# ==========================================
def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


BASE_DIR = get_base_dir()


# ==========================================
# FOLDERS
# ==========================================
PROFILES_DIR      = os.path.join(BASE_DIR, "profile")
DATA_DIR        = os.path.join(BASE_DIR, "data")
ERROR_DATA      = os.path.join(DATA_DIR, "error")
CUSTOMER_FOLDER = os.path.join(BASE_DIR, "customer")

FILTER_CHECK_DIR      = os.path.join(PROFILES_DIR, "FILTER_CHECK")
# ==========================================
# APP thr
# ==========================================
def find_modern_csv():
    candidates = [
        Path(os.environ.get("ProgramFiles", "")) / "Modern CSV" / "Modern CSV.exe",
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Modern CSV" / "Modern CSV.exe",
    ]

    for path in candidates:
        if path.exists():
            return path

    return None


MODERN_CSV_PATH = find_modern_csv()
MAIN_PATH = os.path.join(BASE_DIR, "main.py")