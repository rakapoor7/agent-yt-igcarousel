# Daily run: YouTube links from the sheet → carousels in Google Drive → Instagram queue

A scheduled cloud session runs this every morning around 8:34 a.m. India time (IST). Nobody is watching, so it works alone and finishes.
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
   If no row is new, do step 2 (setup) and step 3b (voiceover Reels must still be kept ready), then log "no new links",
   commit, push and stop.
2. Set up once per session: `bash skills/insta-story-carousel/scripts/setup.sh` (prints the python to use as `PY`).
   For OCR, run `apt-get install -y tesseract-ocr` if `tesseract` is missing.
3. For each new row, in sheet order:
   1. Download it: `$PY -I skills/insta-story-carousel/scripts/fetch_video.py URL 01_youtube_videos/<slug>`
      (for Hindi, add `--langs hi-orig,hi`). If YouTube says "Sign in to confirm you're not a bot", wait 30 s and retry
      up to 3 times. If the video has no captions but burned-in subtitles, use `scripts/ocr_subtitles.py`.
      If it has neither, skip the row: put `ERROR: no transcript` in column B and log it.
   2. Read the whole transcript, then follow `skills/insta-story-carousel/SKILL.md` and `references/style-guide.md`.
   2b. **Pick the most effective story (the user's rule: be strategic).** A video has many lessons; choose the one
      that will touch Indian viewers aged 30–60 most deeply and get shared. Score candidates as in
      `references/voiceover.md` ("Choose the story first") and log the pick with its score. Weak videos may give
      no carousel at all: then put `skipped: no strong story` in column B instead of making a weak one.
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
      **Never upload Reels (`ig/reel.mp4`) to Drive** (the user's choice): they are on GitHub, and the evening run posts them.
   9. Put the folder link(s) in column B of that row, comma-separated if there are several:
      `https://drive.google.com/drive/folders/<id1>, https://drive.google.com/drive/folders/<id2>`.
   10. **Queue it for Instagram:** `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py prepare 03_output/<nn>-<slug>`
       (writes `ig/01.jpg`…). The KARM PAATH logo is stamped on every slide automatically. Carousels don't get a
       silent Reel any more: Reels are voiceover Reels (step 3b).
3b. **Voiceover Reels: keep 2 ready ahead (one is posted every evening, automatically).** Count `Post queue` rows whose
   F is `queued` and whose folder has `voiceover.json` + `ig/voice/`. While fewer than 2, make one more, in this order:
   (1) the oldest queued row without a voiceover (rows 3+ in the sheet: their lesson is already written), then
   (2) today's new stories. Follow `skills/insta-story-carousel/references/voiceover.md` exactly: a DIVINE story
   (Krishna, Arjun, Kurukshetra, the Gita) carrying that story's lesson, never an everyday example; Krishna speaks only
   real Gita verses; pause only where the meaning pauses; 80–95 words; words pop in as they are spoken.
   Write `voiceover.json` and `reel_caption.md` (the Reel's own caption; never overwrite the carousel's `caption.md`), run
   `voice_reel.py`, check frames, and add the picture to `automation/log.md`. Its note in column I: "voiceover Reel ready".
   A voiceover Reel's story must not be the same as the carousel posted that day (the evening run checks this).
   If ElevenLabs refuses (credits/quota/401): make no more Reels today, log it, say so in the summary.
4. Commit everything (carousels, `ig/` JPEGs, transcripts, log; video files are git-ignored) and push to `main`.
   **Only after the push succeeds**, add one row per new carousel to the sheet tab `Post queue`
   (A folder name, B Drive link, C `queued`, F `queued`; see `POSTING.md` for all columns). F is posted only once the
   story has a voiceover Reel (step 3b). The posting runs (see `POSTING.md`) post them. If the push fails,
   add the rows with status `needs push` instead and say so in the summary.
5. End with a short summary: which rows you did, carousel titles, Drive links, and anything skipped and why.

## Weekly trend check (Mondays only)
Before step 1 on Mondays, spend a few minutes on what's working right now for Indian devotional/motivational pages:
web-search recent articles about Instagram trends in India (Reels formats, hooks, hashtags) and the festivals and
observances of the next 2 weeks (Ekadashi, Janmashtami, Gita Jayanti, Navratri, Diwali, ...). Write 5–10 short
bullet points to `automation/trends.md` (newest on top, dated) and use them when choosing stories, hooks, captions
and hashtags that week. Never copy another page's content.

## Weekly performance check (Mondays, with the trend check)
Read the last 14 days of posts: `GET /17841457983995916/media?fields=caption,media_type,like_count,comments_count,timestamp,permalink`
(views/reach/saves need the `instagram_manage_insights` permission; use them if the token has it). Write in
`automation/trends.md` which topics, hooks and formats got the most likes and comments, and which got the least.
Prefer what works when picking stories that week; stop making what keeps failing.

## When something fails (no one is watching)
- Instagram error: the posting script retries, then the run fixes what it can (POSTING.md step 6); a failed item is
  marked `ERROR: <Instagram's message>` and retried by the next run (afternoon / evening / next day). Never double-posts.
- Token expired or no permission (code 190, 10, 200): stop and say clearly in the summary that the user must make a
  new token. ElevenLabs out of credits / 401: make no Reels, say so in the summary.
- YouTube refuses a download: retry 3 times; then `ERROR: <reason>` in column B and go on with the next link.
- Push to GitHub fails: retry; then queue rows as `needs push` and say so. Every failure goes in `automation/log.md`
  and in the run's final summary (which reaches the user's phone).

## Guardrails
- In Drive, only create folders and upload files. Never move, rename or delete anything: those actions stop the
  unattended run with an approval prompt, and the user wants the run fully automatic.
- Only touch rows whose column B is empty. Never change column A or other rows.
- If a step fails for one video, log it, put `ERROR: <short reason>` in column B, and go on with the next video.
- Stay faithful to what the speaker says. Don't invent quotes.
