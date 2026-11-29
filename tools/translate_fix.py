"""Second pass: re-translate rows that still contain untranslated Latin words."""
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR_TSV = os.path.join(ROOT, "build", "arabic.tsv")
URL = "http://127.0.0.1:11434/api/chat"
MODEL = "huihui_ai/qwen3.5-abliterated:9b"

rows = []
for line in open(AR_TSV, encoding="utf-8"):
    parts = line.rstrip("\n").split("\t", 4)
    if len(parts) == 5:
        rows.append(parts)
bad = [r for r in rows if r[4] == r[3] or re.search(r"[A-Za-z]{3,}", r[4])]
print("rows to fix", len(bad), flush=True)

BATCH = 20
batches = [bad[i:i + BATCH] for i in range(0, len(bad), BATCH)]


def do(batch):
    prompt = (
        "Translate these game item/skill names into Arabic. You MUST output Arabic script only.\n"
        "Do not leave any English/Latin word. Transliterate proper names into Arabic letters.\n"
        "Keep % codes unchanged. One line per input, same order, no numbering.\n\n"
        + "\n".join(f"{i+1}. {r[3]}" for i, r in enumerate(batch))
    )
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "stream": False, "think": False,
                       "options": {"temperature": 0.1, "num_predict": 1200}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    d = json.loads(urllib.request.urlopen(req, timeout=600).read().decode())
    out = []
    for ln in d["message"]["content"].splitlines():
        ln = re.sub(r"^\s*\d+[\.\)]\s*", "", ln.strip())
        if ln:
            out.append(ln)
    return out


fixed = {}
with ThreadPoolExecutor(max_workers=3) as pool:
    futs = {pool.submit(do, b): b for b in batches}
    n = 0
    for fut in futs:
        b = futs[fut]
        try:
            outs = fut.result()
        except Exception as e:
            print("fail", e, flush=True)
            outs = []
        for i, r in enumerate(b):
            if i < len(outs) and not re.search(r"[A-Za-z]{3,}", outs[i]):
                fixed[r[0]] = outs[i]
        n += 1
        print(f"{n}/{len(batches)}", flush=True)

for r in rows:
    if r[0] in fixed:
        r[4] = fixed[r[0]]
with open(AR_TSV, "w", encoding="utf-8", newline="") as f:
    for r in rows:
        f.write("\t".join(r) + "\n")
print("wrote", AR_TSV, "fixed", len(fixed), flush=True)
