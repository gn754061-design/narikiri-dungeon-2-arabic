"""Drive mGBA's CLI debugger through a PTY (inside Docker sandbox)."""
import os
import pty
import select
import subprocess
import sys
import time

ROM = "/work/narikiri-arabic.gba"
MGBA = "/opt/mgba/root/usr/bin/mgba"
env = dict(os.environ)
env.update({"SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy",
            "LD_LIBRARY_PATH": "/opt/mgba/root/usr/lib/x86_64-linux-gnu"})
master, slave = pty.openpty()
p = subprocess.Popen([MGBA, "-d", ROM], stdin=slave, stdout=slave, stderr=slave, env=env)
os.close(slave)
time.sleep(2)


def drain(seconds):
    end = time.time() + seconds
    out = b""
    while time.time() < end:
        r, _, _ = select.select([master], [], [], 0.2)
        if r:
            try:
                out += os.read(master, 65536)
            except OSError:
                break
    if out:
        print(out.decode("latin-1", "replace"), end="", flush=True)


drain(0.5)
for c in sys.argv[1].split("|"):
    if not c:
        continue
    print(">>>", c, flush=True)
    os.write(master, (c + "\n").encode())
    drain(2.0)
print("\n[poll]", p.poll(), flush=True)
p.kill()
