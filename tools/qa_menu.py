"""Reach the submenu reliably using mGBA fast-forward."""
import ctypes
import os
import subprocess
import time

from qa_capture import find_window, capture

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
u = ctypes.windll.user32
J, ENTER, DOWN, TAB = 0x4A, 0x0D, 0x28, 0x09
proc = subprocess.Popen([r"C:\Program Files\mGBA\mGBA.exe",
                         os.path.join(ROOT, "build", "narikiri-arabic.gba")])
time.sleep(10)
h = find_window()
u.ShowWindow(h, 9)
u.SetForegroundWindow(h)


def press(vk, n=1, d=0.25):
    for _ in range(n):
        u.SetForegroundWindow(h)
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.05)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(d)


press(ENTER, 2, 0.8)
press(TAB, 1, 0.3)          # fast-forward ON
press(J, 120, 0.12)
capture(h, "menu_01_after_dialog.png")
press(ENTER, 1, 1.5)
capture(h, "menu_02_open.png")
press(DOWN, 1, 0.5)
press(J, 1, 1.0)
capture(h, "menu_03_sel.png")
press(DOWN, 3, 0.5)
press(J, 1, 1.0)
capture(h, "menu_04_items.png")
proc.terminate()
