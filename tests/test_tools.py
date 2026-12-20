"""Offline checks for public examples, transparent export and color sampling."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageSequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import asset_pipeline as assets
import palette_check as colors


class ProcessingTests(unittest.TestCase):
    def test_alpha_preserves_green_art(self):
        image = Image.new("RGBA", (4, 4), (0, 216, 86, 255))
        image.putpixel((0, 0), (0, 0, 0, 0))
        for background in ("auto", "alpha"):
            with self.subTest(background=background):
                result = assets.prepare_source(image, {"background": background})
                self.assertEqual(image.tobytes(), result.tobytes())

    def test_green_removal(self):
        image = Image.new("RGB", (4, 4), (0, 216, 86))
        image.putpixel((1, 1), (215, 70, 24))
        result = assets.prepare_source(image, {"background": "green"})
        self.assertEqual(result.getpixel((0, 0))[3], 0)
        self.assertEqual(result.getpixel((1, 1)), (215, 70, 24, 255))

    def test_ambiguous_output_names(self):
        for name in ("../outside.png", r"..\outside.png", "C:outside.png", "outside.gif"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                assets.validate_manifest({"static": [{"src": __file__, "filename": name}]})
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            assets.validate_manifest({"static": [
                {"src": __file__, "filename": "heart.png"},
                {"src": __file__, "filename": "Heart.PNG"},
            ]})

    def test_transparent_pixels_do_not_bias_sample(self):
        image = Image.new("RGBA", (7, 7), (255, 100, 0, 0))
        image.putpixel((3, 3), (8, 40, 210, 255))
        self.assertEqual(colors.sample_patch(image, 0.5, 0.5)["rgb"], [8, 40, 210])
        with self.assertRaisesRegex(ValueError, "Transparent"):
            colors.sample_patch(image, 0, 0)

    def test_color_balance_both_directions(self):
        red = colors.sample_patch(Image.new("RGB", (1, 1), (200, 50, 30)), 1, 1)
        blue = colors.sample_patch(Image.new("RGB", (1, 1), (20, 150, 230)), 0, 0)
        for ref, other, expected in [
            (blue, red, "FAIL_WARM_DRIFT"),
            (red, blue, "FAIL_COOL_DRIFT"),
            (blue, blue, "PASS"),
        ]:
            with self.subTest(expected=expected):
                self.assertTrue(colors.compare(ref, other)["verdict"].startswith(expected))

    def test_example_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            subprocess.run(
                [sys.executable, "scripts/asset_pipeline.py", "--manifest",
                 "examples/demo.json", "--out-dir", tmp],
                cwd=ROOT, check=True, stdout=subprocess.PIPE,
            )
            static = out / "static/heart.png"
            with Image.open(static) as png:
                self.assertEqual(png.size, (512, 512))
                self.assertEqual(png.mode, "RGBA")
                self.assertEqual(png.getpixel((0, 0))[3], 0)
                self.assertGreater(png.getpixel((256, 256))[3], 240)
            for path, size in [("gif/wave.gif", 512), ("gif_slack_128/wave_128.gif", 128)]:
                with self.subTest(path=path), Image.open(out / path) as gif:
                    self.assertEqual(gif.size, (size, size))
                    self.assertTrue(gif.is_animated)
                    self.assertEqual(gif.info["loop"], 0)
                    frames = set()
                    for frame in ImageSequence.Iterator(gif):
                        self.assertGreater(frame.info["duration"], 0)
                        rgba = frame.convert("RGBA")
                        self.assertEqual(rgba.getpixel((0, 0))[3], 0)
                        self.assertGreater(rgba.getpixel((size // 2, size // 2))[3], 240)
                        frames.add(rgba.tobytes())
                    self.assertGreaterEqual(len(frames), 4)
            self.assertLess((out / "gif_slack_128/wave_128.gif").stat().st_size, 128 * 1024)
            for name in ("preview_static.png", "preview_gif_keyframes.png"):
                with Image.open(out / "preview" / name) as sheet:
                    sheet.verify()
            report = subprocess.check_output(
                [sys.executable, "scripts/palette_check.py", "--ref", "examples/art/sprout-heart.png",
                 "--points", json.dumps({"face": [0.50, 0.47]}), "--audit", str(static),
                 "--ref-key", "face", "--audit-point", "0.50,0.47"], cwd=ROOT,
            )
            result = json.loads(report)
            self.assertTrue(result["audit"]["verdict"].startswith("PASS"))
            self.assertLess(max(map(abs, result["audit"]["delta_rgb"])), 10)

    def test_showcase_assets_and_vesper_color_audit(self):
        showcase = ROOT / "examples" / "showcase"
        expected = [
            f"{char}-{variant}.jpg"
            for char in ("vesper", "briar", "nori")
            for variant in ("ref", "without-skill", "with-skill")
        ]
        for filename in expected:
            path = showcase / filename
            self.assertTrue(path.is_file(), f"Missing showcase asset: {filename}")
            with Image.open(path) as im:
                self.assertEqual(im.size, (512, 512))

        with Image.open(showcase / "vesper-ref.jpg") as ref_im:
            ref_skin = colors.sample_patch(ref_im, 0.48, 0.25)
        with Image.open(showcase / "vesper-without-skill.jpg") as without_im:
            without_cmp = colors.compare(ref_skin, colors.sample_patch(without_im, 0.48, 0.35))
        with Image.open(showcase / "vesper-with-skill.jpg") as with_im:
            with_cmp = colors.compare(ref_skin, colors.sample_patch(with_im, 0.48, 0.32))

        self.assertLessEqual(without_cmp["temp_delta_b_minus_r"], -20)
        self.assertLessEqual(abs(with_cmp["temp_delta_b_minus_r"]), 5)

    def test_flush_bottom_static_alignment(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "flat_bust.png"
            im = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
            for y in range(20, 90):
                for x in range(20, 80):
                    im.putpixel((x, y), (80, 140, 220, 255))
            im.save(src)
            manifest = tmp_path / "manifest.json"
            manifest.write_text(json.dumps({
                "static": [{
                    "filename": "flush.png",
                    "src": str(src),
                    "background": "alpha",
                    "border": False,
                    "flush_bottom": True,
                }]
            }), encoding="utf-8")
            out = tmp_path / "out"
            subprocess.run(
                [sys.executable, "scripts/asset_pipeline.py", "--manifest", str(manifest),
                 "--out-dir", str(out), "--size", "128"],
                cwd=ROOT, check=True, stdout=subprocess.PIPE,
            )
            with Image.open(out / "static/flush.png") as png:
                self.assertEqual(png.size, (128, 128))
                # Bottom row center pixel must be opaque (flush against frame bottom)
                self.assertGreater(png.getpixel((64, 127))[3], 240)
                self.assertEqual(png.getpixel((0, 0))[3], 0)


if __name__ == "__main__":
    unittest.main()
