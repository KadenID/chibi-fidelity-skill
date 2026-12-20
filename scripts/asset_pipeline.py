#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Export PNG stickers and looping GIFs from artwork and 2×2 sprite sheets.

The border is computed by dilating the alpha mask with a circular footprint.
See THIRD_PARTY_NOTICES.md for workflow references and dependency information.
"""

import argparse
import json
from pathlib import Path, PureWindowsPath
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter


def remove_chroma_green(im: Image.Image) -> Image.Image:
    """Cleanly key out flat chroma-key green (#00D856) with anti-aliased edge and green despill."""
    rgb = np.array(im.convert("RGB"), dtype=np.float32)
    r, g, b = rgb[:, :, 0], rgb[:, :, 1], rgb[:, :, 2]
    max_rb = np.maximum(r, b)
    g_excess = g - max_rb

    is_green_region = (g > 72.0) & (g_excess > 9.0)
    ramp = np.clip((36.0 - g_excess) / (36.0 - 12.0), 0.0, 1.0)
    alpha = np.where(is_green_region, ramp, 1.0)
    alpha = np.where((g > 105.0) & (g_excess > 30.0), 0.0, alpha)

    # Despill green on edge/remaining pixels so zero green halo survives
    spill = np.maximum(0.0, g - max_rb)
    g_clean = np.where(spill > 2.0, max_rb + spill * 0.04, g)
    edge_mask = (alpha > 0.0) & (alpha < 0.98) & (spill > 5.0)
    r_clean = np.where(edge_mask, r * 0.94, r)
    b_clean = np.where(edge_mask, b * 0.94, b)

    out = np.zeros((rgb.shape[0], rgb.shape[1], 4), dtype=np.uint8)
    out[:, :, 0] = np.clip(r_clean, 0, 255).astype(np.uint8)
    out[:, :, 1] = np.clip(g_clean, 0, 255).astype(np.uint8)
    out[:, :, 2] = np.clip(b_clean, 0, 255).astype(np.uint8)
    out[:, :, 3] = np.clip(alpha * 255.0, 0, 255).astype(np.uint8)
    return Image.fromarray(out)


def prepare_source(im: Image.Image, spec: dict) -> Image.Image:
    """Choose the background once per source so all sprite cells use the same mode."""
    mode = spec.get("background", "auto")
    if mode not in ("auto", "alpha", "green"):
        raise ValueError("background must be auto, alpha or green")
    rgba = im.convert("RGBA")
    if mode == "alpha" or (mode == "auto" and rgba.getchannel("A").getextrema()[0] < 255):
        return rgba
    return remove_chroma_green(rgba)


def circular_dilate(alpha_arr: np.ndarray, radius: int) -> np.ndarray:
    """Vectorized circular dilation for smooth rounded die-cut sticker outlines."""
    if radius <= 0:
        return alpha_arr
    h, w = alpha_arr.shape
    padded = np.pad(alpha_arr, radius, mode="constant", constant_values=0)
    out = np.zeros_like(alpha_arr)
    r2 = radius * radius
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= r2:
                y0 = radius + dy
                x0 = radius + dx
                np.maximum(out, padded[y0:y0 + h, x0:x0 + w], out=out)
    return out


def tight_crop_rgba(im: Image.Image, alpha_thresh: int = 35):
    arr = np.array(im)
    mask = arr[:, :, 3] > alpha_thresh
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return im, (0, 0, im.width, im.height)
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    return im.crop((x0, y0, x1, y1)), (x0, y0, x1, y1)


def apply_bust_up_crop(im: Image.Image, keep_ratio: float | None, line_color=(66, 52, 62, 255), line_px: int = 4) -> Image.Image:
    """Optionally crop a full-body SD sprite to a clean bust-up close-up with a neat bottom closure line."""
    if not keep_ratio or keep_ratio >= 0.99:
        return im
    w, h = im.size
    cut_y = max(16, int(round(h * keep_ratio)))
    cropped = im.crop((0, 0, w, cut_y)).copy()
    arr = np.array(cropped)
    # Draw a crisp comic bottom closure line only across opaque foreground pixels along the cut edge
    band = arr[max(0, cut_y - line_px):cut_y, :, 3] > 120
    has_fg = np.any(band, axis=0)
    if np.any(has_fg):
        for dy in range(max(0, cut_y - line_px), cut_y):
            row_mask = has_fg & (arr[dy, :, 3] > 80)
            arr[dy, row_mask, 0] = line_color[0]
            arr[dy, row_mask, 1] = line_color[1]
            arr[dy, row_mask, 2] = line_color[2]
            arr[dy, row_mask, 3] = 255
    cropped = Image.fromarray(arr)
    # Re-tighten horizontally after removing lower coat tails/legs
    tight, _ = tight_crop_rgba(cropped)
    return tight


def add_sticker_border(rgba: Image.Image, border_px: int = 10, hard_edge: bool = False, drop_shadow: bool = True) -> Image.Image:
    """Add crisp white die-cut sticker border (+ subtle drop shadow for PNG)."""
    arr = np.array(rgba)
    alpha = arr[:, :, 3]
    core = np.where(alpha >= 120, 255, 0).astype(np.uint8)
    dilated = circular_dilate(core, border_px)

    if not hard_edge:
        border_mask = Image.fromarray(dilated).filter(ImageFilter.GaussianBlur(0.8))
    else:
        border_mask = Image.fromarray(dilated)

    canvas = Image.new("RGBA", rgba.size, (0, 0, 0, 0))

    if drop_shadow and not hard_edge:
        shadow_alpha = Image.fromarray(dilated, mode="L").filter(ImageFilter.GaussianBlur(4.0))
        shadow_arr = np.array(shadow_alpha, dtype=np.float32) * (58.0 / 255.0)
        shadow = Image.new("RGBA", rgba.size, (42, 26, 48, 0))
        shadow.putalpha(Image.fromarray(shadow_arr.astype(np.uint8)))
        canvas.alpha_composite(shadow, (0, 4))

    white_layer = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
    white_layer.putalpha(border_mask)
    canvas.alpha_composite(white_layer)
    canvas.alpha_composite(rgba)
    return canvas


def rgba_to_gif_palette_frame(rgba: Image.Image, max_colors: int = 127) -> Image.Image:
    """Convert RGBA frame to crisp 1-bit transparent paletted 'P' frame for GIF."""
    arr = np.array(rgba)
    transparent_mask = arr[:, :, 3] < 128

    rgb = Image.new("RGB", rgba.size, (255, 255, 255))
    rgb.paste(rgba, mask=rgba.split()[3])

    q = rgb.quantize(colors=max_colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    q_arr = np.array(q, dtype=np.uint8)
    q_arr[transparent_mask] = max_colors

    pal = (q.getpalette() or [])[:max_colors * 3]
    while len(pal) < 256 * 3:
        pal.extend([0, 0, 0])
    pal[max_colors * 3: max_colors * 3 + 3] = [255, 0, 255]

    out = Image.fromarray(q_arr)
    out.putpalette(pal)
    out.info["transparency"] = max_colors
    return out


def preview_font():
    for name in ("NotoSansKR-Bold.ttf", "malgun.ttf", "AppleGothic.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, 14)
        except OSError:
            continue
    return ImageFont.load_default()


def process_static(specs: list, out_dir: Path, preview_dir: Path, canvas_size: int = 512, border_px: int = 10):
    out_dir.mkdir(parents=True, exist_ok=True)
    previews = []
    max_content = canvas_size - border_px * 2 - 24

    for item in specs:
        with Image.open(item["src"]) as im:
            keyed = prepare_source(im, item)
        cropped, _ = tight_crop_rgba(keyed)
        cropped = apply_bust_up_crop(cropped, item.get("bust_crop_ratio"), line_px=5)

        use_border = item.get("border", True)
        flush_bottom = bool(item.get("flush_bottom", False))
        pad_px = (border_px + 12) if use_border else (4 if flush_bottom else 12)
        usable_w = canvas_size - pad_px * 2
        usable_h = canvas_size - (pad_px if flush_bottom else pad_px * 2)
        if not flush_bottom:
            scale = min(max_content / cropped.width, max_content / cropped.height)
        else:
            scale = min(usable_w / cropped.width, usable_h / cropped.height)
        nw, nh = max(1, round(cropped.width * scale)), max(1, round(cropped.height * scale))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

        char_layer = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
        px = (canvas_size - nw) // 2
        if flush_bottom:
            bottom_pad = border_px if use_border else 0
            py = max(0, canvas_size - bottom_pad - nh)
        else:
            # Bust-up stickers look best slightly bottom-grounded with breathing room on top
            py = canvas_size - border_px - 14 - nh
            if py < border_px + 10:
                py = (canvas_size - nh) // 2
        char_layer.alpha_composite(resized, (px, py))

        sticker = add_sticker_border(char_layer, border_px=border_px) if use_border else char_layer
        out_path = out_dir / item["filename"]
        sticker.save(out_path, format="PNG", optimize=True)
        print(f"  [STATIC] {out_path.name} ({canvas_size}x{canvas_size}, {out_path.stat().st_size/1024:.1f} KB)")
        previews.append((item["filename"], sticker))

    if previews:
        cols = len(previews)
        cell = 260
        sheet = Image.new("RGBA", (cols * cell, cell + 36), (43, 45, 56, 255))
        d = ImageDraw.Draw(sheet)
        for y in range(0, cell, 18):
            for x in range(0, cols * cell, 18):
                if ((x // 18) + (y // 18)) % 2 == 0:
                    d.rectangle([x, y, x + 17, y + 17], fill=(54, 57, 70, 255))
        font = preview_font()
        for idx, (fname, img) in enumerate(previews):
            thumb = img.resize((cell - 16, cell - 16), Image.Resampling.LANCZOS)
            sheet.alpha_composite(thumb, (idx * cell + 8, 8))
            d.text((idx * cell + 12, cell + 8), fname.replace(".png", ""), font=font, fill=(235, 238, 245, 255))
        preview_dir.mkdir(parents=True, exist_ok=True)
        sheet.convert("RGB").save(preview_dir / "preview_static.png")


def default_sequence(mode: str):
    """Beat-tuned animation schedules: (quad_idx, dx, dy, duration_ms)."""
    if mode == "wave":
        return [
            (0, -3, 2, 145), (1, 0, -4, 145), (2, 3, 2, 145), (3, 0, -3, 145),
            (0, -3, 2, 145), (1, 0, -4, 145), (2, 3, 2, 145), (3, 0, -3, 145),
        ]
    if mode in ("impact", "headbutt"):
        return [
            (0, 0, 0, 200),
            (1, 0, 8, 210),
            (1, -2, 10, 120),
            (2, -10, -8, 115),
            (2, 9, -4, 115),
            (2, -5, -6, 115),
            (3, 4, 2, 210),
            (3, 0, 0, 220),
        ]
    if mode == "love":
        return [
            (0, 0, 2, 175), (1, 0, -2, 165), (2, 0, -6, 175), (3, 0, -3, 205),
            (3, 0, 0, 185), (2, 0, -4, 165), (1, 0, 0, 165), (0, 0, 2, 175),
        ]
    if mode == "panic":
        return [
            (0, -6, 0, 110), (1, 6, -3, 110), (0, -6, 2, 110), (1, 6, -2, 110),
            (2, -5, -5, 125), (2, 5, -3, 120), (3, -3, 3, 140), (3, 3, 3, 140),
        ]
    if mode in ("reveal", "experiment"):
        return [
            (0, 0, 4, 195), (1, 0, 0, 175), (1, 0, -3, 145), (2, 0, -14, 165),
            (2, 0, -9, 145), (3, 0, 3, 175), (3, 0, 0, 230), (0, 0, 2, 160),
        ]
    return [(0, 0, 0, 180), (1, 0, -3, 180), (2, 0, 0, 180), (3, 0, -3, 180)]


def process_gifs(specs: list, out_dir: Path, slack_dir: Path, preview_dir: Path, canvas_size: int = 512, border_px: int = 9):
    out_dir.mkdir(parents=True, exist_ok=True)
    slack_dir.mkdir(parents=True, exist_ok=True)
    contact_rows = []
    max_content = canvas_size - border_px * 2 - 28

    for item in specs:
        with Image.open(item["src"]) as im:
            sheet = prepare_source(im, item)
        W, H = sheet.size
        hw, hh = W // 2, H // 2
        quads = [
            sheet.crop((0, 0, hw, hh)),
            sheet.crop((hw, 0, W, hh)),
            sheet.crop((0, hh, hw, H)),
            sheet.crop((hw, hh, W, H)),
        ]
        bust_ratio = item.get("bust_crop_ratio")
        cropped_quads = [
            apply_bust_up_crop(tight_crop_rgba(q)[0], bust_ratio, line_px=3)
            for q in quads
        ]

        max_cw = max(c.width for c in cropped_quads)
        max_ch = max(c.height for c in cropped_quads)
        common_scale = min(max_content / max_cw, max_content / max_ch)

        base_frames = [
            c.resize((max(1, round(c.width * common_scale)), max(1, round(c.height * common_scale))), Image.Resampling.LANCZOS)
            for c in cropped_quads
        ]

        seq = default_sequence(item.get("mode", "default"))
        rendered_rgba = []
        durations = []
        baseline_y = canvas_size - border_px - 14

        for qidx, dx, dy, dur in seq:
            fr = base_frames[qidx]
            char_layer = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
            px = max(border_px + 4, min((canvas_size - fr.width) // 2 + dx, canvas_size - border_px - 4 - fr.width))
            py = max(border_px + 4, min(baseline_y - fr.height + dy, canvas_size - border_px - 4 - fr.height))
            char_layer.alpha_composite(fr, (px, py))

            # Crisp hard outer edge for zero-artifact 1-bit GIF transparency
            frame_img = (add_sticker_border(char_layer, border_px=border_px, hard_edge=True, drop_shadow=False)
                         if item.get("border", True) else char_layer)
            rendered_rgba.append(frame_img)
            durations.append(dur)

        # Main GIF uses the requested canvas size.
        pal_frames = [rgba_to_gif_palette_frame(fr, max_colors=127) for fr in rendered_rgba]
        out_gif = out_dir / item["filename"]
        pal_frames[0].save(
            out_gif,
            save_all=True,
            append_images=pal_frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
            transparency=127,
            optimize=True,
        )

        # Save 128x128 Slack-optimized GIF (<128KB check)
        slack_frames = [
            rgba_to_gif_palette_frame(fr.resize((128, 128), Image.Resampling.LANCZOS), max_colors=63)
            for fr in rendered_rgba
        ]
        out_slack = slack_dir / (out_gif.stem + "_128.gif")
        slack_frames[0].save(
            out_slack,
            save_all=True,
            append_images=slack_frames[1:],
            duration=durations,
            loop=0,
            disposal=2,
            transparency=63,
            optimize=True,
        )
        kb_hd = out_gif.stat().st_size / 1024
        kb_sl = out_slack.stat().st_size / 1024
        slack_ok = "OK" if kb_sl <= 128.0 else "OVER_128KB"
        print(f"  [GIF] {out_gif.name} (512px: {kb_hd:.1f} KB | Slack 128px: {kb_sl:.1f} KB [{slack_ok}])")

        # Keep the 4 distinct base beat renders for contact sheet
        unique_snaps = []
        seen = set()
        for (qidx, _, _, _), img in zip(seq, rendered_rgba):
            if qidx not in seen:
                seen.add(qidx)
                unique_snaps.append(img)
        contact_rows.append((item["filename"], unique_snaps[:4]))

    if contact_rows:
        cell = 200
        label_w = 180
        grid = Image.new("RGBA", (4 * cell + label_w, len(contact_rows) * cell), (43, 45, 56, 255))
        d = ImageDraw.Draw(grid)
        for y in range(0, len(contact_rows) * cell, 18):
            for x in range(label_w, 4 * cell + label_w, 18):
                if ((x // 18) + (y // 18)) % 2 == 0:
                    d.rectangle([x, y, x + 17, y + 17], fill=(54, 57, 70, 255))
        font = preview_font()
        for r_idx, (fname, snaps) in enumerate(contact_rows):
            d.text((12, r_idx * cell + cell // 2 - 10), fname.replace(".gif", ""), font=font, fill=(235, 238, 245, 255))
            for c_idx, simg in enumerate(snaps):
                thumb = simg.resize((cell - 14, cell - 14), Image.Resampling.LANCZOS)
                grid.alpha_composite(thumb, (label_w + c_idx * cell + 7, r_idx * cell + 7))
        preview_dir.mkdir(parents=True, exist_ok=True)
        grid.convert("RGB").save(preview_dir / "preview_gif_keyframes.png")


def validate_manifest(manifest):
    """Check output names and sources before writing any files."""
    if not isinstance(manifest, dict) or not (manifest.get("static") or manifest.get("gif")):
        raise ValueError("Provide a non-empty static or gif list")
    for kind, suffix in (("static", ".png"), ("gif", ".gif")):
        seen = set()
        items = manifest.get(kind, [])
        if not isinstance(items, list):
            raise ValueError(f"{kind} must be a list")
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                raise ValueError(f"{kind}[{i}] must be an object")
            name = item.get("filename")
            if (not isinstance(name, str) or name != PureWindowsPath(name).name
                    or ":" in name or Path(name).suffix.lower() != suffix):
                raise ValueError(f"{kind}[{i}] requires a plain {suffix} filename without a directory")
            if name.casefold() in seen:
                raise ValueError(f"Duplicate output filename: {name}")
            seen.add(name.casefold())
            src = item.get("src")
            if not isinstance(src, str) or not Path(src).is_file():
                raise ValueError(f"Missing input for {name}: {src}")
            if item.get("background", "auto") not in ("alpha", "green", "auto"):
                raise ValueError(f"Invalid background for {name}")
            if not isinstance(item.get("border", True), bool):
                raise ValueError(f"border must be a boolean for {name}")
            ratio = item.get("bust_crop_ratio")
            if ratio is not None and (type(ratio) not in (int, float) or not 0 < ratio <= 1):
                raise ValueError(f"bust_crop_ratio must be in (0, 1] for {name}")


def main():
    parser = argparse.ArgumentParser(description="Chibi Fidelity Skill Post-Processing Pipeline")
    parser.add_argument("--manifest", required=True, help="Path to JSON manifest listing static and gif specs")
    parser.add_argument("--out-dir", required=True, help="Output base directory")
    parser.add_argument("--size", type=int, default=512, help="Canvas size (default: 512)")
    args = parser.parse_args()

    if args.size < 64:
        parser.error("--size must be at least 64 pixels")
    try:
        manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8-sig"))
        validate_manifest(manifest)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    out_base = Path(args.out_dir)

    if manifest.get("static"):
        print("=== Processing Static Bust-Up Emoticons ===")
        process_static(manifest["static"], out_base / "static", out_base / "preview", canvas_size=args.size)
    if manifest.get("gif"):
        print("=== Processing Animated Bust-Up GIFs ===")
        process_gifs(manifest["gif"], out_base / "gif", out_base / "gif_slack_128", out_base / "preview", canvas_size=args.size)
    print("DONE!")


if __name__ == "__main__":
    main()
