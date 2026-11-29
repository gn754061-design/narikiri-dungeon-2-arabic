"""Translate selected English strings to Arabic via local Ollama, batch mode."""
import json
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "build", "selected_en.tsv")
OUT = os.path.join(ROOT, "build", "arabic.tsv")
URL = "http://127.0.0.1:11434/api/chat"
MODEL = "huihui_ai/qwen3.5-abliterated:9b"

rows = []
for line in open(SRC, encoding="utf-8"):
    parts = line.rstrip("\n").split("\t", 3)
    if len(parts) != 4:
        continue
    off, name, n, txt = parts
    rows.append((off, name, int(n), txt))

# focus on item/skill/menu strings first
subset = [r for r in rows if r[1] == "items_skills"]
if len(sys.argv) > 1:
    subset = subset[:int(sys.argv[1])]
print("translating", len(subset), "strings", flush=True)

BATCH = 25
batches = [subset[i:i + BATCH] for i in range(0, len(subset), BATCH)]


def translate_batch(batch):
    lines = []
    for i, (off, name, n, txt) in enumerate(batch, 1):
        lines.append(f"{i}. {txt}")
    prompt = (
        "You are a professional Arabic game localizer. Translate these English game strings "
        "to Modern Standard Arabic. Rules:\n"
        "- Output EXACTLY one Arabic line per input line, in the same order.\n"
        "- Keep every % code (e.g. %s, %0t, %l, %k) unchanged, verbatim.\n"
        "- Keep numbers and HP/TP unchanged.\n"
        "- Be concise; Arabic text must be short enough to fit the original UI.\n"
        "- No explanations, no numbering, no quotes.\n\n"
        + "\n".join(lines)
    )
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "think": False,
        "options": {"temperature": 0.2, "num_predict": 2048},
    }).encode("utf-8")
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["message"]["content"]
    out = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        ln = re.sub(r"^\s*\d+[\.\)]\s*", "", ln)
        out.append(ln)
    return out


results = {}
with ThreadPoolExecutor(max_workers=3) as pool:
    futs = {pool.submit(translate_batch, b): b for b in batches}
    done = 0
    for fut in futs:
        b = futs[fut]
        try:
            outs = fut.result()
        except Exception as e:
            print("batch failed:", e, flush=True)
            outs = []
        for i, row in enumerate(b):
            results[row[0]] = outs[i] if i < len(outs) else ""
        done += 1
        print(f"batch {done}/{len(batches)}", flush=True)

with open(OUT, "w", encoding="utf-8", newline="") as f:
    for off, name, n, txt in subset:
        ar = results.get(off, "").replace("\t", " ")
        f.write(f"{off}\t{name}\t{n}\t{txt}\t{ar}\n")
print("wrote", OUT, flush=True)
