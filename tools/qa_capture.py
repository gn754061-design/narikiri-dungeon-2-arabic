"""Boot the Arabic ROM in mGBA and capture title/menu screenshots."""
import ctypes
import os
import subprocess
import time
from ctypes import wintypes
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROM = os.path.join(ROOT, "build", "narikiri-arabic.gba")
MGBA = r"C:\Program Files\mGBA\mGBA.exe"
OUTDIR = os.path.join(ROOT, "screenshots")
os.makedirs(OUTDIR, exist_ok=True)

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
VK_RETURN, VK_KEY_X, VK_KEY_Z = 0x0D, 0x58, 0x5A


def find_window():
    res = []

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            b = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, b, n + 1)
            if "mGBA" in b.value:
                res.append(hwnd)
        return True

    CMP = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_int, ctypes.c_int)
    user32.EnumWindows(CMP(cb), 0)
    return res[0] if res else None


def capture(hwnd, name):
    rect = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    if w <= 0 or h <= 0:
        return None
    hdc = user32.GetDC(hwnd)
    mem = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mem, bmp)
    user32.PrintWindow(hwnd, mem, 2)

    class BIH(ctypes.Structure):
        _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                    ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                    ("biBitCount", wintypes.WORD), ("biCompression", wintypes.DWORD),
                    ("biSizeImage", wintypes.DWORD), ("biXPelsPerMeter", wintypes.LONG),
                    ("biYPelsPerMeter", wintypes.LONG), ("biClrUsed", wintypes.DWORD),
                    ("biClrImportant", wintypes.DWORD)]

    bih = BIH()
    bih.biSize = ctypes.sizeof(BIH)
    bih.biWidth, bih.biHeight, bih.biPlanes, bih.biBitCount = w, -h, 1, 32
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mem, bmp, 0, h, buf, ctypes.byref(bih), 0)
    im = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    p = os.path.join(OUTDIR, name)
    im.save(p)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mem)
    user32.ReleaseDC(hwnd, hdc)
    print("captured", p, im.size, flush=True)


def key(hwnd, vk, delay=1.5):
    user32.SetForegroundWindow(hwnd)
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.08)
    user32.keybd_event(vk, 0, 2, 0)
    time.sleep(delay)


def main():
    print("booting", ROM, flush=True)
    proc = subprocess.Popen([MGBA, ROM])
    time.sleep(12)
    hwnd = find_window()
    if not hwnd:
        print("mGBA window not found")
        proc.terminate()
        return
    user32.SetForegroundWindow(hwnd)
    time.sleep(1)
    capture(hwnd, "01_title.png")
    key(hwnd, VK_RETURN, 2.5)
    capture(hwnd, "02_menu.png")
    key(hwnd, VK_KEY_X, 2.0)
    capture(hwnd, "03_dialog.png")
    proc.terminate()


if __name__ == "__main__":
    main()
