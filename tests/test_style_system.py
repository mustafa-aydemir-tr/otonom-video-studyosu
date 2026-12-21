"""Birim testleri: style_ledger, style_mirror ve sahne_denetle v2.3 kontrolleri."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from araclar.denetim import sahne_denetle

STYLE_LEDGER_PATH = REPO_ROOT / ".agents" / "skills" / "video-style-director" / "scripts" / "style_ledger.py"
STYLE_MIRROR_PATH = REPO_ROOT / ".agents" / "skills" / "video-style-critic" / "scripts" / "style_mirror.py"

try:
    from PIL import Image

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def _load_style_ledger():
    spec = importlib.util.spec_from_file_location("style_ledger_mod", STYLE_LEDGER_PATH)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_brief(
    video_id: str,
    ground_polarity: str = "light-warm",
    world_family: str = "print-press",
    base: str = "#EFE9DC",
    accent: str = "#C83228",
    display_font: str = "Playfair Display",
    body_font: str = "Plus Jakarta Sans",
    texture: str = "paper-grain",
) -> dict:
    return {
        "video_id": video_id,
        "title": f"Test {video_id}",
        "axes": {
            "ground_polarity": ground_polarity,
            "world_family": world_family,
            "layout_system": "split-duality",
            "type_class": "high-contrast-serif",
            "palette_logic": "paper-ink-spot",
            "motion_personality": "drawn-on-stroke",
            "texture": texture,
            "depth_model": "flat-2d",
            "iconography": "pictogram-line",
        },
        "palette": {"base": base, "ink": "#191715", "signal": accent, "support": ["#1F6357"]},
        "palette_accent": accent,
        "fonts": {"display": display_font, "body": body_font},
    }


class TestStyleLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.sl = _load_style_ledger()

    def test_ground_polarity_zorunlu_ve_glass_blur_reddedilir(self) -> None:
        missing_pol = _make_brief("v1")
        del missing_pol["axes"]["ground_polarity"]
        self.assertTrue(any("ground_polarity" in e for e in self.sl.validate(missing_pol)))

        glass = _make_brief("v2", texture="glass-blur")
        self.assertTrue(any("texture" in e for e in self.sl.validate(glass)))
        self.assertNotIn("glass-blur", self.sl.AXES["texture"])

    def test_zemin_rengi_ve_font_tekrari_mesafeyi_dusurur(self) -> None:
        ref = _make_brief("ref", ground_polarity="light-warm", base="#EFE9DC", display_font="Fraunces", body_font="DM Sans")
        same_font_base = _make_brief("a", ground_polarity="light-warm", world_family="cartography", base="#EFE9DC", display_font="Fraunces", body_font="DM Sans")
        diff_font_base = _make_brief("b", ground_polarity="blueprint-deep", world_family="cartography", base="#0B3D91", display_font="IBM Plex Mono", body_font="IBM Plex Sans")
        self.assertGreater(self.sl.distance(diff_font_base, ref), self.sl.distance(same_font_base, ref))

    def test_suggest_check_ve_add_keyframe_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger_file = Path(tmp) / "ledger.json"
            first = _make_brief("v01", ground_polarity="light-warm", world_family="print-press", base="#EFE9DC", display_font="Playfair Display")
            first_file = Path(tmp) / "v01.json"
            first_file.write_text(json.dumps(first, ensure_ascii=False), encoding="utf-8")

            r_add = subprocess.run(
                [sys.executable, str(STYLE_LEDGER_PATH), "add", str(first_file), "--ledger", str(ledger_file), "--keyframe", "acilis.png"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_add.returncode, 0, r_add.stderr)
            saved = json.loads(ledger_file.read_text(encoding="utf-8"))
            self.assertEqual(saved["videos"][0]["keyframe_path"], "acilis.png")

            r_sug = subprocess.run(
                [sys.executable, str(STYLE_LEDGER_PATH), "suggest", "--seed", "42", "--ledger", str(ledger_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_sug.returncode, 0, r_sug.stderr)
            sug = json.loads(r_sug.stdout)
            self.assertEqual(sug["banned_last_polarity"], "light-warm")
            self.assertNotEqual(sug["recommended_ground_polarity"], "light-warm")
            self.assertIn("playfair display", sug["recent_display_fonts"])

            same_pol = _make_brief("v02", ground_polarity="light-warm", world_family="cartography", base="#EFE9DC", accent="#0F766E", display_font="Oswald", body_font="Space Mono")
            same_pol["axes"]["layout_system"] = "map-with-pins"
            same_pol["axes"]["type_class"] = "mono"
            same_pol["axes"]["motion_personality"] = "scan-ring"
            same_pol["axes"]["texture"] = "cyanotype"
            same_file = Path(tmp) / "v02_same.json"
            same_file.write_text(json.dumps(same_pol, ensure_ascii=False), encoding="utf-8")
            r_same = subprocess.run(
                [sys.executable, str(STYLE_LEDGER_PATH), "check", str(same_file), "--ledger", str(ledger_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_same.returncode, 1)
            self.assertIn("POLARITY_REPEAT", r_same.stdout)

            bp = _make_brief("v02", ground_polarity="blueprint-deep", world_family="cartography", base="#0B3D91", accent="#38BDF8", display_font="IBM Plex Mono", body_font="IBM Plex Sans")
            bp["axes"]["layout_system"] = "map-with-pins"
            bp["axes"]["type_class"] = "mono"
            bp["axes"]["palette_logic"] = "complementary-duo"
            bp["axes"]["motion_personality"] = "scan-ring"
            bp["axes"]["texture"] = "cyanotype"
            bp["axes"]["iconography"] = "data-glyph"
            bp_file = Path(tmp) / "v02_bp.json"
            bp_file.write_text(json.dumps(bp, ensure_ascii=False), encoding="utf-8")
            r_bp = subprocess.run(
                [sys.executable, str(STYLE_LEDGER_PATH), "check", str(bp_file), "--ledger", str(ledger_file)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r_bp.returncode, 0, r_bp.stdout + r_bp.stderr)


class TestSahneDenetleZeminVeKutu(unittest.TestCase):
    def test_koyu_blueprint_zemin_gecer_koyu_saas_kutusu_kalir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            brief = _make_brief("bp", ground_polarity="blueprint-deep", base="#0B3D91")
            Path(tmp, "style-brief.json").write_text(json.dumps(brief, ensure_ascii=False), encoding="utf-8")
            Path(tmp, "s01.html").write_text(
                '<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><style>'
                'body{margin:0;background:#0B3D91;color:#CFE8FF;}'
                '#root{width:1920px;height:1080px;display:flex;align-items:center;justify-content:center;}'
                'h1{font-size:64px;}</style></head>'
                '<body><div id="root"><h1>Blueprint</h1></div></body></html>',
                encoding="utf-8",
            )
            self.assertTrue(sahne_denetle.denetle_html_ve_kutu_boyutu(tmp, []))

            Path(tmp, "s02_bad.html").write_text(
                '<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><style>'
                'body{margin:0;background:#0B3D91;color:#FFF;}'
                '#root{width:1920px;height:1080px;display:flex;align-items:center;justify-content:center;}'
                '.card{background:#0F172A;border-radius:16px;width:500px;height:300px;font-size:32px;}</style></head>'
                '<body><div id="root"><div class="card">Yasak Kutu</div></div></body></html>',
                encoding="utf-8",
            )
            self.assertFalse(sahne_denetle.denetle_html_ve_kutu_boyutu(tmp, []))


class TestStyleMirror(unittest.TestCase):
    @unittest.skipUnless(HAS_PIL, "Pillow kurulu değil")
    def test_style_mirror_uretir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ledger_file = Path(tmp) / "ledger.json"
            ledger_data = {"videos": [_make_brief("v01", ground_polarity="light-warm", base="#EFE9DC")]}
            ledger_file.write_text(json.dumps(ledger_data, ensure_ascii=False), encoding="utf-8")

            new_png = Path(tmp) / "new.png"
            Image.new("RGB", (1920, 1080), (11, 61, 145)).save(new_png)
            brief_file = Path(tmp) / "brief.json"
            brief_file.write_text(json.dumps(_make_brief("v02", ground_polarity="blueprint-deep", base="#0B3D91")), encoding="utf-8")
            out_png = Path(tmp) / "mirror.png"

            r = subprocess.run(
                [
                    sys.executable,
                    str(STYLE_MIRROR_PATH),
                    "--new", str(new_png),
                    "--brief", str(brief_file),
                    "--ledger", str(ledger_file),
                    "--out", str(out_png),
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(out_png.exists())
            with Image.open(out_png) as im:
                self.assertEqual(im.size[0], 1920)
                self.assertGreater(im.size[1], 500)


if __name__ == "__main__":
    unittest.main()
