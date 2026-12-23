# Posting run: the next queued carousel or Reel → Instagram (@karmpaath)

Scheduled cloud sessions run this twice a day. Nobody is watching: work alone and finish. Post **exactly one** item per run.
- **Morning run (about 7:25 a.m. IST): carousel.** Post the next queued carousel.
- **Evening run (about 8:45 p.m. IST): Reel, made ready for the user. Never post a Reel yourself.**
  The user adds a song from Instagram's music library in the app (the API can't), so they post Reels by hand.
  See "Evening Reel run" below.
The run's prompt says which one it is.

## Where things are
- **Queue:** sheet "yt-to-igcarousel" (id `13webx9sr5NZX--GPqtCkWFhFayAww4CgEQp3BU1ak0o`), tab `Post queue`.
  One row per story. Columns: A folder in `03_output/`, B Drive link,
  C carousel status (`queued` / `posting` / `posted` / `ERROR: …`), D carousel link, E carousel posted at (IST),
  F Reel status (`queued` / `ready` / `posted` (set by the user)), G Reel download link, H Reel ready at (IST), I note,
  J Reel caption (to copy).
- **Token:** none in the repo. The environment's network proxy adds it to requests to `graph.facebook.com`.
- **Script:** `skills/insta-story-carousel/scripts/publish_instagram.py` (account @karmpaath is built in).

## Steps
1. `git pull` on main (the repo is public, so cloning needs no login). Set up python:
   `bash skills/insta-story-carousel/scripts/setup.sh` and use the python it prints as `PY`.
2. Read `Post queue!A2:J500`.
   - **Carousel run:** take the first row (top to bottom) whose column C is `queued` **or starts with `ERROR`**
     (a failed post is retried the next morning, so no story is skipped).
   - **Reel run:** see "Evening Reel run" below instead of steps 3–7.
   If there is none, stop: write "queue empty" in the summary. Don't post anything else.
3. If any status cell says `posting` (a run stopped half-way), don't post: check @karmpaath's latest post
   (`GET /17841457983995916/media?fields=permalink,caption,timestamp`). If that carousel is already up, mark the row
   `posted` with its link; otherwise set it back to `queued`. Then continue with step 2.
4. Set the chosen row's status to `posting`.
5. Carousel: `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish 03_output/<folder>`
   Reel: `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish-reel 03_output/<folder>`
   (if `ig/reel.mp4` is missing, make it first with `scripts/make_reel.py <folder>`, but then it isn't public on
   GitHub: mark the Reel `ERROR: reel not pushed` and stop). Both refuse if the files aren't public on GitHub yet.
6. On success: status `posted`, the printed link, and the time in IST (`YYYY-MM-DD HH:MM`) in that item's columns.
   On failure: status `ERROR: <short reason>` and stop (don't try the next row in the same run).
7. If you can push to the repo, commit the new `ig_post.json` / `ig_reel.json` and push to main. If you can't, that's fine:
   the sheet is the record of what was posted.
8. End with a one-line summary: what was posted and its link, or why nothing was.

## Evening Reel run (no posting)
1. `git pull`. Take the first row whose F is `queued` **and** whose C is `posted`. None → summary "no Reel today".
2. Check `03_output/<folder>/ig/reel.mp4` is on GitHub: `curl -sI` the raw URL
   `https://raw.githubusercontent.com/rakapoor7/agent-yt-igcarousel/<commit sha of main>/03_output/<folder>/ig/reel.mp4`
   (use the commit sha, not `main`, so a cached 404 can't happen). Not 200 → F `ERROR: reel not on GitHub`, stop.
3. Write that row: F `ready`, G the raw URL, H the time in IST, J the text of `caption.md` without its `# ...` heading.
4. End with exactly this summary, so the user's phone notification says it:
   "Aaj ka Reel ready hai: <folder>. Download: <G link>. Instagram mein + > Reel > video chuno > ♫ se Krishna flute
   gaana lagao > caption sheet (Post queue, column J) se copy karo > Share."

## Guardrails
- One post per run, never more. Never publish a Reel (the user adds music and posts it). Never post a row that isn't `queued` (or `ERROR…`, for a retry). Never delete or edit Instagram posts.
- Never change the `Sheet1` tab. Only touch the one `Post queue` row you are posting.
