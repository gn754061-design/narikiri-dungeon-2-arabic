"""Minimal IPS patch applier / reader (supports standard IPS, no RLE-only weirdness)."""
import struct
import sys


def read_ips(path):
    data = open(path, "rb").read()
    assert data[:5] == b"PATCH", "not an IPS patch"
    pos = 5
    records = []
    while True:
        if pos + 3 > len(data):
            break
        off = data[pos:pos + 3]
        if off == b"EOF":
            break
        pos += 3
        addr = int.from_bytes(off, "big")
        size = struct.unpack(">H", data[pos:pos + 2])[0]
        pos += 2
        if size == 0:  # RLE record
            rle_size = struct.unpack(">H", data[pos:pos + 2])[0]
            pos += 2
            val = data[pos:pos + 1]
            pos += 1
            records.append((addr, val * rle_size))
        else:
            chunk = data[pos:pos + size]
            pos += size
            records.append((addr, chunk))
    return records


def apply_ips(rom_path, patch_path, out_path):
    rom = bytearray(open(rom_path, "rb").read())
    for addr, chunk in read_ips(patch_path):
        end = addr + len(chunk)
        if end > len(rom):
            rom.extend(b"\x00" * (end - len(rom)))
        rom[addr:end] = chunk
    open(out_path, "wb").write(rom)
    return len(rom)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "apply":
        print("output size:", apply_ips(sys.argv[2], sys.argv[3], sys.argv[4]))
    elif mode == "info":
        recs = read_ips(sys.argv[2])
        print("records:", len(recs))
        print("first offsets:", [hex(r[0]) for r in recs[:20]])
        print("last offsets:", [hex(r[0]) for r in recs[-20:]])
        print("total patched bytes:", sum(len(r[1]) for r in recs))
