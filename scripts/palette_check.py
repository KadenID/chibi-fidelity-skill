#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Sample named surface colors and flag large changes in red/blue balance."""

import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image


def sample_patch(im: Image.Image, rx: float, ry: float, radius: int = 5):
    if not (0 <= rx <= 1 and 0 <= ry <= 1) or radius < 0:
        raise ValueError("Use coordinates in [0, 1] and a nonnegative radius")
    w, h = im.size
    cx, cy = min(w - 1, int(w * rx)), min(h - 1, int(h * ry))
    box = (max(0, cx - radius), max(0, cy - radius), min(w, cx + radius + 1), min(h, cy + radius + 1))
    pixels = np.asarray(im.crop(box).convert("RGBA"))
    if pixels[cy - box[1], cx - box[0], 3] < 128:
        raise ValueError(f"Transparent sample center at {rx}, {ry}. Select an interior region.")
    rgb = pixels[pixels[:, :, 3] >= 128, :3]
    r, g, b = map(int, np.median(rgb, axis=0))
    return {
        "hex": f"#{r:02X}{g:02X}{b:02X}",
        "rgb": [r, g, b],
        "b_minus_r": b - r,
        "temperature": "COOL" if b > r else "WARM" if r > b else "NEUTRAL",
    }


def compare(reference, candidate):
    a, b = reference["b_minus_r"], candidate["b_minus_r"]
    delta = b - a
    if a >= 0 and b <= -8:
        status = "FAIL_WARM_DRIFT"
    elif a <= 0 and b >= 8:
        status = "FAIL_COOL_DRIFT"
    else:
        status = "PASS"
    return {
        "candidate_sample": candidate,
        "delta_rgb": [y - x for x, y in zip(reference["rgb"], candidate["rgb"])],
        "temp_delta_b_minus_r": delta,
        "verdict": f"{status} (temp delta {delta:+d})",
    }


def main():
    parser = argparse.ArgumentParser(description="Compare color samples on corresponding surfaces")
    parser.add_argument("--ref", required=True, help="Reference image")
    parser.add_argument("--points", required=True, help="JSON object mapping labels to normalized [x,y]")
    parser.add_argument("--audit", help="Candidate image")
    parser.add_argument("--audit-point", default="0.50,0.48", help="Normalized x,y for candidate")
    parser.add_argument("--ref-key", "--ref-skin-key", dest="ref_key", help="Label in --points (default: surface)")
    parser.add_argument("--radius", type=int, default=5, help="Patch radius in pixels")
    args = parser.parse_args()

    try:
        pts = json.loads(args.points)
        if not isinstance(pts, dict) or not pts:
            raise ValueError("--points requires at least one named sample")
        with Image.open(args.ref) as ref:
            samples = {k: sample_patch(ref, float(x), float(y), args.radius) for k, (x, y) in pts.items()}
        result = {"reference": Path(args.ref).name, "samples": samples}
        if args.audit:
            key = args.ref_key
            if key is None:
                key = next((k for k in ("surface", "skin_or_fur") if k in samples), None)
                if key is None and len(samples) == 1:
                    key = next(iter(samples))
            if key not in samples:
                raise ValueError("Select --ref-key from: " + ", ".join(samples))
            x, y = map(float, args.audit_point.split(","))
            with Image.open(args.audit) as im:
                candidate = sample_patch(im, x, y, args.radius)
            audit = {"candidate": Path(args.audit).name, "reference_key": key, **compare(samples[key], candidate)}
            # Keep the legacy output field for existing automation.
            audit["candidate_skin"] = candidate
            result["audit"] = audit
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
