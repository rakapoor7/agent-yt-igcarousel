# Voiceover Reels: how to write and build them

One voiceover Reel is posted every evening (about 8:47 p.m. IST), automatically. Example the user approved:
`03_output/15-mann-chanchal-hai-krishna/` (`voiceover.json`, `ig/caption.txt`, `ig/reel.mp4`).

## What the viewer gets
- Viraj's calm, devotional voice (ElevenLabs) tells a short **divine** story, ~45–55 s.
- **No fixed text on screen.** Each subtitle word pops in at the moment it is spoken (gold while spoken, then white);
  a phrase clears when the thought ends and the next one builds. Big, bold, inside Instagram's safe area.
- The whole picture (never cropped) slowly grows; soft flute + tanpura under the voice; the KARM PAATH logo top-left;
  "Follow karo • Share karo" at the end.

## The story (the user's rules)
- **Divine, not everyday.** The lesson is carried by Krishna, Arjun, Kurukshetra, the Gita (or another real Krishna
  or Ramayana/Mahabharata moment). Never an everyday example (alarm clock, office, phone). Modern life appears only
  in the **last line**, spoken to the viewer ("To aaj se, apne mann se dosti karo.").
- Take the lesson from the story/video it belongs to, and find the Gita moment that teaches it.
- **Krishna speaks only real Gita teachings**, in easy Hinglish, e.g. 2.47 (karm karo, phal ki chinta mat karo),
  2.14 (sukh-dukh aate jaate hain, sehna seekho), 6.5–6.6 (mann hi dost, mann hi dushman), 6.34–6.35 (mann chanchal hai;
  abhyas aur vairagya se vash mein aata hai), 18.66 (sab chhod kar meri sharan mein aao). If unsure a line is in the
  Gita, don't put it in Krishna's mouth. Anyone who speaks is introduced first ("Arjun ne Krishna se kaha:").
- Hook in the first line; one lesson; complete story. **80–95 words**, 6–8 segments.
- Easy Hinglish, no "shuddh" words a 30–60 viewer would stumble on.

## Delivery: pause only where the meaning pauses
- No comma inside a continuous thought: "इसे रोकना हवा को रोकने जैसा है" (one breath), not "इसे रोकना, हवा को…".
- "," = a short breath · "।" / "?" / "!" = the thought ends · "..." = a deliberate, dramatic pause
  ("कृष्ण मुस्कुराए... और बोले:").
- Put the key words at the END of a short sentence, where the voice naturally leans on them.
- The builder checks every take in the audio and re-voices a line that pauses mid-thought (up to 3 takes).

## voiceover.json
```json
{"picture": "assets/krishna-pics/lordkrishna15.jpeg",
 "cta": "Follow karo • Share karo",
 "segments": [{"hi": "<Devanagari: what Viraj reads, never shown>",
               "roman": "<Roman Hinglish subtitle: EXACTLY the same words, same count, same punctuation>"}]}
```
- `hi` is Devanagari only so the voice pronounces it right; it is never shown. Subtitles are always Roman.
- Same number of space-separated words in `hi` and `roman` (the builder warns and spreads timing evenly otherwise).
- **Picture:** divine. The story's own frame if it shows Krishna, Arjun, Kurukshetra or a sacred scene; otherwise one
  of the user's Krishna pictures (`assets/krishna-pics/`, never #6 or #8) **not used in the last 6 Reels or
  carousels** (check and update `automation/log.md`). Optional `"trim": [l, t, r, b]` to drop a channel logo.

## Build
```
$PY -I skills/insta-story-carousel/scripts/voice_reel.py 03_output/<folder>
```
- Writes `ig/voice/segNN.mp3/.json` (cached: rebuilding costs no credits; `--regen` voices again) and `ig/reel.mp4`.
- The ElevenLabs key is a network secret the proxy adds for api.elevenlabs.io. Never put a key in code or the repo.
- ~600–900 credits a Reel (plan: 30,000 a month). If ElevenLabs answers "quota" / "credits" / 401, stop making Reels,
  log it, and say so in the summary: the user must top up or renew the plan.
- Also write `caption.md` (`# Instagram caption` heading + caption: hook, 2–3 short lines, the lesson, a comment
  prompt, a share prompt, ~10 hashtags, no credit line) and `ig/caption.txt` (same text without the heading).
- Check a few frames (`ffmpeg -ss <t> -i ig/reel.mp4 -frames:v 1 x.jpg`) before pushing.
