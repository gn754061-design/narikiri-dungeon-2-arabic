"""Navigate to the item menu and capture Arabic strings."""
import ctypes
import os
import subprocess
import time

from qa_capture import find_window, capture

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "build", "narikiri-arabic.gba")
MGBA = r"C:\Program Files\mGBA\mGBA.exe"
u = ctypes.windll.user32
J, ENTER, DOWN = 0x4A, 0x0D, 0x28

proc = subprocess.Popen([MGBA, ROM])
time.sleep(10)
hwnd = find_window()
u.ShowWindow(hwnd, 9)
u.SetForegroundWindow(hwnd)
time.sleep(0.5)


def press(vk, n=1, delay=0.5, label=""):
    for _ in range(n):
        u.SetForegroundWindow(hwnd)
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.08)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(delay)
    if label:
        capture(hwnd, label)


press(ENTER, 2, 1.0, "it_00_title.png")
press(J, 25, 0.35, "it_01_dialog.png")
press(ENTER, 1, 1.0, "it_02_submenu.png")
press(DOWN, 3, 0.4, "it_03_cursor.png")
press(J, 1, 1.5, "it_04_items.png")
press(DOWN, 2, 0.6, "it_05_select.png")
press(J, 1, 1.5, "it_06_desc.png")
proc.terminate()
