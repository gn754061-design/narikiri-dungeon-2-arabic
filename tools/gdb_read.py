"""Minimal GDB remote client to read mGBA memory (VRAM) at runtime."""
import socket
import subprocess
import sys
import time

HOST, PORT = "127.0.0.1", 2345


def pkt(s):
    cks = sum(s.encode()) & 0xFF
    return f"${s}#{cks:02X}".encode()


def recv(sock):
    data = b""
    while True:
        b = sock.recv(1)
        if not b or b == b"\x00":
            break
        if b == b"$":
            data = b""
        data += b
        if len(data) > 2 and data[-1] == b"#"[0]:
            extra = sock.recv(2)
            data += extra
            break
    body = data[1:-3].decode("latin-1")
    return body


def cmd(sock, s):
    sock.sendall(pkt(s))
    r = recv(sock)
    sock.sendall(b"+")
    return r


def main():
    rom = sys.argv[1]
    addr = int(sys.argv[2], 0)
    length = int(sys.argv[3], 0) if len(sys.argv) > 3 else 256
    p = subprocess.Popen([r"C:\Program Files\mGBA\mgba-sdl.exe", "-g", rom])
    time.sleep(8)
    s = socket.create_connection((HOST, PORT), timeout=10)
    print("target:", cmd(s, "?"))
    cmd(s, "\x03")  # interrupt
    time.sleep(0.5)
    r = cmd(s, f"m{addr:x},{length:x}")
    print("read result len", len(r))
    print(r[:400])
    open(r"C:\Users\reva4\Documents\Default Project\narikiri-dungeon-2-arabic\build\sandbox\vram_dump.txt", "w").write(r)
    cmd(s, "k")
    s.close()
    p.terminate()


if __name__ == "__main__":
    main()
