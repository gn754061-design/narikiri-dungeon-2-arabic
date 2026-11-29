"""Read GBA VRAM from mGBA's GDB stub (runs inside the sandbox container)."""
import socket
import sys
import time

HOST, PORT = "127.0.0.1", 2345


def pkt(s):
    return f"${s}#{sum(s.encode()) & 0xFF:02X}".encode()


def recv(s):
    data = b""
    while True:
        b = s.recv(1)
        if not b:
            break
        if b == b"$":
            data = b""
        data += b
        if len(data) > 2 and data[-1:] == b"#":
            data += s.recv(2)
            break
    return data[1:-3].decode("latin-1")


def cmd(s, c):
    s.sendall(pkt(c))
    r = recv(s)
    s.sendall(b"+")
    return r


def hexdump_to_bytes(h):
    out = bytearray()
    for i in range(0, len(h), 2):
        try:
            out.append(int(h[i:i + 2], 16))
        except ValueError:
            pass
    return bytes(out)


def main():
    addr = int(sys.argv[1], 0) if len(sys.argv) > 1 else 0x06000000
    size = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x10000
    out = sys.argv[3] if len(sys.argv) > 3 else "/work/vram.bin"
    s = socket.create_connection((HOST, PORT), timeout=10)
    s.settimeout(20)
    s.sendall(b"\x03")
    time.sleep(0.5)
    try:
        ack = s.recv(64)
        print("ack:", ack, flush=True)
        s.sendall(b"+")
    except Exception as e:
        print("ack err", e, flush=True)
    # Some mGBA stubs do not implement '?'; go straight to memory reads.
    with open(out, "wb") as f:
        pos = addr
        end = addr + size
        while pos < end:
            n = min(256, end - pos)
            r = cmd(s, f"m{pos:x},{n:x}")
            if r.startswith("E"):
                print("mem error", r)
                break
            f.write(hexdump_to_bytes(r))
            pos += n
    print("wrote", out, flush=True)
    cmd(s, "k")
    s.close()


if __name__ == "__main__":
    main()
