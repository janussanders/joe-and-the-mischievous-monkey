#!/usr/bin/env python3
"""Printable storyboard PDF of the cel edition (needs macOS sips and Google Chrome)."""
import html, json, pathlib, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
L = json.loads((R/"live-action/prompts.json").read_text())["shots"]
S = json.loads((R/"data/storyboard.json").read_text())["shots"]
OUT = R/"live-action/joe-storyboard.pdf"
CSS = """@page{size:letter landscape;margin:.35in}
*{box-sizing:border-box}body{margin:0;font:9.5pt/1.3 Helvetica,Arial,sans-serif;color:#161412}
section{height:7.75in;break-after:page;display:flex;flex-direction:column}section:last-child{break-after:auto}
header{display:flex;justify-content:space-between;border-bottom:2px solid #161412;padding-bottom:4px;margin-bottom:8px;font-weight:bold}
.g{display:grid;grid-template-columns:repeat(3,1fr);gap:10px 14px}
img,.p{width:100%;aspect-ratio:4/3;display:block;border:1px solid #161412;object-fit:cover}
.p{display:flex;align-items:center;justify-content:center;border-style:dashed;color:#777;background:#f4f2ea}
b{display:block;margin-top:4px}p{margin:1px 0}i{color:#555}"""
def clock(t): return f"{t//60}:{t%60:02d}"
with tempfile.TemporaryDirectory() as d:
    d = pathlib.Path(d)
    def pic(i):
        i = "SH01" if i == "SH23" else i
        for ext in ("jpg", "png"):
            f = R/f"live-action/keyframes/{i}.{ext}"
            if f.exists():
                subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "82", "-Z", "1000", str(f), "--out", str(d/f"{i}.jpg")], check=True, capture_output=True)
                return f'<img src="{i}.jpg">'
        return '<div class="p">Still to come</div>'
    cards = [f'<div>{pic(s["id"])}<b>{s["id"]} · {clock(s["start_s"])} · {s["duration_s"]}s</b><p>{html.escape(L[s["id"]]["action"])}</p>'
             f'<p><i>{html.escape(L[s["id"]]["sound"])}</i></p></div>' for s in S]
    pages = [cards[i:i+6] for i in range(0, len(cards), 6)]
    body = "".join(f'<section><header><span>Joe and the Mischievous Monkey · storyboard</span><span>Janus Sanders · page {n} of {len(pages)}</span></header>'
                   f'<div class="g">{"".join(p)}</div></section>' for n, p in enumerate(pages, 1))
    (d/"p.html").write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{body}')
    subprocess.run([CHROME, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={d/'c'}",
                    f"--print-to-pdf={OUT}", str(d/"p.html")], check=True, capture_output=True, timeout=120)
print(OUT, OUT.stat().st_size)
