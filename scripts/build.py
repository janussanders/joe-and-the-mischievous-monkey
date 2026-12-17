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
play = json.dumps([[s["art"], s["duration_s"], s["action"]] for s in S])
(R/"index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{e(D['title'])}</title>
<style>body{{font:15px/1.5 system-ui,sans-serif;background:#161514;color:#eee;max-width:1100px;margin:auto;padding:24px}}
a{{color:#e8c84a}}.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}}
figure{{margin:0;background:#232120;border-radius:8px;overflow:hidden}}img{{width:100%;aspect-ratio:4/3;object-fit:contain;background:#000}}
figcaption{{padding:10px 12px}}figcaption p{{margin:4px 0}}i{{color:#aaa}}
#player{{max-width:640px}}button{{font:inherit;padding:6px 18px}}</style></head><body>
<h1>{e(D['title'])}</h1>
<p>A looping wordless cartoon by {e(D['creator'])}. For AI agents: <a href="llms-full.txt">llms-full.txt</a> · <a href="data/storyboard.json">storyboard.json</a></p>
<h2>Animatic</h2><div id="player"><img id="f" src="{S[0]['art']}" alt=""><p id="c">{e(S[0]['action'])}</p><button id="b">Play</button></div>
<h2>Storyboard</h2><div class="grid">{cards}</div>
<script>const S={play};let i=0,t=null;const f=document.getElementById("f"),c=document.getElementById("c"),b=document.getElementById("b");
function show(){{f.src=S[i][0];c.textContent=S[i][2];t=setTimeout(()=>{{i=(i+1)%S.length;show()}},S[i][1]*1000)}}
b.onclick=()=>{{if(t){{clearTimeout(t);t=null;b.textContent="Play"}}else{{b.textContent="Pause";show()}}}};</script>
</body></html>""")
print("built", len(S), "shots", D["format"]["total_s"], "s")
