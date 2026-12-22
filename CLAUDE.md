# Instagram story carousels from YouTube videos

Turn a YouTube video the user gives into an Instagram carousel for people aged 20–40.
The carousel is motivational and follows AIDA (Attention, Interest, Desire, Action).

## Daily automation
A scheduled session runs every morning (about 9 a.m. India time): read `AUTOMATION.md` and follow it exactly.

## Folders
- `01_*`: source videos. Video files are git-ignored, so download them again from the link.
- `02_references/`: the four reference carousels and `STYLE_GUIDE.md`. Read the style guide first.
- `03_output/<nn>-<slug>/`: one folder per carousel, holding the slides plus `script.md` and `caption.md`.
- `tools/`: rendering scripts. `tools/scene.py` draws the props (cat, palace).
- `skills/insta-story-carousel/`: the same workflow packaged as a shareable skill.

## Rules the user set
- 4–6 slides. Never more than 6.
- One continuous story: each slide picks up where the last one ended. One lesson only.
- One visual world. No mix of different people, and not lots of different images.
- Visuals come from the video's own frames. No AI-generated art.
- If there are only a few pictures, use one picture across all slides, with drawn props for the story.
- Never use the user's personal photos.
- The user's Krishna pictures (`skills/insta-story-carousel/assets/krishna-pics/`) may be used sparingly: one per
  carousel at most, and not the same one too often (see `automation/log.md`).
- Krishna pictures #6 and #8 carry other artists' watermarks or signatures. They are kept out of
  this public repo. Don't add or use them unless the user credits the artist or gets permission.
- The cover should make people curious. Text is big, bold, white and gold. Small text uses Avenir Next.
- **Always Hinglish, in simple everyday Hindi words**, for every carousel and caption, even when the video is in English.
  Write Hindi in Roman letters, never Devanagari. Prefer the Hindi word over the English one: "subah" not "morning",
  "pariksha" not "exam", "nateeja" not "result", "darr" not "fear". Keep only English words everyone uses daily
  (interview, phone, reply, save, share). No rich or difficult English words: the audience reads Hindi more easily.

## Cloud notes
- YouTube downloads may be blocked by this environment's network. If so, ask the user
  to add the video file (or its transcript) to the repo instead.
- In the cloud, build slides with `skills/insta-story-carousel/scripts/` (set up with
  `bash skills/insta-story-carousel/scripts/setup.sh`). The scripts in `tools/` only work on macOS.
- macOS fonts (Futura, Avenir Next) aren't in the cloud. The scripts then use the free lookalikes in
  `skills/insta-story-carousel/assets/fonts/` (Anton, Nunito Sans, Oswald). Tell the user the
  cloud slides use these, and that re-rendering on the Mac gives the exact original fonts.
