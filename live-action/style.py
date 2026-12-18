#!/usr/bin/env python3
"""Reusable art style for the cel edition.

  python3 live-action/style.py SH13        # print the prompt and the images to attach
  python3 live-action/style.py --all       # write style/prompts/SHxx.txt for every shot
  from style import prompt; prompt("SH13") # use from code

The look lives in style/style.json (edit once, every prompt follows). Shot content
comes from prompts.json. Attach the reference images the script lists, because the
words alone do not keep Joe and the monkey consistent.
"""
import json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
ST = json.loads((HERE/"style/style.json").read_text())
SHOTS = json.loads((HERE/"prompts.json").read_text())["shots"]

def style_line():
    s = ST
    return (f"{s['medium']}, matching the attached reference image: {s['line']}, {s['shading']}, "
            f"{s['background']}, {s['light']}, {s['mood']}, {s['aspect']} aspect ratio.")

def scene(shot_id):
    """The shot-specific text, without the style preamble stored in prompts.json."""
    text = SHOTS[shot_id]["image_prompt"]
    return re.split(r"4:3 aspect ratio\.\s*", text, 1)[-1].strip()

def refs(shot_id):
    """Reference images to attach: the style image, plus SH01 for floor shots."""
    out = [ST["reference_image"]]
    t = scene(shot_id).lower()
    if "matching sh0" in t or "floor level" in t: out.append("keyframes/SH01.jpg")
    return out

def prompt(shot_id):
    return f"{style_line()} {scene(shot_id)} Avoid: {ST['negative']}."

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--all"]:
        d = HERE/"style/prompts"; d.mkdir(exist_ok=True)
        for k in SHOTS:
            (d/f"{k}.txt").write_text(prompt(k)+"\n\nAttach: "+", ".join(refs(k))+"\n")
        print("wrote", len(SHOTS), "prompts to", d)
    elif len(a) == 1 and a[0] in SHOTS:
        print(prompt(a[0])); print("\nAttach:", ", ".join(refs(a[0])))
    else:
        sys.exit(__doc__)
