# spec.json reference

```json
{
  "source_video": "https://www.youtube.com/watch?v=...",
  "_note": "one line: the story and the visual idea",
  "slides": [ { "type": "text", "aida": "Attention", "...backdrop keys...": "...", "blocks": [ ... ] } ]
}
```
Paths are looked up relative to the current folder, then the spec's folder, then the skill folder (so `assets/krishna-pics/lordkrishna3.jpeg` always works).

## Text blocks (`blocks`, top to bottom)
| key | meaning |
|---|---|
| `style` | `kicker` (lead-in above), `big` (headline, ALL CAPS), `body` (lines below) |
| `text` | `|` = line break. A line starting with `*` is amber. |
| `size` | override the font size (big: auto-fits from 190, or 140 on art/scene slides) |
| `accent` | `true` = the whole block amber |

## Slide keys
| key | meaning |
|---|---|
| `swipe` | label next to the arrow, e.g. `"SWIPE"` (cover only) |
| `cta` | last slide: centred amber call to action instead of the arrow |
| `arrow` | `false` hides the arrow |
| `cy` | frame slides: vertical centre of the text stack (default 0.46) |
| `ty` | art/scene slides: top of the text stack (default 0.50; scenes use 0.555) |

## Backdrop: pick ONE per carousel

**Video frame** (`bg`): `"bg": "frames/t174.png", "pan": 0.0–1.0, "zoom": 1.0+, "light": ~0.7–1.2`
- `pan` slides across a wide frame, `zoom` pushes in, `light` sets brightness (raise it as the story turns hopeful).

**Artwork** (`art`): `"art": {"path": "...", "fx": 0.5, "fy": 0.4, "zoom": 1.0, "y": null, "warm": 0.35, "fade": [0.27, 0.53]}, "light": 1.0`
- `fx`/`fy` set the focus point; `y` (0 = top … 1 = bottom of the picture) crops by height instead.
- `warm: 0` keeps cold or black-and-white pictures neutral.
- `fade` [start, end] sets where the dark text band begins.

**Krishna scene** (`scene`), see `krishna-series.md`:
```json
"scene": {"img": "assets/krishna-pics/lordkrishna3.jpeg", "tone": "gold|fear|lost|glory", "sparkles": false,
          "props": [{"type": "cat", "x": 290, "h": 140, "flip": true},
                    {"type": "palace", "x": 890, "w": 280, "state": "open"}]}
"scene": {"split": [ {left scene}, {right scene} ]}
```
- `x` is the prop's centre in slide pixels (0–1080); props stand on the horizon at y = 700.
- `cat.h` is its height in pixels (110–140 looks right); `palace.w` is its width (240–380).
- Optional `dy` nudges a prop up or down.
