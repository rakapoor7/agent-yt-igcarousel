# Krishna Vani series (Hindi devotional stories)

## Language: Hinglish
Hindi written in **Roman letters**, so both Hindi and English readers can follow it: "Usne ye bola", "Wo ruka nahi", "Krishna kehte hain…".
- Don't translate fully into English, and don't use Devanagari.
- Prefer the everyday Hindi word over the English one ("subah" not "morning", "pariksha" not "exam", "nateeja" not "result").
  Keep only English words everyone uses daily (interview, phone, reply, save, share). No rich or difficult English words.
- This applies to English source videos too: retell them in Hinglish.
- Keep Krishna's key line close to the original: *"prarabdh ka apna sthaan hai, par usse kahin zyada zaroori hai aapki pratikriya."*

## Picking the story
Krishna Vani videos are long (45+ min) and the visual is usually a single still. Read `transcript.md` (download with `--langs hi-orig,hi`) and pick **one katha** with a clear before/after or two contrasting characters. `story-bank.md` lists the stories already found in the bundled video.

## Visual: ONE picture + silhouette props + mood tone
There are only 15 pictures in `assets/krishna-pics/`, so **use one picture per carousel**, not one per slide; otherwise the pool runs out after two posts. The story is told by what changes on that one picture:

- **Props** are black silhouettes standing on the picture's horizon, in the same style as the art:
  - `cat`: the walking black cat (`flip: true` turns it to face right).
  - `palace`: an Indian palace with domes, minarets and chhatris. `state: "closed"` = shut doors (late, rejected); `"open"` = glowing gate and windows (welcome, reward).
  - New props: `scripts/emoji_silhouette.py out.png 🐎` (macOS) turns an emoji outline into a silhouette (horse, camel, tree, cow, peacock, lamp…). Avoid people emojis (they look modern) and Western castles.
- **Tone** carries the mood: `gold` (normal), `fear` (cold grey), `lost` (near-black), `glory` (bloom plus `"sparkles": true`), and `{"split": [left, right]}` for "same event, two outcomes".
- **Composition:** Krishna stays in the centre on every slide as the divine witness. Props go in the free space left (x < 430) or right (x > 650). The horizon is at y = 700, and the text sits on the dark band below it (`"ty": 0.555`, headline `"size": 124`).
- **Bookends:** a split cover and a split last slide make the lesson visible at a glance.

The scene code is tuned for **`lordkrishna3.jpeg`** (a clean silhouette with a flat horizon; crown at 28% and horizon at 69% of the picture's height). To use another picture, set `HEAD_FRAC` / `HORIZON_FRAC` in `scripts/scene.py` to where its crown and horizon are, or choose a different world (an `art` slide).

### The worked example (`assets/examples/04-ek-hi-billi-krishna`)
| # | Scene | Tone |
|---|---|---|
| 1 | Two cats walking opposite ways | split grey / gold |
| 2 | The cat crosses the path; the palace far away | fear |
| 3 | The palace close, doors shut; the cat walking off | lost |
| 4 | The cat crosses again; the palace doors open | gold |
| 5 | The palace glowing, golden sparkles | glory |
| 6 | Shut palace + cat walking away \| open palace + cat walking forward | split |

## Last slide and caption
- The last slide reads "Krishna kehte hain: …" plus the lesson, with the CTA "SAVE KARO • SHARE KARO".
- Write the caption in Hinglish: retell the story in 5–7 short lines, give Krishna's line, add save/share/comment prompts (e.g. comment "Main rukunga nahi"), then 8–10 hashtags (#krishna #krishnavani #jaishrikrishna #geetagyan #hindimotivation …).

## Picture rights
The `krishna-pics` were collected from the internet by the person who made this skill. Some are AI-generated, and one or two carry creator watermarks or signatures. The scene layout hides those under the dark band. Credit the artist when you know who it is. Public-domain alternatives are on Wikimedia Commons (search "Raja Ravi Varma Krishna", "Kangra painting Krishna"). **Never use TV or film stills of actors playing Krishna.**
