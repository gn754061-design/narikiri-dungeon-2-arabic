"""Focus mGBA, send keys, capture after each step."""
import ctypes
import os
import subprocess
import time
from ctypes import wintypes
from PIL import Image

from qa_capture import find_window, capture

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "build", "narikiri-arabic.gba")
MGBA = r"C:\Program Files\mGBA\mGBA.exe"
u = ctypes.windll.user32

proc = subprocess.Popen([MGBA, ROM])
time.sleep(10)
hwnd = find_window()
print("hwnd", hwnd, flush=True)
u.ShowWindow(hwnd, 9)
u.SetForegroundWindow(hwnd)
time.sleep(1)
print("foreground", u.GetForegroundWindow(), flush=True)

J = 0x4A  # mGBA Qt A button
steps = [(0x0D, "start"), (0x0D, "start2"), (J, "a1"), (J, "a2"),
         (J, "a3"), (0x28, "down"), (J, "a4"), (J, "a5"),
         (J, "a6"), (J, "a7"), (J, "a8"), (J, "a9"),
         (J, "a10"), (J, "a11"), (J, "a12"), (J, "a13")]
for vk, name in steps:
    u.SetForegroundWindow(hwnd)
    time.sleep(0.2)
    u.keybd_event(vk, 0, 0, 0)
    time.sleep(0.15)
    u.keybd_event(vk, 0, 2, 0)
    time.sleep(1.2)
    capture(hwnd, f"nav_{name}.png")
proc.terminate()
