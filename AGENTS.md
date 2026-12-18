# Instructions for AI agents

This repository is a complete brief for rendering **Joe and the Mischievous Monkey**, a looping wordless cartoon, in any medium (2D animation, AI video, motion comic, print comic, game cutscene).

## Read in this order
1. `story/story.md`: premise, loop logic, what the audience must and must not know
2. `story/characters.md`: canonical designs, with the artist's drawings
3. `data/storyboard.json`: **source of truth** for shots, timing, camera and sound
4. `story/rendering.md`: pipelines and prompt recipe

One-file version for a model context: `llms-full.txt`. It has all the text above; load the images from `assets/` as well.

## Rules
- Files in `assets/original/` are the artist's drawings. They define the look of the characters. Do not overwrite them. Some show barred cages from an early draft: draw the Puzzle Gazebo instead.
- Files in `assets/rough/` are machine-assembled rough boards: the artist's linework (`assets/cutouts/`) plus drawn additions. Use them for composition and continuity; the originals win on style. (`hand-and-peel.jpg` is an original drawing with a peel added.) Regenerate with `python3 scripts/draw.py` (macOS and Google Chrome).
- Rendered keyframes go in `assets/keyframes/SHxx.png`; see `story/rendering.md`.
- `live-action/` is a separate classic cel-animation edition, set in a lab with a trap made of light (see `live-action/README.md`, which overrides the gazebo there). Keep every edition playful: no suffering or captivity (see `story/story.md`). The rules about ink style do not apply there; story, timing and sound still do.
- `play/index.html` is a one-room platformer prototype built from the ink cutouts. Run it from a local server at the repo root.
- No dialogue. Sound and picture carry the story.
- The film opens on SH02 and loops from SH23 back to it. SH23 must match SH01 exactly (the hand echo).
- Do not reveal that Joe is inside the gazebo before SH18.
- After editing `data/storyboard.json`, run `python3 scripts/build.py`. Do not hand-edit `index.html`, `STORYBOARD.md` or `llms-full.txt`.
