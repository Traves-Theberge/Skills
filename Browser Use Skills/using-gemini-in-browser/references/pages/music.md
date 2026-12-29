---
type: Page Guide
title: Music Generation
description: Songs and sound tracks.
resource: https://gemini.google.com/app
status: draft
generated: { by: claude-code/claude-opus-5-6, at: "2026-12-27" }
stale_after: "2027-02-01"
sources:
  - resource: https://support.google.com/gemini/answer/16901237
---

**Use when** the owner wants a track: short (about 1 minute) or full (2 to 3 minutes, with a deeper model).

# Controls

| Control | Entries |
|---|---|
| Categories | All, Celebration, Creators |
| Templates | About 25, each with a Play preview: Background music, Brand jingle, Intro music, Soundscape, Ringtone, Speech to song and more |
| Length ▸ | Short, Standard |
| Vocals ▸ | Custom (from the prompt), Vocals on, Instrumental |
| Genre ▸ | Custom, Pop, Hip-hop & rap, Rock, K-pop, Latin, Electronic, R&B, Country, Afrobeats, Reggae, Jazz & blues, Classical, Folk, Lo-fi, Acoustic, Cinematic, Ambient |
| On the track | Play, Mute, Download music ▸ Video (audio with cover art), Audio only (MP3) · Share music (**public link**) |
| Show more options ▸ | Branch in new chat, Listen, Report legal issue, See response details. No download here |

# Procedure

1. `compose tool "Create music"`, then the model for a full track.
2. Length, vocals, genre.
3. Prompt: mood, instruments, tempo, words to sing.
4. `compose send`, `result wait`: about a minute.
5. `result download` saves the MP3. `result download Video` saves the film with the cover.

Every track carries a hidden mark that says it was made by AI.
