# Third-party notices

The [MIT license](LICENSE) covers the contributions to Chibi Fidelity Skill. This page distinguishes project references from installed software. The linked notices preserve the upstream terms at the revisions consulted.

## Workflow references

These projects informed the design or were consulted for comparison. Each source link points to a fixed revision. The license files in `licenses/` accompany the credits. No upstream skill installation, model account or upstream service is required for the local Python tools.

| Project and material consulted | What it informed | Upstream terms |
| --- | --- | --- |
| [Jim Liu · baoyu-image-gen](https://github.com/JimLiu/baoyu-skills/blob/bf1ff076e25f8da4a339eb1c8cf03361fea5ea4c/skills/baoyu-image-gen/SKILL.md) | Keeping a subject recognizable across changes | [MIT](licenses/JimLiu.txt) |
| [Scenario · consistency](https://github.com/scenario-labs/skills/blob/ba5474f9524b504f77834029e88bc6eac863325d/skills/scenario-consistency/SKILL.md) and [sprite animation](https://github.com/scenario-labs/skills/blob/ba5474f9524b504f77834029e88bc6eac863325d/skills/scenario-sprite-animation/SKILL.md) | Reference images, stable poses and loop review | [MIT](licenses/scenario-labs.txt) |
| [MiniMax · gif-sticker-maker](https://github.com/MiniMax-AI/skills/blob/02853d885acb1abc157477ce00c4d98a8ed14a71/skills/gif-sticker-maker/SKILL.md) | Comparing sticker production workflows | [MIT](licenses/MiniMax-AI.txt) |
| [Anthropic · slack-gif-creator](https://github.com/anthropics/skills/blob/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/slack-gif-creator/SKILL.md) | Emoji dimensions, timing, color count and file size | [Apache-2.0](licenses/anthropics.txt) |
| [Kaomei · mouse-pointer-theme-maker](https://github.com/kaomei/mouse-pointer-theme-maker/blob/e84359c64dcbb58dcc8a01b5c4389c7175964e6a/SKILL.md) | Establishing a style reference and checking cursor hotspots | [MIT](licenses/kaomei.txt) |
| [SpriteCook · skills](https://github.com/SpriteCook/skills/blob/73e630132eb24507b2a8e1973c2521f9dd36d8c5/README.md) | Separating reference roles and checking alpha edges | [MIT](licenses/SpriteCook.txt) |
| [freestylefly · GPT Image style library](https://github.com/freestylefly/awesome-gpt-image-2/blob/1622bb6547f7044acfcc7391af548e72d1b47029/agents/skills/gpt-image-2-style-library/SKILL.md) | Comparing prompt formats | [MIT](licenses/freestylefly.txt) |

The sticker exporter creates its own outline by expanding the alpha mask with a circular footprint. MiniMax describes an outline around caption text. The exporter reads 2×2 sheets directly with Pillow and NumPy. No external GIF conversion program is needed.

## Runtime dependencies

- [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE) handles images, palettes and encoders.
- [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) handles pixel arrays and color sampling.

Install these packages separately with [requirements.txt](requirements.txt). Their distributions retain their own notices, including those of any bundled components.

## Artwork

The before-and-after showcase characters (Vesper, Briar, Nori) and the Sprout demo robot illustrations are original artwork generated for this project. Sprout's corresponding GIF and PNG previews were produced by the local exporter. No artwork from the credited projects is included. The project license grants no rights to third-party characters, trademarks, example galleries, reference material or external services. See the [Kaomei usage notes](https://github.com/kaomei/mouse-pointer-theme-maker/blob/e84359c64dcbb58dcc8a01b5c4389c7175964e6a/README.md) and the [style library’s third-party content statement](https://github.com/freestylefly/awesome-gpt-image-2/blob/1622bb6547f7044acfcc7391af548e72d1b47029/docs/disclaimer.md) before reusing material from those projects.
