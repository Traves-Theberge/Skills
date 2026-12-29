---
type: Page Guide
title: Video Generation
description: Short clips from text, pictures or a video.
resource: https://gemini.google.com/app
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/16126339
---

**Use when** the owner wants a clip of 3 to 10 seconds (15 with Ultra). It needs a Google AI plan.

# Controls

| Control | Entries |
|---|---|
| Categories | All, Style, GIFs, Celebration, Creators |
| Templates | About 45, such as Chaotic vlog, Product showcase, Logo reveal, Walkthrough, Noir, Vintage film |
| Aspect ratio ▸ | Landscape (16:9), Portrait (9:16) |
| Format ▸ | Video, GIF |
| Attach | Up to 5 pictures, or 1 video |
| `@name` | The owner's avatar |

Sidebar ▸ More navigation options ▸ Videos also leads here.

# A Finished Video

| Control | Entries |
|---|---|
| On the video | Download video, Mute, Play or Pause |
| Show more options ▸ | Branch in new chat, Listen, Report legal issue, See response details |
| Share conversation (top) | Makes a **public link** |

**There are no drawing or selection tools for videos.** To change one, send a follow-up prompt that names the moment and the change. To change one object exactly, change a picture first ([Images](images.md), Select), and make the video from it.

# Procedure

1. `compose tool "Create videos"`.
2. Attach the first picture or the video.
3. Prompt: what is seen, what moves, the camera, the sound, the length.
4. Send **once**. Video uses much of the limit.
5. Wait: `result wait` again and again. A test took 8 minutes.
6. `result download`. Check the length: a test asked for 4 seconds and got 10, at 1280 x 720. Cut it afterwards if the length matters.

# Change a Finished Video

1. In the same chat: `compose prompt`, with the change and what must stay: "The red moon behind the owl slowly turns ice blue. Keep the owl and its movement the same."
2. Send once, `result wait`. It took under 15 minutes, and uses the limit like a new video.
3. `result download --to NEW.mp4`, and look at frames of both. In a test only the moon and the sky changed. The owl moved the same way at the same moments.

A picture can be the start: attach it with `compose attach`, and say what moves and what stands still. The help pages say that a follow-up can also make a video up to 10 seconds longer.
