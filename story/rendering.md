# Rendering guide

## Global style prompt
Hand-drawn black ink cartoon, confident uneven outlines, diagonal hatching for shadows and fur, cream graph paper background, no gradients, banana yellow as the only accent color, 4:3.

## Per-shot prompt recipe
`[global style] + [framing] + [character description from storyboard.json] + [action] + [camera]`
Pass the matching image from `assets/original/` as a character or style reference for every shot.

## Keyframe prompts
Each shot that lacks finished art has an `image_prompt` and `references` in `data/storyboard.json` (also shown in `STORYBOARD.md` and on the storyboard page).

1. Attach the reference images with the prompt. Use the shot's rough board in `assets/rough/` as a composition guide.
2. Save the result as `assets/keyframes/SHxx.png` (or `.jpg`), then run `python3 scripts/build.py`. The page and animatic pick it up.
3. Render SH01 once. SH23 reuses the same file, so the loop matches exactly.
4. Check the lettering on the MASTER KEY tag; image models often garble text.

Shots without a prompt (SH02, 03, 05, 07 to 10) use the artist's drawing as the keyframe.

## Motion prompts (image to video)
Every shot has a `motion_prompt` and a `keyframe_role` in `data/storyboard.json`.

- **start:** give the keyframe as the first frame. **end:** give it as the last frame (SH18 pull-back, SH23 loop).
- SH23 ends on the SH01 keyframe. The film opens on SH02 and SH01 is the third shot, so SH23 echoes it and then loops back to SH02.
- Video tools often offer only set clip lengths. Generate at least `duration_s`, then trim.
- Before animating the artist's drawings (SH02, 03, 05, 07 to 10), make a clean copy without handwritten captions, initials or tape.
- Add sound in the edit from the `sound` field; do not ask the video model for it.
- If the linework melts or shifts, shorten the clip and reduce the motion.

## Pipelines
- **Animatic:** `index.html` already plays the boards on their timings.
- **2D animation:** clean up the rough boards first, then keyframe per shot. 24 fps, animate on twos.
- **AI image-to-video:** make one clean keyframe per shot, check character consistency, then animate. For the loop, use the SH01 keyframe as the last frame of SH23.
- **Comic:** one panel per shot. Put the SH18 reveal after a page turn. Optional narration over SH16: "Finally. I've got him right where I want him."

## Checks before delivery
- SH01 and SH23 match
- X ears on both characters
- Nothing in SH14 to SH17 shows who is inside the gazebo
- Total length matches `storyboard.json`
