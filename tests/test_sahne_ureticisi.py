"""Birim testleri: araclar.motor.sahne_ureticisi."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from araclar.denetim import sahne_denetle
from araclar.motor import sahne_ureticisi as su


class TestMetinKacisVeParametre(unittest.TestCase):
    def test_esc_html_ozel_karakterler(self) -> None:
        raw = '<div title="x">a & b</div>'
        escaped = su.esc(raw)
        self.assertNotIn("<div", escaped)
        self.assertIn("&lt;div", escaped)
        self.assertIn("&amp;", escaped)
        self.assertIn("&quot;x&quot;", escaped)

    def test_escape_ffmpeg_drawtext(self) -> None:
        raw = "Oran 16:9 %50 [deneme], a;b 'c' \\d"
        out = su.escape_ffmpeg_drawtext(raw)
        self.assertIn("16\\:9", out)
        self.assertIn("\\%50", out)
        self.assertIn("\\[deneme\\]", out)
        self.assertIn("a\\;b", out)
        self.assertIn("\\,", out)
        self.assertIn("\\'", out)
        self.assertIn("\\\\d", out)

    def test_require_param_eksikse_hata_verir(self) -> None:
        with self.assertRaises(ValueError):
            su.require_param({}, "title", "s01", "G1_DEV_YAZI")
        with self.assertRaises(ValueError):
            su.require_param({"cards": []}, "cards", "s01", "YIRTIK_KAGIT_KART")
        self.assertEqual(su.require_param({"title": "Ok"}, "title", "s01", "G1_DEV_YAZI"), "Ok")


class TestTurkceKelimeVeZamanSemasi(unittest.TestCase):
    def test_kisa_kelime_yanlis_pozitif_engeli(self) -> None:
        kelimeler = [
            {"k": "Değişiklik", "bas": 1.0},
            {"k": "genel", "bas": 2.0},
            {"k": "vardır", "bas": 3.0},
            {"k": "iş", "bas": 4.2},
            {"k": "iş'e", "bas": 4.8},
        ]
        scene = {"id": "s01", "duration": 6.0, "vurgu_kelimeleri": ["iş", "en", "var"]}
        beats = su.kelime_zamanlarini_coz(scene, kelimeler, sahne_bas_sn=0.0)
        self.assertEqual(beats, [4.2, 4.8])
        self.assertEqual(scene["beats_goreceli"], [4.2, 4.8])
        self.assertEqual(scene["zamanlar_mutlak"], [4.2, 4.8])

    def test_turkce_buyuk_kucuk_i_ve_kok_ek(self) -> None:
        kelimeler = [
            {"k": "İstanbul'da", "bas": 11.4},
            {"k": "büyümesi", "bas": 13.0},
        ]
        scene = {"id": "s02", "duration": 6.0, "vurgu_kelimeleri": ["istanbul", "büyüme"]}
        beats = su.kelime_zamanlarini_coz(scene, kelimeler, sahne_bas_sn=10.0)
        self.assertEqual(beats, [1.4, 3.0])

    def test_acik_zaman_semasi_onceligi(self) -> None:
        # Sahne 2.0 sn'de baslarken 'beats' icindeki 2.5 sn sahne-ici goreceli kalmali
        s_beats = {"duration": 6.0, "beats": [0.5, 2.5]}
        self.assertEqual(su.kelime_zamanlarini_coz(s_beats, [], sahne_bas_sn=2.0), [0.5, 2.5])

        s_rel = {"duration": 6.0, "beats_goreceli": [0.4, 2.8], "zamanlar_mutlak": [9.0]}
        self.assertEqual(su.kelime_zamanlarini_coz(s_rel, [], sahne_bas_sn=2.0), [0.4, 2.8])

        s_abs = {"duration": 6.0, "zamanlar_mutlak": [12.3, 14.8]}
        self.assertEqual(su.kelime_zamanlarini_coz(s_abs, [], sahne_bas_sn=10.0), [2.3, 4.8])

    def test_kelimeler_yoksa_manifesti_kilitlemez(self) -> None:
        scene = {"id": "s03", "duration": 5.0}
        beats = su.kelime_zamanlarini_coz(scene, [], sahne_bas_sn=0.0)
        self.assertEqual(len(beats), 2)
        self.assertNotIn("zamanlar", scene)
        self.assertNotIn("zamanlar_mutlak", scene)


class TestCozunurlukTemaVeOfflineSablonlar(unittest.TestCase):
    def test_resolve_dimensions(self) -> None:
        self.assertEqual(su.resolve_dimensions({}, {}), (1920, 1080))
        self.assertEqual(su.resolve_dimensions({"aspect_ratio": "9:16"}, {}), (1080, 1920))
        self.assertEqual(su.resolve_dimensions({"aspect_ratio": "reels"}, {}), (1080, 1920))
        self.assertEqual(su.resolve_dimensions({"aspect_ratio": "9:16"}, {"width": 1280, "height": 720}), (1280, 720))

    def test_load_style_tokens_from_style_brief(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            brief = {
                "palette": {"bg": "#FAF7F0", "ink": "#1C1917", "accent": "#14532D", "danger": "#991B1B"},
                "typography": {"display_font": '"Georgia", serif'},
            }
            Path(tmp, "style-brief.json").write_text(json.dumps(brief), encoding="utf-8")
            tokens = su.load_style_tokens(tmp, {})
            self.assertEqual(tokens["bg"], "#FAF7F0")
            self.assertEqual(tokens["accent"], "#14532D")
            self.assertEqual(tokens["display_font"], '"Georgia", serif')

    def test_prepare_local_gsap_kopyalar(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tag = su.prepare_local_gsap(tmp)
            self.assertEqual(tag, '<script src="./_vendor/gsap.min.js"></script>')
            gsap_path = Path(tmp, "_vendor", "gsap.min.js")
            self.assertTrue(gsap_path.exists())
            self.assertGreater(gsap_path.stat().st_size, 10000)

    def test_tum_html_sablonlari_cdn_siz_zerobox_ve_9x16_uyumlu(self) -> None:
        sample_scenes = [
            ("CANLI_EDITOR", su.render_canli_editor, {"id": "s1", "duration": 5, "params": {"old_text": "<a>eski</a>", "new_text": "yeni & iyi"}}),
            ("FINANSAL_GRAFIK", su.render_finansal_grafik, {"id": "s2", "duration": 5, "params": {"title": "Gelir", "target_number": "%42", "fill_ratio": 0.42}}),
            ("YIRTIK_KAGIT_KART", su.render_yirtik_kagit_kart, {"id": "s3", "duration": 5, "params": {"title": "Kıyas", "cards": [{"value": "10", "label": "Önce", "note": "yavaş"}, {"value": "2", "label": "Sonra", "note": "hızlı"}]}}),
            ("ESKIZ_SUTUN_GRAFIK", su.render_eskiz_sutun_grafik, {"id": "s4", "duration": 6, "params": {"title": "Dağılım", "bars": [{"val": "20", "label": "A", "h": 120}, {"val": "80", "label": "B", "h": 280, "highlight": True}], "avg_label": "Ort."}}),
            ("IKON_INSAN_ORANI", su.render_ikon_insan_orani, {"id": "s5", "duration": 5, "params": {"title": "Oran", "total_icons": 10, "highlight_icons": 4, "big_stat": "4/10", "sub_note": "örnek"}}),
            ("BASAMAK_MERDIVEN", su.render_basamak_merdiven, {"id": "s6", "duration": 5, "params": {"title": "Süreç", "steps": ["1. Yaz", "2. BARAJ", "3. Yayın"], "warning_text": "Dikkat"}}),
            ("NEDENSELLIK_KOPRUSU", su.render_nedensellik_koprusu, {"id": "s7", "duration": 5, "params": {"left_title": "Sebep", "right_title": "Sonuç"}}),
            ("G1_DEV_YAZI", su.render_g1_dev_yazi, {"id": "s8", "duration": 5, "params": {"title": "Ana Fikir", "subtitle": "Alt Vurgu", "kicker": "Bölüm 1"}}),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(su, "run_hyperframes_render", return_value=mock.Mock(returncode=0)):
                for name, fn, scene in sample_scenes:
                    fn(scene, tmp, [0.25, 1.2], dims=(1080, 1920))
                    html_txt = Path(tmp, f"{scene['id']}.html").read_text(encoding="utf-8")
                    self.assertNotIn("fonts.googleapis.com", html_txt, f"{name} Google Fonts CDN içeriyor!")
                    self.assertNotIn("cdn.jsdelivr.net", html_txt, f"{name} JSDelivr CDN içeriyor!")
                    self.assertIn("./_vendor/gsap.min.js", html_txt, f"{name} yerel GSAP kullanmıyor!")
                    self.assertIn('data-width="1080" data-height="1920"', html_txt, f"{name} 9:16 boyutunu almıyor!")
                    self.assertNotIn("box-shadow", html_txt, f"{name} Zero-Box dışı box-shadow içeriyor!")
                # sahne_denetle HTML kapısından tüm şablonlar geçmeli
                self.assertTrue(sahne_denetle.denetle_html_ve_kutu_boyutu(tmp, []))


if __name__ == "__main__":
    unittest.main()
