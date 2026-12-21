# Carousel Style Guide (from the 4 reference carousels)

This is the playbook for every YouTube → Instagram carousel. The slide captures are in `ref1_…` to `ref4_…`.

---

## 0. House rules (from the user's feedback on carousel #1, 2026-12-20). These override everything below.
- **4–6 slides, never more.** One motivational lesson, the core of the video, told as one story.
- **One continuous story, not separate statements.** Every slide must open by picking up where the previous slide stopped: finish its sentence, answer its "…", or follow its "but…/so…/then…". Carry one repeated key word through all the slides (for example "fall"). Test: reading only the slides' text in order should sound like one paragraph.
- **No photos of the user** in carousels (decided 2026-12-20, after the v2 review).
- **One visual world.** Don't show many different images or different people from the video. Use **one scene** for every slide (an empty location from the video with any people or objects removed by inpainting), panned and brightened slide by slide so the slides feel connected.
- **Typography (approved 2026-12-20):** big headlines in Futura Condensed ExtraBold, cream with an amber second line. Small lines in **Avenir Next**: Demi Bold 48 for the lead-in above the headline and Medium 50 for the lines below. No serif or italic small text, because the user found it hard to read. Small text shrinks automatically to fit, but prefer rewriting a line over letting it shrink.
- **The words carry it.** Each slide gets one big headline word or phrase (Futura Condensed ExtraBold) plus 1–3 short serif lines. Use amber for the key phrase.
- **The cover is about curiosity, not a face:** a story teaser plus an open loop ("30 years later…") plus a line naming the reader ("If you think it's too late for you, read this."), with SWIPE →.
- The last slide turns the lesson to the reader ("So if you're 35, 40, 45…") and ends with a centred amber CTA, for example SAVE THIS FOR THE DAY YOU WANT TO QUIT.
- The `cover`/`split`/`full` frame-based formats below are kept for reference only.

## 1. What the references have in common

| Principle | How the references do it |
|---|---|
| **One beat per slide** | Every slide carries one short thought: a sentence or a fragment, never a paragraph (ref 4 slide 1 is the only exception). |
| **Sentences that run across slides** | A sentence starts on one slide and finishes on the next: "Sometimes we forget…" → "how many things…" → "we thought we couldn't get through." The ellipsis (…) is the hook that makes people swipe. |
| **A visual thread** | One recurring element ties every slide together: the same skeleton and snake (ref 1), the same pair of footprints crossing every slide (ref 3), the same top/bottom split (ref 2), the same post-card layout (ref 4). |
| **Repeated structure** | Ref 2 repeats one sentence pattern: "to ___ / she had to ___ first". Ref 3 repeats "The setbacks." / "The detours." / "The things that…". Repetition builds rhythm. |
| **Bookends** | The first and last slides mirror each other. In ref 3 a blank signpost opens the carousel and the same signpost reads "Look how far you've come" at the end, which gives a strong payoff. |
| **Story before lesson** | The moral comes only on the last 1–2 slides ("The moral of the story…", "you needed all of it to get here"). The earlier slides make the reader feel it first. |
| **Lots of empty space** | Text is small relative to the slide, with lots of breathing room, an off-white or dark muted background, and no clutter, logos or bullet lists. |
| **Short, kind tone** | Conversational, second person ("you"), compassionate rather than preachy, no hype. |

---

## 2. The four visual formats

Pick **one** format per carousel and keep it consistent across every slide.

> **Decision (2026-12-20): there is no image-generation API, so images come from video frames.**
> - **Default: Format B**, built from frames extracted from the YouTube video with ffmpeg. Pick sharp, expressive frames with no burned-in captions and no logo-heavy shots.
> - Use **C** (drawn in code) or **D** (text cards) when the video's frames are weak, for example a static talking head or a slideshow.
> - The **storytelling** of Format A (a fable with a moral, a story told one beat per slide) can still be used, but its visuals come from video frames rather than AI illustrations.

### Format A: Illustrated fable (ref 1, black_thoughtss_)
- **Look:** a painterly, storybook illustration with a recurring character (the skeleton) and a muted palette of snowy blues, then warm firelit browns. The scene changes slide to slide, but the characters and style stay the same.
- **Font:** a hand-lettered comic font (Patrick Hand / Gochi Hand style) in white, centered in open sky or wall space, 2–4 short lines.
- **Story shape:** setup → kindness or effort → turn or twist → dialogue → moral. 12–17 slides.
- **Best for:** videos with a parable, a metaphor or a life lesson.
- **Needs:** AI-generated illustrations with a consistent character.

### Format B: Then vs now split-screen (ref 2, theafnankhalifa)
- **Look:** each slide is split horizontally. The top shows the result ("to drive this car") and the bottom shows the humble start ("she had to take buses first"). Real photos.
- **Font:** a classic serif (Times / Libre Caslon style), white, small, centered near each half's lower third, with a soft shadow.
- **Story shape:** about 6 repeated "to X → had to Y first" pairs, then a reframe ("every version of you has a purpose") and a single full-bleed closing photo ("you needed all of it to get here"). About 8 slides.
- **Best for:** transformation and journey videos. **Frames pulled from the YouTube video itself can fill these.**

### Format C: Minimal line illustration (ref 3, wwebige / @davenpoe)
- **Look:** an off-white background (#F7F5F0) with one slate-blue, halftone-shaded object per slide (a puddle, rocks, a mountain, a wall, a crack). A trail of footprints runs along the bottom of **every** slide, joining them. The opening and closing slides show the same signpost.
- **Font:** a bold geometric sans (Poppins / Gilroy Bold style) in near-black, left-aligned in the upper third, 1–3 short lines.
- **Story shape:** a sentence split across slides → a list of obstacles ("The setbacks." "The detours.") → the turn ("But here we are. Still moving forward.") → the payoff ("Look how far you've come"). About 10 slides.
- **Best for:** reflective and resilience videos. Simple shapes can be drawn with code, so this format is the easiest to produce consistently.

### Format D: Text-post screenshots (ref 4, alex_elle)
- **Look:** a white card made to look like a Threads or X post: avatar, handle, verified tick, timestamp, the post's text, and like/reply counts. Plain white background.
- **Font:** system sans (SF Pro / Inter), black, 15–17 pt equivalent.
- **Story shape:** 3–5 separate "posts", each a full thought: a personal truth, a quote, a permission slip ("To whoever needs to read this today…").
- **Best for:** quote-heavy videos and fast production. **Use our own account handle and avatar, never someone else's.**

---

## 3. How AIDA maps onto these formats

| AIDA | Slides | What the references teach |
|---|---|---|
| **Attention** | 1 | A visual hook or half-sentence with an ellipsis. Never a title card. Examples: "Please… don't let me die here.", "to become her", or a blank signpost. |
| **Interest** | 2–4 | Continue the sentence or story so the reader has to swipe to finish it. Name the struggle a 30–45 year-old recognises. |
| **Desire** | middle | Repeated pairs or a list ("The setbacks." "The detours."). Show the before and after, the effort behind the result. |
| **Action** | last 1–2 | The reframe or moral plus a gentle CTA: "Save this for the day you need it", "Send this to someone who's still on the bus." |

## 4. The 30–45 audience
- Use grown-up struggles: career restarts, parenting, ageing parents, health, money, "is it too late for me?"
- Use compassionate language ("you've made it farther than you think"), not hustle language.
- The ending should feel like permission, not pressure.

## 5. Specs
- 1080 × 1350 px (4:5), PNG, named `01.png`, `02.png`, …
- Keep text inside a 90 px safe margin and away from the bottom 120 px, where Instagram's dots sit.
- 8–12 slides by default (formats A and C can run up to 17).
- Each carousel folder also gets `script.md` (copy for each slide plus its AIDA stage) and `caption.md` (caption, CTA, 5–10 hashtags).

---

## 6. Cover slide (slide 01) = your own photo  *(decided 2026-12-20)*

Every carousel opens with a photo of you from `my-pics/`. A real face with eye contact gets more people to stop and swipe than any graphic. Build it with:

```bash
.venv/bin/python -I tools/make_cover.py --photo my-pics/IMG_0524.heic \
  --kicker "If you're 35 and still feel behind…" --hook "You're|not late" \
  --grade vintage --out 03_output/<slug>/01.png
```

**Layout (back to front):** the same photo blurred and given a vintage grade → a big cream **HOOK** in Futura Condensed ExtraBold → you, cut out (`tools/cutout` uses Apple Vision), with your head overlapping at most the bottom 30% of the hook so it stays readable → a serif italic **kicker** at the top that ends in "…" → an amber **SWIPE →** cue → film grain and vignette. Samples are in `03_output/_cover_samples/`.

**Rules that make it convert**
- **Hook:** 2–4 words that are a promise or a challenge ("You're not late", "Start again", "Don't quit now").
- **Kicker:** one line that names the reader ("If you're 35 and…", "Nobody tells you this about your 30s…") and ends in an ellipsis so the reader has to swipe.
- **Photo choice:** match the photo's mood to the message.
  - Warm smile close-up (IMG_7600) for encouraging or "start again" messages.
  - Confident eye contact (IMG_0524, IMG_1259) for "you can do this" messages.
  - Sunglasses, looking away or night shots (IMG_2088, IMG_2058) for tough-love or discipline messages. Mono grade suits these.
- **Grade:** `vintage` by default, `warm` for hopeful messages, `mono` for serious ones.
- **Rotate photos** so the same one doesn't open consecutive posts.
- Slide 02 picks up the kicker's unfinished sentence, which ties the cover to the video-frame slides that follow.

## 7. Building a carousel (pipeline)
1. Write `03_output/<slug>/spec.json` with slide types `cover`, `split` (top/bottom frames) or `full`, each with frame times in seconds and text. Use `|` for line breaks. On `full` slides, `cx` sets the horizontal crop and `ty` the caption height.
2. Run `.venv/bin/python -I tools/build_carousel.py 03_output/<slug>/spec.json`. It writes `01.png` to `NN.png`.
3. Motivational compilation videos usually have **burned-in subtitles**. `clean_frame.py` removes them automatically. If a smudge remains, pick a nearby frame or move the caption over it with `ty`.
4. Write `script.md` and `caption.md`, then review the slides on `_preview.jpg`.

## 8. Krishna Vani series *(added 2026-12-20)*
- **Source:** Hindi Krishna motivational videos. Read the Hindi captions (`--sub-langs hi-orig`) and pick **one katha (story)** with a clear twist and a lesson.
- **Language: Hinglish.** Write Hindi words in Roman letters ("Usne ye bola", "Wo ruka nahi"). Don't translate fully into English and don't use Devanagari. Keep simple English words where they read naturally (reaction, save, share).
- **Visual: ONE picture per carousel** *(user decision, 2026-12-21: the picture pool is small, so don't spend a different picture on every slide)*. Pick a picture from `krishna-pics/` with a clean silhouette and a flat horizon (e.g. lordkrishna3). Tell the story with **`scene` slides** (`tools/scene.py`):
  - **Props** sit on the horizon as black silhouettes, in the same style as the picture: `cat` (assets/cat_walk.png; `flip` reverses its direction) and `palace` (Indian domes and minarets; `state` `closed` = doors shut, `open` = glowing gate and windows). Add new props the same way when a story needs them (a drawn shape or an emoji outline turned black). Western castles and modern people look wrong here.
  - **Tone** per slide carries the mood: `gold` (normal), `fear` (cold grey), `lost` (near-black), `glory` (bloom plus `sparkles`), and `split` [left, right] for "same event, two outcomes" (use it on both the cover and the last slide so the story closes the loop).
  - Krishna stays in the centre on every slide as the divine witness; props go in the free space to his left (x < 430) and right (x > 650).
- **Layout (`art` slides):** the painting in the top half fades into a deep dark tone; the text is top-anchored at 50% on the dark half. Headlines max 140 px, and at most 2 lines below the headline.
- **Last slide:** "Krishna kehte hain: …" plus the lesson, with the CTA "SAVE KARO • SHARE KARO". Credit public-domain artwork in the caption when it's used.
