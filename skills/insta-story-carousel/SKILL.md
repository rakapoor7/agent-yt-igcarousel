---
name: insta-story-carousel
description: Turn a motivational YouTube video (English speeches, or Hindi Krishna Vani / devotional stories) into a short, story-driven Instagram carousel of 4–6 slides at 1080x1350, with one continuous story, one visual world, big Futura headlines, and Hinglish for Hindi audiences, plus a script and caption. Use this whenever someone shares a YouTube link and wants an Instagram carousel, IG post, slides or swipe post from it; asks for a "Krishna carousel", "Krishna Vani post" or "motivational carousel"; wants more carousels from the bundled Denzel or Krishna videos; or wants carousels "in the same style" as the examples, even if they don't say the word "skill".
---

# Story carousels from YouTube videos

You turn one video into **one short story told across 4–6 slides** that people read to the end and save. The style is fixed and proven (see the examples). Your creative work is picking the right story, writing a tight chain of slides, and staging one visual world for it.

Bundled with this skill:
- `scripts/`: setup, download, frame tools and the renderer.
- `assets/krishna-pics/`: 15 Krishna pictures.
- `assets/cat_walk.png`: a cat silhouette prop.
- `assets/examples/`: 4 finished carousels, each with spec, script, caption and preview.
- `references/`: style guide, Krishna rules, spec keys, a story bank and transcripts.

Below, `SKILL` means this skill's folder.

## 0. Set up (once per machine)
```bash
bash SKILL/scripts/setup.sh            # creates ./.carousel-venv and prints its python
```
Use the printed python (call it `PY`) for every script below, with `-I` (isolated mode).
- Needs Python 3.10 or newer.
- ffmpeg is installed automatically if it's missing.
- The look was designed on macOS: the fonts are Futura and Avenir Next. Elsewhere the scripts fall back to similar fonts and print a note. Tell the user if that happens.

## 1. Get the video and understand it
```bash
$PY -I SKILL/scripts/fetch_video.py "<youtube url>" videos/<slug>                  # video + captions + transcript.md
$PY -I SKILL/scripts/fetch_video.py "<url>" videos/<slug> --langs hi-orig,hi       # Hindi videos
```
- Read `transcript.md` in full.
- If the video is one already in `references/story-bank.md`, start there. It lists the stories already made and the ones still unused, with timestamps.
- If YouTube rate-limits the captions (HTTP 429), wait a minute and retry with a single language.

## 2. Pick ONE story
- Choose a moment with a **twist, reveal or contrast** (a rejection that later pays off; two people, one event, opposite fates) and **one lesson**.
- A list of tips is not a story.
- If the user has an angle in mind, use it.
- Stay faithful to what the speaker actually says, and invent nothing.

## 3. Write the chain (read `references/style-guide.md` first)
- **4–6 slides.** Every slide opens by picking up the previous one, and one key word runs through all of them.
- Each slide = `kicker` (lead-in) + `big` (the beat, 1–2 lines, the second line amber with `*`) + `body` (1–2 short lines, often ending in "…").
- Slide 1 is a curiosity hook with an open loop, plus `"swipe": "SWIPE"`.
- The last slide turns the lesson to the reader, plus a `cta`.
- **Language: Hinglish for every carousel, even English videos** (Hindi in Roman letters: "Wo ruka nahi"), with simple everyday Hindi words over English ones ("subah" not "morning"). Read `references/krishna-series.md`.
- Check: read only the slide text in order. It should sound like one paragraph. If any slide could stand alone as a quote, rewrite it.

## 4. Choose ONE visual world
- **English speech videos:** find one atmospheric frame with no people.
  ```bash
  $PY -I SKILL/scripts/contact_sheet.py videos/<slug>/video.mp4 sheet.jpg --every 20
  $PY -I SKILL/scripts/grab_frame.py videos/<slug>/video.mp4 253 carousels/<slug>/bg.png   # cleans subtitles
  $PY -I SKILL/scripts/grab_frame.py ... --erase 820,540,120,300                              # also erases a person
  ```
  Look at the sheet and the grabbed frame before using them. Then use the same `bg` on every slide, moving `pan`, `zoom` and `light` across the slides.
- **Krishna / devotional stories:**
  - Use one picture from `assets/krishna-pics/`, usually `lordkrishna3.jpeg`, since the scene system is tuned for it.
  - Use `scene` slides: silhouette props (cat, palace doors shut or open) plus a mood tone per slide.
  - Use a `split` cover and a `split` last slide.
  - Details are in `references/krishna-series.md`. Don't use the video's own frames if it shows a TV actor.
- **No usable frames:** use one public-domain artwork as `art` slides.

## 5. Build and look
Write `carousels/<slug>/spec.json`. Copy the nearest example from `assets/examples/*/spec.json` and change it. All keys are listed in `references/spec-reference.md`.
```bash
$PY -I SKILL/scripts/build_carousel.py carousels/<slug>/spec.json    # writes 01.png… and _preview.jpg
```
**Always open `_preview.jpg` and look at it yourself** before showing the user. Check that:
- no text overlaps another line, the arrow or the CTA;
- the key figure (Krishna's head and hands, the props) sits clear of the text;
- nothing important is hidden;
- small text didn't shrink a lot. If it did, shorten the line instead.

Fix the spec and rebuild until it's clean. View single slides at full size when something looks off.

## 6. Finish
Write `script.md` (each slide's copy, its AIDA stage, and why it works) and `caption.md`. The caption should:
- retell the story in 5–7 short lines;
- give the lesson;
- add a save / share / comment prompt;
- end with 5–10 hashtags.

Write it in Hinglish (always, whatever the video's language). Copy the format from the examples. Then show the user the preview, and ask what to change.

## When the user gives feedback
They are the editor. Change what they ask, then check the change still respects the house rules. If a request would break one (for example "add 10 more slides"), say what the rule protects and suggest an alternative. Do it their way if they insist.
