---
type: Page Guide
title: Image Generation and Editing
description: New pictures, picture edits and ready-made styles.
resource: https://gemini.google.com/image
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/14286560
---

**Use when** the owner wants a picture. **Not** for exact text, charts or diagrams: use [Canvas](canvas.md).

# Controls

| Control | Does |
|---|---|
| Category buttons | Featured, Holiday, Restyle, Design, Visualize, By creators, Animate. They change the row of templates |
| Restyle | About 40 photo looks: Blue hour, Instant camera, Monochrome, Motion blur, Low poly, Remove background, VHS, Tarot card, camera angles |
| Design | Print and lettering: Woodcut emblem, Riso stack, Matchbox, Zine wash, Stippled, Deco crest, Systematic grid |
| Visualize | Materials and scenes: Glass prism, Greenhouse, Gummy, Velvet frost, Flat lay, Create character, Art toy, Macro |
| Holiday, By creators | Seasonal styles; styles by named artists, each with an About button |
| Animate | Short films from a picture: Film burn, Wigglegram, Cross-stitch, Zoom out, Clones, Laser eyes, Kaleidoscope. **They use the video limit** |
| Image templates | Start with an idea or photo, about 28 ready styles (such as Lace, Cyanotype, Y2K stickers), and Create your own style |
| Upload a photo | Adds a picture to a template |
| Box "Describe your image" | The prompt |
| Input menu (+) | The same as in Chat |
| Deselect Create images | On from the start here. Pressing it leaves this page's mode |
| On an attached picture | Edit image · Remove NAME |

The model button works here as in Chat.

# Shape, Size and Format

Aspect ratio ▸ 1:1, 9:16, 3:4, 4:3, 16:9 · Format ▸ Image, GIF · Resolution ▸ 1K, 2K. They count for the **next** picture. They can be there before the first one: look with `tab state`.

# Changing a Finished Picture

**Edit image** opens the **tools editor**, on finished and on attached pictures. A second editor, for marking, opened once and never again, and we don't know why. To mark a place, draw on a copy with `mark file`: that always works. The picture viewer in Library has no edit.

| The change | Use | Why |
|---|---|---|
| One thing that has a name | `edit object WORD delete`, `recolor RRGGBB` or `say FILE` | Gemini finds the object. Nothing has to be drawn |
| One **place** that is hard to name | `mark file`, attach, prompt, send | The marks show where |
| Something to remove that `edit objects` doesn't list | `edit erase X,Y X,Y...` | Paints over it |
| The whole picture | `edit say FILE`, `edit restyle STYLE`, `edit resize SHAPE` | |
| Movement | `mark animate` | A video that starts with the picture |

Every applied change makes a new picture, and uses the limit.

## Marks on a Copy

1. `result download`, or take the owner's file.
2. `mark file IN OUT.jpg 'ring 0.5,0.155 0.17,0.07 green' 'note 0.35,0.03 blue eyes green' 'line 0.44,0.055 0.47,0.115 green'`. All numbers are parts of the width and height, from 0 to 1. A ring has its middle, then its size. The last word of a mark is its colour, so end each one with it: `note 0.35,0.03 emerald green blue` writes "emerald green" in blue. Use a colour that is neither in the picture nor in the change, and `.jpg`: a 6 MB PNG didn't finish uploading.
3. **Look at OUT.** The ring must hold the whole thing, and the note must not cover it.
4. `tab open image`, `compose attach OUT.jpg`, then the prompt, with the colour of your marks for COLOUR: "The COLOUR ring, line and note are instructions, not part of the picture. [The change] inside the COLOUR ring. Change nothing else, and remove every COLOUR mark and the text."
5. Send once, wait, `result download --to NEW.jpg`.
6. `mark compare IN NEW.jpg` says where they differ. Then look at both. The answer comes in Gemini's own size (680 x 680 became 2048 x 2048): scale it back if the size matters.

On a sheet of nine animals, this changed only the eyes of the marked one, and every mark was gone.

## Marking Editor

Only if `mark open` says OK.


Sketch tool · Text tool · seven colours (black, red, yellow, green, blue, purple, white) · Undo, Redo, Done · Describe your edit · Send edit prompt · Animate image · Share image · Copy image · Download full size · More options · Close

1. `mark open`.
2. `mark ring 0.83,0.80 0.15,0.09 yellow`: the middle, then width and height. Choose a colour that isn't in the picture.
3. `mark note 0.70,0.70 "gold eyes" yellow`, beside the ring and not on it.
4. `mark show FILE.png`, and **look at it**. `mark undo` takes one mark back.
5. Write the text: what the marks mean, what changes, "Change nothing else, and remove the marks".
6. `mark send FILE` once, `result wait`, `result download`. The answer is a new picture in the chat.

## Tools Editor

| Tool | Has |
|---|---|
| Select | The objects by name. For one: Delete, Recolor (two colours, or a custom one), a text field, Add image, Back to options |
| Erase | Brush size 12 to 64, then Apply Erase |
| Resize | Landscape, 4:3, Square, 3:4, Portrait |
| Restyle | Styles under For you and Effect, and Remove background |
| Describe your edit | Free text. The send button beside it has no name |
| Add image ▸ | Upload images, Google Photos |
| Prompt in chat, Undo, Redo | |
| More options ▸ | Share, Copy, Download, Good response, Bad response, Report legal issue |

1. `edit open`, then `edit objects` to see the names. They are **new for every picture**: use a word, such as `wolf`.
2. Apply one change. The command waits until the picture is another one. It takes 20 to 40 seconds.
3. `edit undo` if it is wrong. `edit save` prints the path. `edit close`.

## Check Every Change

Open the saved file and look at it. Compare it with the one before: everything else must be the same.

# Procedure

1. `tab open image`. The tool is on already.
2. A template, only if asked for a style.
3. Attach reference pictures. Say in the prompt what each one is for.
4. Prompt: subject, style, shape ("square", "vertical 9:16"), background, what must not be in it.
5. Many small pictures: ask for **one sheet** in a grid with plain gaps, and cut it afterwards. It costs one picture.
6. Send once, wait, then `result download`.
7. Open the file. Check the size, and look at it.

# Limits

4 pictures a prompt, 10 with Pro or Ultra. Downloads are 1K without a plan, 2K with one. When the day's limit is used up, stop and say so.

To change a picture later: open it in [Library](library.md), then Chat.
