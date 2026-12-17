# Instructions for AI agents

This repository is a complete brief for rendering **Joe and the Mischievous Monkey**, a looping wordless cartoon, in any medium (2D animation, AI video, motion comic, print comic, game cutscene).

## Read in this order
1. `story/story.md`: premise, loop logic, what the audience must and must not know
2. `story/characters.md`: canonical designs, with the artist's drawings
3. `data/storyboard.json`: **source of truth** for shots, timing, camera and sound
4. `story/rendering.md`: pipelines and prompt recipe

One-file version for a model context: `llms-full.txt`. It has all the text above; load the images from `assets/` as well.

## Rules
- Files in `assets/original/` are the artist's drawings. They define the look. Do not overwrite them.
- Files in `assets/rough/` are machine-made placeholders for composition only. Do not copy their stick-figure style; redraw in the style of the originals. (`hand-and-peel.svg` is an original drawing with a placeholder peel added.)
- No dialogue. Sound and picture carry the story.
- SH22 must match SH01 exactly so the video loops.
- Do not reveal that Joe is inside the cage before SH18.
- After editing `data/storyboard.json`, run `python3 scripts/build.py`. Do not hand-edit `index.html`, `STORYBOARD.md` or `llms-full.txt`.
