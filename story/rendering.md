# Rendering guide

## Global style prompt
Hand-drawn black ink cartoon, confident uneven outlines, diagonal hatching for shadows and fur, cream graph paper background, no gradients, banana yellow as the only accent color, 4:3.

## Per-shot prompt recipe
`[global style] + [framing] + [character description from storyboard.json] + [action] + [camera]`
Pass the matching image from `assets/original/` as a character or style reference for every shot.

## Pipelines
- **Animatic:** `index.html` already plays the boards on their timings.
- **2D animation:** clean up the rough boards first, then keyframe per shot. 24 fps, animate on twos.
- **AI image-to-video:** make one clean keyframe per shot, check character consistency, then animate. For the loop, use the SH01 keyframe as the last frame of SH23.
- **Comic:** one panel per shot. Put the SH18 reveal after a page turn. Optional narration over SH16: "Finally. I've got him right where I want him."

## Checks before delivery
- SH01 and SH23 match
- X ears on both characters
- Nothing in SH14 to SH17 shows who is caged
- Total length matches `storyboard.json`
