#!/usr/bin/env python3
"""Regenerates index.html, STORYBOARD.md and llms-full.txt from data/storyboard.json.
Run from anywhere: python3 scripts/build.py"""
import json, html, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((R/"data/storyboard.json").read_text())
S = D["shots"]; e = html.escape
for s in S:
    key = "SH01" if s["id"] == S[-1]["id"] else s["id"]   # the loop frame is the opening frame
    for ext in ("png", "jpg"):
        if (R/f"assets/keyframes/{key}.{ext}").exists():
            s["art"], s["art_status"] = f"assets/keyframes/{key}.{ext}", "rendered keyframe"
tc = lambda s: f"{s//60}:{s%60:02}"

md = [f"# Storyboard: {D['title']}", "", f"{len(S)} shots, {tc(D['format']['total_s'])}, loops.", ""]
for s in S:
    md += [f"## {s['id']} · {tc(s['start_s'])} · {s['duration_s']}s · {s['act']}", "",
           f"![{s['id']}]({s['art']})", "",
           f"- **Framing:** {s['framing']}", f"- **Camera:** {s['camera']}",
           f"- **Action:** {s['action']}", f"- **Sound:** {s['sound']}"]
    if s["subtext"]: md.append(f"- **Subtext:** {s['subtext']}")
    md += [f"- **Art:** {s['art_status']}", ""]
    if "image_prompt" in s:
        md += [f"**Keyframe prompt** (references: {', '.join(s['references'])})", "", "```text", s["image_prompt"], "```", ""]
    md += [f"**Motion prompt** (keyframe is the {s['keyframe_role']} frame, cut to {s['duration_s']}s)", "", "```text", s["motion_prompt"], "```", ""]
(R/"STORYBOARD.md").write_text("\n".join(md))

parts = ["AGENTS.md", "story/story.md", "story/characters.md", "story/rendering.md", "STORYBOARD.md"]
full = "\n\n".join(f"<!-- file: {p} -->\n{(R/p).read_text()}" for p in parts)
full += "\n\n<!-- file: data/storyboard.json -->\n```json\n" + (R/"data/storyboard.json").read_text() + "\n```\n"
B = "https://janussanders.github.io/joe-and-the-mischievous-monkey/"
full = f"Image and asset paths in this file (assets/..., ../assets/...) are relative to {B}. Fetch the images: they define the look.\n\n" + full
(R/"llms-full.txt").write_text(full)

cards = "".join(
    f'<figure id="{s["id"]}"><img src="{s["art"]}" alt="{e(s["action"])}" loading="lazy">'
    f'<figcaption><b>{s["id"]} · {tc(s["start_s"])} · {s["duration_s"]}s · {e(s["framing"])}</b>'
    f'<p>{e(s["action"])}</p><i>{e(s["sound"])}</i>'
    + (f'<details><summary>Keyframe prompt</summary><p>{e(s["image_prompt"])}</p><p>References: '
       + ", ".join(f'<a href="{r}">{r.split("/")[-1]}</a>' for r in s["references"]) + '</p></details>' if "image_prompt" in s else "")
    + f'<details><summary>Motion prompt</summary><p>Keyframe is the {s["keyframe_role"]} frame. Cut to {s["duration_s"]}s.</p><p>{e(s["motion_prompt"])}</p></details>'
    + '</figcaption></figure>' for s in S)
_LA = json.loads((R/"live-action/prompts.json").read_text())["shots"]
def _cstill(i):
    k = _LA[i].get("reuse_keyframe_of", i)
    return next((f"live-action/keyframes/{k}.{x}" for x in ("png", "jpg") if (R/f"live-action/keyframes/{k}.{x}").exists()), None)
_frames = [(s, _cstill(s["id"])) for s in S]
FRAME_S = 1   # every animatic frame holds for 1 second
import subprocess, shutil
def _small(img):   # 640 px copies so the animatic loads fast from the server
    sm = R/"live-action/keyframes/small"/pathlib.Path(img).name
    if not sm.exists() and shutil.which("sips"):
        sm.parent.mkdir(exist_ok=True)
        subprocess.run(["sips","-Z","640","-s","formatOptions","70",str(R/img),"--out",str(sm)],capture_output=True)
    return str(sm.relative_to(R)) if sm.exists() else img
play = json.dumps([[_small(img), FRAME_S, f'{s["id"]} \u00b7 {_LA[s["id"]]["action"]}'] for s, img in _frames if img])
classic = "".join(
    f'<figure id="c{s["id"]}"><img src="{img}" alt="{e(_LA[s["id"]]["action"])}" loading="lazy">'
    f'<figcaption><b>{s["id"]} \u00b7 {tc(s["start_s"])} \u00b7 {s["duration_s"]}s</b><p>{e(_LA[s["id"]]["action"])}</p><i>{e(_LA[s["id"]]["sound"])}</i></figcaption></figure>'
    for s, img in _frames if img)
def _media():
    vids=[("SH05","The monkey","Animation test: the SH05 still, animated by Higgsfield (Kling 4.5 Preview)."),
          ("SH18","Joe","Animation test: the SH18 still, animated by Higgsfield (Kling 4.5 Preview).")]
    out=""
    for k,name,cap in vids:
        if (R/f"live-action/videos/{k}.mp4").exists():
            out+=f'<figure><video controls muted loop playsinline preload="metadata" poster="live-action/keyframes/{k}.jpg" src="live-action/videos/{k}.mp4"></video><figcaption><b>{name}</b> ({k})<p>{cap}</p></figcaption></figure>'
    h="<h2>Classic animation tests</h2><p>Two stills from the classic animation edition, brought to life. The monkey first, then Joe.</p><div class=\"grid vids\">"+out+"</div>" if out else ""
    art=sorted((R/"assets/original").glob("*.jpg"))
    h+="<h2>The original drawings</h2><p>Janus Hughes\u2019s sketchbook drawings that started it all.</p><div class=\"grid\">"+"".join(f'<figure><img src="assets/original/{f.name}" alt="{f.stem}" loading="lazy"><figcaption>{f.stem.replace("-"," ")}</figcaption></figure>' for f in art)+"</div>"
    return h
media=_media()
(R/"index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{e(D['title'])}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;background:#161514;color:#eee;max-width:1100px;margin:auto;padding:24px}}
a{{color:#e8c84a}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}}
figure{{margin:0;background:#232120;border-radius:8px;overflow:hidden}}img{{width:100%;aspect-ratio:4/3;object-fit:contain;background:#000}}
figcaption{{padding:10px 12px}}figcaption p{{margin:4px 0}}i{{color:#aaa}}
#player{{max-width:640px}}video{{width:100%;aspect-ratio:4/3;background:#000;display:block}}.vids{{grid-template-columns:repeat(auto-fill,minmax(420px,1fr))}}button{{font:inherit;padding:6px 18px}}nav{{position:sticky;top:0;z-index:10;background:#161514ee;backdrop-filter:blur(6px);margin:-24px -24px 16px;padding:12px 24px;border-bottom:1px solid #333}}#c{{min-height:4.5em}}#n{{display:inline-block;min-width:5em}}html{{scroll-padding-top:60px}}</style></head><body>
<nav><a href="live-action/">Classic animation edition</a> · <a href="play/">Play the one-room prototype</a> · <a href="live-action/joe-storyboard.pdf" download>Download the printable storyboard (PDF)</a>. For AI agents: <a href="llms-full.txt">llms-full.txt</a> · <a href="data/storyboard.json">storyboard.json</a></nav>
<h1>{e(D['title'])}</h1>
<p>A wordless cartoon by {e(D['creator'])}.</p>
<p><b>A funny take on evolution:</b> the monkey eats the banana and gets smart like Joe; Joe eats it and goes fuzzy like the monkey, then it loops, so each becomes the other forever. Silly, not scientific, and nobody is hurt.</p>
{media}
<h2>Animatic</h2><p>Every frame holds for {FRAME_S} second, in story order, then it loops.</p>
<div id="player"><img id="f" src="{_small(_frames[0][1])}" alt="" fetchpriority="high"><p><button id="b">Play</button> <button id="pv">&larr;</button> <button id="nx">&rarr;</button> <span id="n"></span></p><p id="c">{e(_LA[S[0]["id"]]["action"])}</p></div>
<h2>Storyboard</h2><div class="grid">{cards}</div>
<h2>Classic animation storyboard</h2><p>The same story in the classic animation look. <a href="live-action/joe-storyboard.pdf" download>Download the printable PDF</a> · <a href="live-action/">full page with prompts</a></p><div class="grid">{classic}</div>
<script>const S={play};let i=0,raf=0,t0=0;const f=document.getElementById("f"),c=document.getElementById("c"),b=document.getElementById("b"),n=document.getElementById("n");
const imgs=S.map(s=>{{const m=new Image();m.src=s[0];return m}});
function show(){{f.src=S[i][0];c.textContent=S[i][2];n.textContent=(i+1)+" / "+S.length}}
function stop(){{cancelAnimationFrame(raf);raf=0;b.textContent="Play"}}
function go(d){{i=(i+d+S.length)%S.length;show()}}
function tick(now){{if(now-t0>=S[i][1]*1000){{t0+=S[i][1]*1000;go(1);if(now-t0>S[i][1]*1000)t0=now}}raf=requestAnimationFrame(tick)}}
b.onclick=()=>{{if(raf)stop();else{{b.textContent="Pause";t0=performance.now();raf=requestAnimationFrame(tick)}}}};
document.getElementById("nx").onclick=()=>{{stop();go(1)}};document.getElementById("pv").onclick=()=>{{stop();go(-1)}};show();</script>
</body></html>""")
print("built", len(S), "shots", D["format"]["total_s"], "s")

# ---- classic cel edition: same order and timing, its own look, wording and sound ----
L = R/"live-action"
LA = json.loads((L/"prompts.json").read_text())
base = json.loads((R/"data/storyboard.json").read_text())["shots"]
def still(i):
    key = LA["shots"][i].get("reuse_keyframe_of", i)
    return next((f"keyframes/{key}.{x}" for x in ("png", "jpg") if (L/f"keyframes/{key}.{x}").exists()), None)
cards, lines = "", []
for s in base:
    i = s["id"]; p = LA["shots"][i]; k = still(i)
    pic = f'<img src="{k}" alt="{e(p["action"])}" loading="lazy">' if k else '<div class="none">Not rendered yet</div>'
    cards += (f'<figure id="{i}">{pic}<figcaption><b>{i} · {tc(s["start_s"])} · {s["duration_s"]}s · {p["keyframe_role"]} frame</b>'
              f'<p>{e(p["action"])}</p><i>{e(p["sound"])}</i><details><summary>Image prompt</summary><p>{e(p["image_prompt"])}</p></details>'
              f'<details><summary>Motion prompt</summary><p>{e(p["motion_prompt"])}</p></details></figcaption></figure>')
    lines += [f"## {i} · {tc(s['start_s'])} · {s['duration_s']}s · keyframe is the {p['keyframe_role']} frame", "",
              f"Story: {p['action']}", f"Sound: {p['sound']}", "", f"Image prompt: {p['image_prompt']}", "", f"Motion prompt: {p['motion_prompt']}", ""]
(L/"llms-full.txt").write_text(
    f"Reference drawings are under {B}assets/original/ (use for character shapes; the look here is classic cel animation).\n\n"
    + (L/"README.md").read_text() + "\n" + "\n".join(lines))
(L/"index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Classic animation edition · {e(D['title'])}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;background:#241d33;color:#eee;max-width:1100px;margin:auto;padding:24px}}a{{color:#e8c84a}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px;align-items:start}}figure{{margin:0;background:#342a4a;border-radius:8px;overflow:hidden}}
img,.none{{width:100%;aspect-ratio:4/3;object-fit:contain;background:#000}}.none{{display:flex;align-items:center;justify-content:center;color:#777}}
figcaption{{padding:10px 12px}}figcaption p{{margin:4px 0}}i{{color:#aaa}}</style></head><body>
<p><a href="../">&larr; Ink edition</a></p><h1>{e(D['title'])}: classic animation edition</h1>
<p>Classic hand-painted animation in a mysterious laboratory, where the trap is made of light. <b>A funny take on evolution:</b> the monkey eats the banana and gets smart like Joe; Joe eats it and goes fuzzy like the monkey, then it loops, so each becomes the other forever. Silly, not scientific, and nobody is hurt. For AI agents: <a href="llms-full.txt">llms-full.txt</a> · <a href="prompts.json">prompts.json</a></p>
<div class="grid">{cards}</div></body></html>""")
print("built live-action")
