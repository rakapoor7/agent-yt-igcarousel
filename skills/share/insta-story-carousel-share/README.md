# Insta Story Carousel: a Claude skill

Turn a motivational YouTube video into a **short, story-driven Instagram carousel** (4–6 slides, 1080×1350) that people read to the end and save. It handles English speeches, and **Hindi Krishna Vani stories in Hinglish** with Krishna artwork.

Open **`what-it-makes.jpg`** to see three carousels it has made.

---

## What's in this folder

| | |
|---|---|
| `README.md` | This guide |
| `what-it-makes.jpg` | Sample carousels |
| `insta-story-carousel.skill` | The skill as one file, for the **Claude app** |
| `insta-story-carousel/` | The same skill as a folder, for **Claude Code**. Everything is inside it: |
| `  ├ SKILL.md` | Claude's step-by-step instructions |
| `  ├ scripts/` | Download, transcript, frame cleaning and slide builder |
| `  ├ references/` | Style guide, Hinglish/Krishna rules, story bank and transcripts |
| `  └ assets/` | 15 Krishna pictures, the cat prop, and 4 finished example carousels |

You only need **one** of the two forms: the `.skill` file *or* the folder.

---

## Step 1: Check you have Python 3.10 or newer (one time)
Open Terminal (Mac) or Command Prompt (Windows) and type:
```
python3 --version
```
If it says 3.10 or higher, you're set. If not, install it from **https://www.python.org/downloads/**.
Everything else (video downloader, image tools, ffmpeg) installs itself the first time you use the skill.

## Step 2: Install the skill (pick ONE)

### Option A: Claude desktop app (easiest)
1. Open the Claude app → **Settings** → find **Skills** (under Capabilities / Customize).
2. Click **Upload skill** and choose **`insta-story-carousel.skill`**.
3. Make carousels in the app's **Code** tab. It needs to run scripts and download videos, which a normal chat can't always do.

### Option B: Claude Code (terminal)
Copy the folder into your skills folder:

**Mac / Linux**
```bash
mkdir -p ~/.claude/skills
cp -R insta-story-carousel ~/.claude/skills/
```
**Windows (PowerShell)**
```powershell
mkdir -Force $HOME\.claude\skills
Copy-Item -Recurse insta-story-carousel $HOME\.claude\skills\
```
Run these from inside this unzipped folder, then start a new Claude Code session.

## Step 3: Make a carousel
Open Claude (Code tab or Claude Code) in an empty folder where you want your carousels saved, and ask:

- *"Make an Instagram carousel from https://www.youtube.com/watch?v=…"*
- *"Make a Krishna carousel from the Gokul sweet-seller story."*
- *"Make another carousel from the Denzel video, the 2,600 strikeouts story."*
- *"Rebuild the Ek Hi Billi example so I can see how it works."*

Claude will then:
1. Download the video and read the transcript.
2. Pick one story and write the slides.
3. Build them and show you a preview.
4. Write the Instagram caption.

**Give it feedback like you would a designer** ("make slide 3 shorter", "use a darker mood"), and it will rebuild.

Your carousel ends up in `carousels/<name>/`: `01.png`–`06.png` to post, `_preview.jpg`, `script.md` and `caption.md`.

---

## Good to know
- **Mac gives the exact look.** The design uses the Mac fonts Futura and Avenir Next. On Windows or Linux it uses similar fonts, so the slides look slightly different.
- **Story ideas are included.** `insta-story-carousel/references/story-bank.md` lists stories already found in the two bundled videos that haven't been made yet.
- **The videos aren't inside** (they're about 430 MB). Claude downloads them again from YouTube when needed.
- **Krishna pictures:** collected from the internet; some are AI art and a couple carry creator watermarks. Please credit artists when you know who they are.

## If something goes wrong
| Problem | Fix |
|---|---|
| "Python 3.10+ is needed" | Install Python from python.org, then try again. |
| The skill doesn't seem to be used | Mention it: "use the insta-story-carousel skill to…" |
| Captions fail with "HTTP 429" | YouTube is rate-limiting. Wait a minute and ask Claude to retry. |
| The video won't download in the claude.ai website | Use the desktop app's Code tab or Claude Code instead. |
