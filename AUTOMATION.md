# Daily run: YouTube links from the sheet → carousels in Google Drive → Instagram queue

A scheduled cloud session runs this every morning around 9 a.m. India time (IST). Nobody is watching, so it works alone and finishes.
`.claude/settings.json` pre-approves the Sheets, Drive upload and git steps so the run never waits for a prompt.

## Where things are
- **Sheet:** "yt-to-igcarousel", id `13webx9sr5NZX--GPqtCkWFhFayAww4CgEQp3BU1ak0o`, tab `Sheet1`.
  Column A = YouTube video URL, column B = Carousel Google Drive URL(s). Row 1 is the header.
- **Drive:** parent folder "IG Carousels", id `1s76DofRFQn3_gwk2YW26kDDFW8SjcrUU`
  (https://drive.google.com/drive/folders/1s76DofRFQn3_gwk2YW26kDDFW8SjcrUU).
- **Repo:** this one. Push straight to `main` (the user asked for no pull requests).
- **Log:** `automation/log.md`. Add one entry per run, including runs that found nothing new.

## Steps
1. Read `Sheet1!A2:B1000`. A row is **new** when column A has a YouTube URL and column B is empty.
   If no row is new, add a line "no new links" to the log, commit, push and stop. Make nothing else.
2. Set up once per session: `bash skills/insta-story-carousel/scripts/setup.sh` (prints the python to use as `PY`).
   For OCR, run `apt-get install -y tesseract-ocr` if `tesseract` is missing.
3. For each new row, in sheet order:
   1. Download it: `$PY -I skills/insta-story-carousel/scripts/fetch_video.py URL 01_youtube_videos/<slug>`
      (for Hindi, add `--langs hi-orig,hi`). If YouTube says "Sign in to confirm you're not a bot", wait 30 s and retry
      up to 3 times. If the video has no captions but burned-in subtitles, use `scripts/ocr_subtitles.py`.
      If it has neither, skip the row: put `ERROR: no transcript` in column B and log it.
   2. Read the whole transcript, then follow `skills/insta-story-carousel/SKILL.md` and `references/style-guide.md`.
   3. **How many carousels:** one per strong, separate story. A video with two or more strong stories gets 2 (at most 3).
      Weak or list-only videos get one.
   4. **Audience:** Indian viewers aged **30–60**. Very motivational, with a scroll-stopping cover.
      **Easy to read (the user's rule):** few words, big impact. Per slide: kicker ≤ 6 words, headline 2–5 words,
      one body line ≤ 8 words (never two body lines). Short sentences. Each slide ends with a small hook so people swipe.
      **The story must be complete** (4–8 slides; never cut it short; every reply needs its question, every
      character is introduced before speaking). Copy the look of `03_output/05`–`08` (rewritten this way). See `references/style-guide.md`.
   4b. **Every story leads to Krishna (the user's rule).** Videos in the sheet need not be about Krishna (any
      motivational speaker, a life story, a business lesson). Take the video's lesson and tie it to Krishna's
      teaching: the closing slides show that this is what Krishna taught Arjun, and the caption ends on Krishna's
      wisdom. Keep it honest: put words in Krishna's mouth only when they are a real Gita teaching, in easy
      Hinglish (e.g. "Karm karo, phal ki chinta mat karo" - 2.47; "Mann hi dost hai, mann hi dushman" - 6.5/6.6;
      "Jo hua, accha hua" is NOT from the Gita, don't use it). Otherwise link it as "Krishna ki seekh bhi yahi hai...".
      Never invent a quote and call it Krishna's or the Gita's. Don't name the video's speaker on the slides.
   5. **Language: always Hinglish**, even for English videos: Hindi in Roman letters (never Devanagari), the way people
      talk at home. Everyday Hindi ("subah", "darr", "pareshani") plus the English words everyone uses (phone, reply,
      tension, result). No difficult or "shuddh" words (not "pran", "agni", "parinaam", "kalpana", "dhanurdhar").
   5b. **Caption:** short. A one-line hook, 2–4 short lines of story, the lesson, one comment prompt, one share prompt,
      ~10 hashtags. **No credit line** (the user asked for none).
   6. **Visuals (one visual world per carousel):**
      - Default: one frame from the video. Frames with people go through `scripts/topframe.py` and use the `art` layout,
        so faces stay above the text. Empty atmospheric frames use the `bg` layout.
      - **Krishna pictures** (`skills/insta-story-carousel/assets/krishna-pics/`, the user's own pictures): use them
        *sparingly* so the page feels authentic. At most **one** picture per carousel, and only when the video's frames
        don't work (blurry, a TV actor playing Krishna, text all over them) or the story is a Krishna katha that suits
        the `scene` layout. Check `automation/log.md` and don't reuse a picture used in the last 5 carousels.
        Pictures #6 and #8 are not in the repo and must never be used.
      - Never use the user's personal photos. Never use AI-generated art.
   7. Build each carousel in `03_output/<nn>-<slug>/` (next free number) with `spec.json`, `script.md`, `caption.md`.
      Open `_preview.jpg` and fix any overlap before going on (see SKILL.md §5).
   8. **Upload to Drive exactly what gets posted** (do step 10 first, so `ig/` exists). No Google Docs.
      Parent folder: "KARM PAATH - latest style", id `1nEgyr0Wc1Ag3A5nhPd6raznB13MKfkYo`. Make one folder per
      carousel in it, named `<YYYY-MM-DD today, IST> · <nn> <Carousel title>` (e.g. `2026-12-22 · 07 Kya Ye Sach Mein Hua`).
      Upload `ig/01.jpg` … (`image/jpeg`) and `ig/caption.txt` (`text/plain`; the caption without its `# ...` heading:
      write it first). Use Google Drive `create_file` with `disableConversionToGoogleType: true`, and pass the file as
      a reference instead of typing base64: `base64Content: "sha256:<sha256sum of the file>:<absolute path>"`.
      **Never upload Reels (`ig/reel.mp4`) to Drive** (the user's choice): they are on GitHub, and the evening run links them.
   9. Put the folder link(s) in column B of that row, comma-separated if there are several:
      `https://drive.google.com/drive/folders/<id1>, https://drive.google.com/drive/folders/<id2>`.
   10. **Queue it for Instagram:** `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py prepare 03_output/<nn>-<slug>`
       (writes `ig/01.jpg`…), then make the Reel: `$PY -I skills/insta-story-carousel/scripts/make_reel.py 03_output/<nn>-<slug>`
       (writes `ig/reel.mp4`, silent: the user adds music in the Instagram app). Both must be pushed (step 4).
       **Reels are drawn natively in 9:16** (`reel_frames.py`), not from the carousel slides: set `"reel_art"` in
       spec.json to the FULL, uncropped source picture (the original video frame or Krishna picture, not the cropped
       `bg_*.png`), so it is never cut. If that picture has a channel logo at an edge (e.g. NETFLIX), add
       `"reel_trim": [left, top, right, bottom]` in pixels to drop just that strip. Reels never show SWIPE or arrows. Everything that matters (logo, picture, text) stays inside Instagram's safe area
       (`SAFE_*` in reel_frames.py: clear of the top bar, the right-side like/comment/share/save buttons and the
       bottom caption area); only the blurred background fills the whole screen.
       Each frame stays long enough to read (`reading_time` in make_reel.py: ~6 s a frame by word count,
       soft 0.6 s fades, last frame +2 s; a Reel runs ~35-55 s). Don't shorten it.
       Check `ig/_reel_frame01.jpg` … before pushing.
       The KARM PAATH logo is stamped on every slide automatically (top-left, same place on every image and Reel).
4. Commit everything (carousels, `ig/` JPEGs, transcripts, log; video files are git-ignored) and push to `main`.
   **Only after the push succeeds**, add one row per new carousel to the sheet tab `Post queue`
   (A folder name, B Drive link, C `queued`, F `queued` — but **every second new story is Reel-only**: C `skip (Reel only)`,
   F `queued`, and its Reel is made with `make_reel.py <folder> --music` so it has flute music; keep about half the
   unposted stories of each kind; see `POSTING.md` for all columns). The posting runs (see `POSTING.md`) post them. If the push fails,
   add the rows with status `needs push` instead and say so in the summary.
5. End with a short summary: which rows you did, carousel titles, Drive links, and anything skipped and why.

## Weekly trend check (Mondays only)
Before step 1 on Mondays, spend a few minutes on what's working right now for Indian devotional/motivational pages:
web-search recent articles about Instagram trends in India (Reels formats, hooks, hashtags) and the festivals and
observances of the next 2 weeks (Ekadashi, Janmashtami, Gita Jayanti, Navratri, Diwali, ...). Write 5–10 short
bullet points to `automation/trends.md` (newest on top, dated) and use them when choosing stories, hooks, captions
and hashtags that week. Never copy another page's content.

## Guardrails
- In Drive, only create folders and upload files. Never move, rename or delete anything: those actions stop the
  unattended run with an approval prompt, and the user wants the run fully automatic.
- Only touch rows whose column B is empty. Never change column A or other rows.
- If a step fails for one video, log it, put `ERROR: <short reason>` in column B, and go on with the next video.
- Stay faithful to what the speaker says. Don't invent quotes.
