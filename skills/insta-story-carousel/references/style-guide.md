> **Readability rule (latest, overrides longer examples below):** audience is Indian, aged 30–60. Few words, big impact.
> Per slide: kicker ≤ 6 words, headline 2–5 words, ONE body line ≤ 8 words. Short, everyday Hinglish. Every slide
> ends with a small hook. The story must be complete (4–8 slides; every reply needs its question; introduce
> anyone before they speak). Captions short, no credit line. See `03_output/05`–`07` for the current look.

# Style guide

These rules came out of several rounds of real feedback on published-style carousels. Each one says
*why*, so you can judge edge cases instead of following it blindly.

## 1. House rules (these override everything else)

| Rule | Why |
|---|---|
| **4–6 slides, never more.** One lesson from the video, told as one story. | An 11-slide version with many lessons was called "confusing". People finish short stories. |
| **One continuous story, not separate statements.** Every slide opens by picking up the previous slide's ending: finish its sentence, answer its "…", or follow its "but… / so… / then…". Carry one key word through all the slides (e.g. "fall"). | A version where every slide was its own quote was rejected as disconnected. The test: read only the slide text in order, and it should sound like one paragraph. |
| **One visual world.** Use one backdrop for every slide (one empty scene from the video, one artwork, or one Krishna picture), changed slide by slide with pan, zoom, light or mood. No collage of different frames or different people. | Many different images and faces made the carousel confusing. One world that changes reads as one story moving forward. |
| **No faces of the creator / no personal photos.** | Tried and dropped: the story and the words carry the post better than a selfie cover. |
| **The words carry it.** Each slide has one big headline phrase plus 1–2 short lines. Use amber for the key phrase. | It's readable on a phone in under 3 seconds per slide. |
| **Curiosity cover.** A story teaser plus an open loop ("Then a stranger spoke up…", "Ek hi billi. Do alag kismat."), and SWIPE →. Never a title card. | People should *need* to swipe to resolve the loop. |
| **The last slide turns the lesson to the reader** ("This isn't your ending.", "Rukna ya aage badhna, aap tay karte ho.") with a centred amber CTA (e.g. SAVE THIS FOR YOUR LOWEST DAY). | The ending should feel like permission, not pressure, and saving is the strongest signal on Instagram. |

## 2. Typography (approved; the builder already does this)

- **Headline (`big`)**: Futura Condensed ExtraBold, ALL CAPS, cream. A line starting with `*` is amber; use it for the second line or the key phrase.
- **Lead-in above the headline (`kicker`)**: Avenir Next Demi Bold 48, warm cream.
- **Lines below (`body`)**: Avenir Next Medium 50.
- **No serif or italic small text.** It was tried and found unreadable on phones.
- Small text shrinks automatically to fit, but rewriting a line shorter always looks better than letting it shrink.
- These are macOS fonts. On Windows or Linux the builder falls back to Impact/Arial/DejaVu: still clean, slightly different.

## 3. Writing the story chain

Shape (AIDA): **Attention** (1) → **Interest** (2–3) → **Desire** (4–5) → **Action** (6).

Each slide = `kicker` (picks up the previous slide) → `big` (the beat) → `body` (sets up the next slide, often ending in "…").

A real chain (from *The Stranger*):
1. *He was 20, failing, and completely lost.* **THEN A STRANGER SPOKE UP.** What she told him changed everything…
2. *But first, how lost he really was:* **1.8 GPA.** His college asked him to take time off.
3. *So he was helping out at his mom's beauty shop…* **WHEN A WOMAN KEPT STARING.**
4. … **"YOU WILL SPEAK TO MILLIONS."**
5. … **DENZEL WASHINGTON.** (the reveal)
6. … **THIS ISN'T YOUR ENDING.** CTA: SAVE THIS FOR YOUR LOWEST DAY

Tips:
- Pick a story with a **twist or reveal**, not a list of advice. "Two merchants, one black cat, opposite fates" beats "7 lessons from Krishna".
- Hold the moral until slide 5–6. Let the reader feel it before you name it.
- **Stay faithful to the source.** Don't invent details that aren't in the video. If the speaker says "helping out at the beauty shop", don't add a broom.
- Each line should be short enough to read in one glance. If it needs three lines, split the idea across two slides.

## 4. Audience (default: 30–45)

- Grown-up struggles: career restarts, parenting, ageing parents, health, money, "is it too late for me?"
- Compassionate and grounded. No hustle-bro hype.
- The ending gives permission and a next step.
- If your audience is different, say so and adjust the tone, but keep the structure.

## 5. Visual worlds

### A. Video-frame world (English speeches, e.g. Denzel)
1. Make a contact sheet (`scripts/contact_sheet.py`) and find **one** frame of an empty, atmospheric place: a room, a hallway, grass under storm clouds.
2. Grab it at full resolution with `scripts/grab_frame.py`. It removes burned-in subtitles automatically; `--erase cx,cy,rx,ry` inpaints a person or object out.
3. Use that same `bg` on every slide and move through it: `pan` 0→1 slides across, `zoom` 1.0→1.8 pushes down a corridor, and `light` 0.75→1.2 brightens toward hope.

### B. Krishna Vani world (Hindi devotional stories): see `krishna-series.md`
One picture from `assets/krishna-pics/` plus silhouette props (cat, palace with doors shut/open) plus a mood tone per slide.

### C. Artwork world
`art` slides: one painting fills the top half and fades into a dark lower half where the text sits. Use public-domain art (Wikimedia Commons) when the video has nothing usable.

## 6. Specs

- 1080 × 1350 px (4:5), PNG, `01.png`, `02.png`, …
- Text stays inside a 90 px side margin and above Instagram's dots in the bottom ~120 px.
- Each carousel folder gets `spec.json`, `script.md` (each slide's copy, its AIDA stage and why it works) and `caption.md` (caption, CTA and 5–10 hashtags).

## 7. What the reference carousels taught (original analysis)

Four Instagram carousels were studied (links in `sources.md`):
- **One beat per slide**, with sentences that run across slides ("Sometimes we forget…" → "how many things…").
- **A visual thread**: the same footprints, character or layout on every slide.
- **Bookends**: the first and last slides mirror each other (a blank signpost becomes "Look how far you've come"). The Krishna carousel's split cover and split ending use the same idea.
- **Story before lesson**, lots of empty space, and a short, kind, second-person tone.
