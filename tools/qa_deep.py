"""Advance far enough into the game to open the submenu."""
import ctypes
import os
import subprocess
import time

from qa_capture import find_window, capture

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "build", "narikiri-arabic.gba")
u = ctypes.windll.user32
J, ENTER, DOWN = 0x4A, 0x0D, 0x28
proc = subprocess.Popen([r"C:\Program Files\mGBA\mGBA.exe", ROM])
time.sleep(10)
hwnd = find_window()
u.ShowWindow(hwnd, 9)
u.SetForegroundWindow(hwnd)


def press(vk, n=1, d=0.25):
    for _ in range(n):
        u.SetForegroundWindow(hwnd)
        u.keybd_event(vk, 0, 0, 0)
        time.sleep(0.05)
        u.keybd_event(vk, 0, 2, 0)
        time.sleep(d)


press(ENTER, 2, 0.6)
press(J, 60, 0.2)
capture(hwnd, "deep_01_after_dialog.png")
press(ENTER, 1, 0.8)
capture(hwnd, "deep_02_menu.png")
press(DOWN, 2, 0.3)
press(J, 1, 0.8)
capture(hwnd, "deep_03_menu2.png")
press(DOWN, 4, 0.3)
press(J, 1, 1.0)
capture(hwnd, "deep_04_items.png")
proc.terminate()
