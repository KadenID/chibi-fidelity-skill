# Chibi Fidelity Skill

[한국어](README.ko.md) · [Agent instructions](SKILL.md) · [MIT](LICENSE)

> **Change the proportions. Keep the character.**

Turn regular-proportion character references into recognizable SD (chibi) stickers, emoticons, looping GIF sprite sheets, and mouse pointer designs without losing facial impression, color temperature, or 3D structure. Pairs structured agent instructions with two offline Python tools for transparent PNG/GIF export and color-sample auditing.

## Before & after: 3 original characters

At a glance, generic chibi outputs often look "cute enough"—until you compare them against the reference. Each comparison below uses the **same original reference**, the **same image model**, and the **same pose request**:

- **Without Skill**: a normal short chibi sticker prompt with the reference attached.
- **With Skill**: the same request guided by [SKILL.md](SKILL.md), [the fidelity protocol](references/character-fidelity-protocol.md), and [the style guide](references/style-guide.md).

### 1. Vesper *(Archivist)* — Impression, eye shape & cool skin temperature

| Reference | Without Skill | With Skill |
| :---: | :---: | :---: |
| <img src="examples/showcase/vesper-ref.jpg" width="256" alt="Vesper original reference"> | <img src="examples/showcase/vesper-without-skill.jpg" width="256" alt="Vesper SD without skill"> | <img src="examples/showcase/vesper-with-skill.jpg" width="256" alt="Vesper SD with skill"> |

| What to look for | ❌ Without Skill | ✅ With Skill |
| --- | --- | --- |
| **Skin color temperature** | Drifts to warm peach + pink blush (`#FBE8D9`, forehead `B−R` Δ `-30`, cheek Δ `-44`) | Locks cool porcelain tone (`#EDE7EA`, forehead Δ `+1`, cheek Δ `+3`, zero blush) |
| **Eyes & mouth** | Softens into big glossy eyes + cheerful smiling mouth | Preserves narrow half-lidded amber eyes + calm flat mouth |
| **Character aura** | Reads like a friendly younger mascot | Keeps her tired, unimpressed adult archivist persona |

### 2. Briar *(Horned Ranger)* — 3/4 horn foreshortening, occlusion & costume details

| Reference | Without Skill | With Skill |
| :---: | :---: | :---: |
| <img src="examples/showcase/briar-ref.jpg" width="256" alt="Briar original reference"> | <img src="examples/showcase/briar-without-skill.jpg" width="256" alt="Briar SD without skill"> | <img src="examples/showcase/briar-with-skill.jpg" width="256" alt="Briar SD with skill"> |

| What to look for | ❌ Without Skill | ✅ With Skill |
| --- | --- | --- |
| **3/4 horn perspective** | Pastes front-view head & horns onto a back-turned cloak | Anchors both ridged horns inside the hairline with far-horn foreshortening & occlusion |
| **Dropped features** | Far pointed ear and diagonal leather chest strap + brass buckle disappear | Preserves both pointed ears, diagonal leather chest strap, buckle, and leaf trim |
| **Expression & hand** | Turns into a blushing open-mouth kid grin with an awkward thumb angle | Keeps his sly closed fanged smirk and natural thumb-to-chest gesture |

### 3. Nori *(Clockwork Courier)* — Mechanical joints, prop fidelity & anti-hallucination

| Reference | Without Skill | With Skill |
| :---: | :---: | :---: |
| <img src="examples/showcase/nori-ref.jpg" width="256" alt="Nori original reference"> | <img src="examples/showcase/nori-without-skill.jpg" width="256" alt="Nori SD without skill"> | <img src="examples/showcase/nori-with-skill.jpg" width="256" alt="Nori SD with skill"> |

| What to look for | ❌ Without Skill | ✅ With Skill |
| --- | --- | --- |
| **Hallucinated parts** | Invents a **brown fingerless glove** on her bare human left hand | Keeps her **bare human left hand** exactly as in the reference |
| **Prosthetic & prop** | Warps the ceramic/brass elbow joint and mutates the small spanner into a giant monkey wrench | Preserves the shoulder pauldron, gear elbow, and small fixed open/box-end brass spanner |
| **Eyes & hinged loupe** | Star-sparkle baby eyes + oversized goggles with floating loupe | Focused teal eyes, confident toothy grin, and cleanly hinged magnifier loupe |

Exact prompts for all nine images are documented in [examples/artwork.md](examples/artwork.md).

## What is included

| Workflow | Handled by | Details |
| --- | --- | --- |
| **Static SD stickers & emoticons** | Skill + `asset_pipeline.py` | Locks impression, color temperature, silhouette, and exports 512px transparent PNGs with optional die-cut borders |
| **Consistent multi-pose sets** | Skill (`SKILL.md`) | Completes one deliverable anchor cut first, then adapts perspective and occlusion per pose without copy-pasting |
| **2×2 looping GIF sprite sheets** | Skill + `asset_pipeline.py` | Guides 4-frame sheet layout and exports 512px + 128px looping GIFs with timing presets and size checks |
| **Surgical partial edits** | Skill (`style-guide.md`) | Fixes only the broken part and touching boundary without drifting unaffected features |
| **Mouse pointer design** | Skill (`style-guide.md`) | Covers hotspot clearance, state readability, and small-size simplification (OS cursor packaging uses external tools) |
| **Color-drift audit** | `palette_check.py` | Measures median RGB, `delta_rgb`, and red-vs-blue balance (`B−R`) on matching surfaces |

## Install & use the skill

Clone directly into your project's skill directory so `SKILL.md` sits inside `chibi-fidelity-skill/`:

```sh
# Generic / Codex / Antigravity / Orca workspace
git clone https://github.com/KadenID/chibi-fidelity-skill.git .agents/skills/chibi-fidelity-skill

# Claude Code (project skill directory)
git clone https://github.com/KadenID/chibi-fidelity-skill.git .claude/skills/chibi-fidelity-skill
```

Any agent that reads local files can also load [SKILL.md](SKILL.md) directly.

> **Language note**: `SKILL.md` and `references/*.md` are authored in Korean. Modern multilingual frontier models (Claude, GPT, Gemini) follow them directly even when you prompt in English.

Attach a character reference you have rights to use—or name an existing character when your agent can look up references—and ask an image-capable agent for a specific pose or reaction:

> Use $chibi-fidelity-skill to make a 2.2-head chibi sticker of this character in 3/4 view adjusting her glasses. Keep her cool porcelain skin tone, half-lidded eyes, flat expression, asymmetric hairpin side, and half-rim glasses foreshortening.

When no image is attached for an existing character, the skill instructs the agent to locate and inspect **official artwork first** (using high-craft fanart only as a secondary angle/expression aid without overriding official details) instead of guessing costume specifics from text memory.

## Repository layout

```text
chibi-fidelity-skill/
├── SKILL.md                                 # Core agent workflow & audit order
├── references/
│   ├── character-fidelity-protocol.md       # Impression lock, 3D attachment, perspective & fixes
│   └── style-guide.md                       # Prompt assembly, GIF sheets, partial edits & cursors
├── scripts/
│   ├── asset_pipeline.py                    # Transparent PNG & looping GIF exporter (512px / 128px)
│   └── palette_check.py                     # Surface RGB & color-temperature (B−R) auditor
├── examples/
│   ├── showcase/                            # 3 original characters (Reference / Without / With)
│   ├── art/ & preview/                      # Offline Sprout demo inputs & sample outputs
│   ├── demo.json & manifest.example.json    # Pipeline manifest templates
│   └── artwork.md                           # Full prompts used for all example artwork
├── tests/test_tools.py                      # Offline unit & regression checks
├── LICENSE & THIRD_PARTY_NOTICES.md         # MIT license & upstream workflow references
└── licenses/                                # Upstream license copies
```

## Offline export & color-audit tools

Both Python scripts run locally with Python 3.10+ (no image model or API key required).

<p align="center">
  <img src="examples/preview/heart.png" width="136" alt="Sprout holding a heart">
  <img src="examples/art/sprout-sheet.png" width="136" alt="Four source poses on a 2 by 2 grid">
  <img src="examples/preview/wave.gif" width="136" alt="Animated wave rendered from the four poses">
</p>

*Included offline pipeline demo (Sprout): 512px transparent PNG, 2×2 source sheet, and 128px looping GIF.*

```sh
python -m pip install -r requirements.txt
python scripts/asset_pipeline.py --manifest examples/demo.json --out-dir output
```

- Outputs go to `output/static/heart.png` (512px PNG with white border), `output/gif/wave.gif` (512px GIF), `output/gif_slack_128/wave_128.gif` (128px GIF + size check), and `output/preview/`.
- Copy [examples/demo.json](examples/demo.json) to `manifest.json` (see [examples/manifest.example.json](examples/manifest.example.json) for `"background": "alpha" | "green" | "auto"`, `"border": true | false`, `"flush_bottom": true | false`, `"bust_crop_ratio"`, and GIF `"mode": "wave" | "impact" | "love" | "panic" | "reveal"`), then run `python scripts/asset_pipeline.py --manifest manifest.json --out-dir output/custom --size 512`.

### Check color drift

Compare Vesper's forehead skin patch between the reference and the skill-guided SD output (swap in `vesper-without-skill.jpg` to observe the `-30` warm drift). For Windows PowerShell quoting, see [PowerShell examples](README.ko.md#powershell).

```sh
python scripts/palette_check.py --ref examples/showcase/vesper-ref.jpg --points '{"skin":[0.48,0.25]}' --audit examples/showcase/vesper-with-skill.jpg --ref-key skin --audit-point 0.48,0.32
```

Run the offline test suite:

```sh
python -m unittest discover -s tests -v
```

## License and credits

[MIT](LICENSE) · [References, upstream licenses and dependencies](THIRD_PARTY_NOTICES.md) · [Example artwork and prompts](examples/artwork.md)

All showcase characters (Vesper, Briar, Nori) and the Sprout demo robot are original characters created for this repository. Check rights to any third-party characters or references before publishing your own examples.
