# Posting run: the next queued carousel → Instagram (@karmpaath)

Scheduled cloud sessions run this twice a day, at about **7:30 a.m.** and **8:45 p.m. India time**.
Nobody is watching: work alone and finish. Post **exactly one** carousel per run.

## Where things are
- **Queue:** sheet "yt-to-igcarousel" (id `13webx9sr5NZX--GPqtCkWFhFayAww4CgEQp3BU1ak0o`), tab `Post queue`.
  Columns: A folder in `03_output/`, B Drive link, C status (`queued` / `posting` / `posted` / `ERROR: …`),
  D Instagram link, E posted at (IST), F note.
- **Token:** none in the repo. The environment's network proxy adds it to requests to `graph.facebook.com`.
- **Script:** `skills/insta-story-carousel/scripts/publish_instagram.py` (account @karmpaath is built in).

## Steps
1. `git pull` on main (the repo is public, so cloning needs no login). Set up python:
   `bash skills/insta-story-carousel/scripts/setup.sh` and use the python it prints as `PY`.
2. Read `Post queue!A2:F500`. Take the **first** row (top to bottom) whose status is `queued`.
   If there is none, stop: write "queue empty" in the summary. Don't post anything else.
3. If any row says `posting` (a run stopped half-way), don't post: check @karmpaath's latest post
   (`GET /17841457983995916/media?fields=permalink,caption,timestamp`). If that carousel is already up, mark the row
   `posted` with its link; otherwise set it back to `queued`. Then continue with step 2.
4. Set the chosen row's status to `posting`.
5. Run `$PY -I skills/insta-story-carousel/scripts/publish_instagram.py publish 03_output/<folder>`.
   It refuses if the `ig/` images aren't public on GitHub yet.
6. On success: status `posted`, column D the printed link, column E the time in IST (`YYYY-MM-DD HH:MM`).
   On failure: status `ERROR: <short reason>` and stop (don't try the next row in the same run).
7. If you can push to the repo, commit the new `ig_post.json` and push to main. If you can't, that's fine:
   the sheet is the record of what was posted.
8. End with a one-line summary: what was posted and its link, or why nothing was.

## Guardrails
- One post per run, never more. Never post a row that isn't `queued`. Never delete or edit Instagram posts.
- Never change the `Sheet1` tab. Only touch the one `Post queue` row you are posting.
