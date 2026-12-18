# Joe cel style (reusable)

One look for every still: hand-painted classic cel, dark ink line, flat cel shading, deep teal lab lit by amber stripes of light. `style.json` holds the parts; `../style.py` assembles a prompt for any shot; `keyframes/SH18.jpg` is the reference image you attach every time.

Use it in any image model:
1. `python3 live-action/style.py SH13` prints the full prompt and which images to attach.
2. Attach those images, paste the prompt, generate at 4:3.
3. Save the pick as `keyframes/SH13.jpg`, then run `python3 scripts/build.py`.

In Gemini, `style/gemini-style.md` records the saved Nano Banana style, if one was made.
