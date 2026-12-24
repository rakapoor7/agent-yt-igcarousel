# Posting run: the next queued carousel or Reel → Instagram (@karmpaath)

Scheduled cloud sessions run this three times a day. Nobody is watching: work alone and finish.
**Every day: one carousel (morning) + one voiceover Reel (evening), both posted automatically.**
- **Morning run (about 7:25 a.m. IST): carousel.** Post the next queued carousel.
- **Afternoon run (about 1:15 p.m. IST): carousel catch-up only.** If no carousel was posted today (IST), post it now.
  No Reel in the afternoon (the user wants one Reel a day, in the evening).
- **Evening run (about 8:47 p.m. IST): (1) carousel catch-up, then (2) post today's voiceover Reel automatically**
  (see "Evening voiceover Reel" below). The Reel has its voice (Viraj) and flute music built in: nobody adds music.

**Goal: one carousel and one voiceover Reel every day, never the same story twice.** If no row's column E has today's
date (IST), the afternoon run posts the carousel, and the evening run does it too (before its Reel) if the afternoon
also failed. If today's carousel is already up, the catch-up parts post nothing.

## Where things are
- **Queue:** sheet "yt-to-igcarousel" (id `13webx9sr5NZX--GPqtCkWFhFayAww4CgEQp3BU1ak0o`), tab `Post queue`.
  One row per story. Columns: A folder in `03_output/`, B Drive link,
  C carousel status (`queued` / `posting` / `posted` / `ERROR: …`), D carousel link, E carousel posted at (IST),
  F Reel status (`queued` / `posting` / `posted` / `ERROR: …`; old rows may say `ready`), G Reel link,
  H Reel posted at (IST), I note, J (old: caption to copy).
  A row's Reel is a **voiceover Reel** when `03_output/<folder>/voiceover.json` and `ig/voice/` exist (made by
  `voice_reel.py`, see AUTOMATION.md). Rows with C `skip (voice Reel only)` are Reel-only stories (no carousel).
- **Token:** none in the repo. The environment's network proxy adds it to requests to `graph.facebook.com`.
- **Script:** `skills/insta-story-carousel/scripts/publish_instagram.py` (account @karmpaath is built in).

## Steps
1. `git pull` on main (the repo is public, so cloning needs no login). Set up python:
   `bash skills/insta-story-carousel/scripts/setup.sh` and use the python it prints as `PY`.
2. Read `Post queue!A2:J500`. **Catch-up runs (afternoon, and the carousel part of the evening run):** if any row's
   column E starts with today's date (IST), a carousel already went up today: do nothing for carousels.
   - **Carousel run:** take the first row (top to bottom) whose column C is `queued` **or starts with `ERROR`**
     (a failed post is retried the next morning, so no story is skipped).
   - **Reel (evening):** see "Evening voiceover Reel" below; steps 3–7 apply to it too.
   If there is none, stop: write "queue empty" in the summary. Don't post anything else.
3. If any status cell says `posting` (a run stopped half-way), don't post: check @karmpaath's latest post
   (`GET /17841457983995916/media?fields=permalink,caption,timestamp`). If that carousel is already up, mark the row
   `posted` with its link; otherwise set it back to `queued`. Then continue with step 2.
4. Set the chosen row's status to `posting`.
5. Carousel: `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish 03_output/<folder>`
   Reel: `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish-reel 03_output/<folder>`
   (a voiceover Reel is made and pushed by the morning builder; if it isn't on GitHub, mark the Reel
   `ERROR: reel not pushed` and stop). Both refuse if the files aren't public on GitHub yet.
6. On success: status `posted`, the printed link, and the time in IST (`YYYY-MM-DD HH:MM`) in that item's columns.
   The script already retries each Instagram call 5 times, restarts the whole upload up to 3 times, switches image
   links if Instagram can't fetch them, and checks @karmpaath before every attempt so it never posts twice.
   **If it still prints `NOT POSTED`, read Instagram's error message in the output and fix what you can, then run
   publish again (at most 2 more runs in this session):**
   - can't fetch / download the image, or a timeout: check the raw URLs return 200; wait 5 minutes; run again.
   - rate limit / "too many calls" (code 4, 17, 32, 613): wait 10 minutes; run again.
   - aspect ratio or image size: re-run `prepare` (1080×1350 JPEGs), commit and push, run again.
   - caption too long or too many hashtags: shorten `caption.md`, commit and push, run again.
   - token invalid or expired (code 190) or permissions (code 10, 200): you can't fix this. Stop and say clearly that
     the user must renew the token (Graph API Explorer → Carousel Poster → Get User Access Token with the Instagram
     and Page permissions, Karm Paath Page ticked → Extend Access Token → "token ready"). It expires 22 Feb 2027.
   Never post another row in the same run. On a final failure: status `ERROR: <Instagram's message, short>` and stop;
   the next run (afternoon, evening or next morning) retries the same row.
6b. **Facebook Page (Reels only):** after a Reel succeeds on Instagram, `publish-reel` also posts it to the Karm Paath
   Facebook Page (never the owner's personal profile) and writes `fb_reel.json`. **Carousels are never posted to
   Facebook** (photos show as a grid there, out of story order). A Facebook failure prints
   `FACEBOOK NOT POSTED (Instagram is fine)`: Instagram still counts as posted. Retry once with `publish-fb-reel` on the
   same folder; if it fails again, mention it in the summary.
7. If you can push to the repo, commit the new `ig_post.json` / `ig_reel.json` / `fb_reel.json` and push to main. If you can't, that's fine:
   the sheet is the record of what was posted.
8. End with a one-line summary: what was posted and its link, or why nothing was.

## Evening voiceover Reel (automatic, about 8:47 p.m. IST)
1. `git pull`. If any row's H already starts with today's date (IST) with F `posted`, a Reel went up today: post nothing.
2. Take the first row (top to bottom) whose F is `queued` or starts with `ERROR`, **whose folder has a voiceover
   Reel** (`voiceover.json` and `ig/voice/` exist, and `ig/reel.mp4` is on GitHub: `curl -sI` the raw URL with the
   commit sha of main gives 200), and **whose carousel was not posted today** (column E is not today), so the same
   story never shows twice in one day. Rows without a voiceover are skipped (the morning builder voices them).
   None → summary "no voiceover Reel ready today" (the builder makes more each morning).
3. Set F `posting`, then `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish-reel 03_output/<folder>`.
   Same retries, error fixes and duplicate guard as carousels (step 6 above). Never post another row in this run.
4. Success: F `posted`, G the Instagram link, H the IST time, I add "voiceover Reel (auto)" (+ "FB ok" or "FB failed",
   step 6b). Commit `ig_reel.json` and `fb_reel.json`
   and push. Failure: F `ERROR: <Instagram's message, short>`; the next evening retries it.
5. End with: "Aaj ka voiceover Reel post ho gaya: <link>" (+ "Facebook par bhi" if FB worked; or why not). It becomes the user's phone notification.

## Guardrails
- At most one carousel and one Reel per day. Only the evening run posts a Reel, and only a voiceover Reel. Never post a row that isn't `queued` (or `ERROR…`, for a retry). Never delete or edit Instagram posts.
- Never change the `Sheet1` tab. Only touch the one `Post queue` row you are posting.
