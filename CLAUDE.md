# Instagram story carousels from YouTube videos

Turn a YouTube video the user gives into an Instagram carousel for Indian viewers aged 30–60, posted to @karmpaath.
The carousel is motivational and follows AIDA (Attention, Interest, Desire, Action).

## Daily automation
Scheduled sessions, all automatic (IST): 7:24 a.m. posts the next carousel; 8:34 a.m. the builder (`AUTOMATION.md`)
makes carousels from new sheet links and keeps 2 voiceover Reels ready; 1:14 p.m. carousel catch-up only;
8:47 p.m. carousel catch-up, then posts one voiceover Reel (`POSTING.md`). Every day: 1 carousel + 1 voiceover Reel.
Each voiceover Reel also goes to the Karm Paath Facebook Page (never the owner's personal profile). Carousels are
Instagram only: Facebook shows several photos as a grid, out of story order.
- Brand: the page is **KARM PAATH** (@karmpaath). Always write it as "KARM PAATH". The logo (`skills/insta-story-carousel/assets/logo/`)
  is stamped top-left on every slide and Reel by the builder; keep it the same place everywhere.

## Folders
- `01_*`: source videos. Video files are git-ignored, so download them again from the link.
- `02_references/`: the four reference carousels and `STYLE_GUIDE.md`. Read the style guide first.
- `03_output/<nn>-<slug>/`: one folder per carousel, holding the slides plus `script.md` and `caption.md`.
- `tools/`: rendering scripts. `tools/scene.py` draws the props (cat, palace).
- `skills/insta-story-carousel/`: the same workflow packaged as a shareable skill.

## Rules the user set
- 4–8 slides (Instagram allows 10). **A complete story comes first**: add a slide or two rather than cut the story short.
  Every step must make sense: if someone answers, show what they were asked; if someone speaks, show who and why.
- **Every story leads to Krishna.** If the video isn't about Krishna, tie its lesson to Krishna's teaching (what
  he taught Arjun in the Gita). Quote him only with real Gita teachings; never make up a Krishna quote.
- One continuous, **complete** story: each slide picks up where the last one ended. One lesson only. Never let a new
  character appear out of nowhere: introduce anyone who speaks one slide before ("Tab ek buzurg paas aaye…").
- One visual world. No mix of different people, and not lots of different images.
- Visuals come from the video's own frames. No AI-generated art.
- If there are only a few pictures, use one picture across all slides, with drawn props for the story.
- Never use the user's personal photos.
- The user's Krishna pictures (`skills/insta-story-carousel/assets/krishna-pics/`) may be used sparingly: one per
  carousel at most, and not the same one too often (see `automation/log.md`).
- Krishna pictures #6 and #8 carry other artists' watermarks or signatures. They are kept out of
  this public repo. Don't add or use them unless the user credits the artist or gets permission.
- The cover should make people curious. Text is big, bold, white and gold. Small text uses Avenir Next.
- **Always Hinglish** for every carousel and caption, even when the video is in English: Hindi in Roman letters,
  never Devanagari, the way people talk at home. Everyday Hindi ("subah", "darr") plus English words everyone uses
  (phone, reply, tension, result). No difficult English and no "shuddh" Hindi ("pran", "agni", "parinaam").
- **Easy to read, few words, big impact.** Per slide: kicker ≤ 6 words, headline 2–5 words, one body line ≤ 8 words.
  Each slide ends with a small hook so people swipe. Carousels 05–07 show the style.
- Captions are short and have **no credit line**.
- **Reels are their own 9:16 design** (`reel_frames.py`): the whole picture, never cropped, above big text; no
  "SWIPE" and no arrows (a Reel isn't swiped). They must not look like a carousel slide. Logo, picture and text
  stay in the safe area, clear of Instagram's top bar, right-side buttons and bottom caption; the background fills the screen.
  Frames stay long enough for a 30-60 viewer to read them (~6 s each, timed by word count).

- **Voiceover Reels** (`voice_reel.py`, voice "Viraj" on ElevenLabs): the story must be **divine** (Krishna, Arjun,
  Kurukshetra, the Gita), never an everyday example like an alarm clock; modern life only in the last line, for the viewer.
  No fixed text on screen: each subtitle word **pops in when it is spoken**, the phrase clears, the next one builds.
  ~80-95 words, ~45-55 s. Krishna speaks only real Gita verses.
  **Delivery (the user's rule):** pause only where the meaning pauses. No comma inside a continuous thought
  ("ise rokna hawa ko rokne jaisa hai" in one breath); "," = breath, "।" = thought ends, "..." = deliberate pause;
  key words at the end of a short sentence. The builder re-voices any line with a pause mid-thought.

## Cloud notes
- YouTube downloads may be blocked by this environment's network. If so, ask the user
  to add the video file (or its transcript) to the repo instead.
- In the cloud, build slides with `skills/insta-story-carousel/scripts/` (set up with
  `bash skills/insta-story-carousel/scripts/setup.sh`). The scripts in `tools/` only work on macOS.
- macOS fonts (Futura, Avenir Next) aren't in the cloud. The scripts then use the free lookalikes in
  `skills/insta-story-carousel/assets/fonts/` (Anton, Nunito Sans, Oswald). Tell the user the
  cloud slides use these, and that re-rendering on the Mac gives the exact original fonts.
