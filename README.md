# YouTube → Instagram Carousel

Turns motivational YouTube videos into Instagram carousels for a **30–45 year-old audience**, structured with the **AIDA** framework.

## Folders

| Folder | What goes in it |
|---|---|
| `01_youtube_videos/` | One subfolder per video: transcript/subtitles, metadata and frames. Video files are not in the repo: download them again from the link. |
| `02_references/` | Instagram carousel links (`links.md`) plus saved screenshots and notes on design and storytelling patterns. |
| `krishna-pics/` | Krishna pictures for the Krishna series. #6 and #8 carry other artists' watermarks, so they are not in the repo. |
| `tools/` | `cutout.swift` (Apple Vision background removal; compile with `swiftc`), `make_cover.py`, `clean_frame.py` (grabs a frame and removes burned-in subtitles), `build_carousel.py` (renders a whole carousel from `spec.json`). |
| `skills/` | `insta-story-carousel/`: this workflow as a Claude skill (the source). `share/insta-story-carousel-share/` holds the friend README. The `.skill` file and the share `.zip` are rebuilt locally and are not in the repo. |
| `03_output/` | One subfolder per carousel: the final slide images (`01.png`, `02.png`, …), the caption, and the copy. |

## Workflow

1. **Download**: `/opt/homebrew/bin/yt-dlp` (the venv copy is too old for YouTube) saves the video, its subtitles and its metadata into `01_youtube_videos/<video-slug>/`.
2. **Extract**: read the transcript and pull out the core message, the strongest quotes and the practical lessons.
3. **Pick a format**: choose a format (A–D) from [`02_references/STYLE_GUIDE.md`](02_references/STYLE_GUIDE.md) and follow its fonts, layout and slide-to-slide flow.
4. **Write the copy (AIDA)**: draft the slide-by-slide script.
5. **Design**: render the slides at 1080×1350 (4:5 portrait) into `03_output/<carousel-slug>/`.
   - Slide 01 is a curiosity cover with SWIPE. No personal photos.
   - One visual world: the video's own frames, or one picture across all slides with drawn props (`tools/scene.py`).
6. **Caption**: write the caption, a CTA and hashtags in `caption.md`.

## AIDA slide structure (4–6 slides, one continuous story)

| Stage | Slides | Purpose |
|---|---|---|
| **Attention** | 1 | A scroll-stopping hook that speaks to a 30+ pain point ("You're not behind. You're just tired of starting over.") |
| **Interest** | 2 | Name the struggle and why it's common at this life stage: career plateaus, family pressure, health, "is it too late?" |
| **Desire** | 3–4 | The video's key insights, turned into concrete shifts and small actions that fit a busy adult life. |
| **Action** | last | One clear next step today, then a CTA: save, share with someone who needs it, follow. |

## Audience and tone (30–45)

- Respectful and grounded. No hustle-bro hype or "grind 24/7".
- Acknowledge real constraints: job, kids, parents, money, energy.
- Practical over abstract: every insight ends in something they can do.
- Message: it's not too late, and consistency beats intensity.
- Short lines that are easy to read, one idea per slide.
