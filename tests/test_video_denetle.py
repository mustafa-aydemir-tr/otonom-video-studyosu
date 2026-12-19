"""Birim testleri: araclar.denetim.video_denetle."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from araclar.denetim import video_denetle as vd


def _fake_ffprobe_stdout(
    duration: float = 12.0,
    width: int | None = 1920,
    height: int | None = 1080,
    fps: str | None = "30/1",
    v_dur: float | None = 12.0,
    a_dur: float | None = 12.0,
    has_audio: bool = True,
) -> str:
    streams = [{"codec_type": "video", "width": width, "height": height}]
    if fps is not None:
        streams[0]["r_frame_rate"] = fps
    if v_dur is not None:
        streams[0]["duration"] = str(v_dur)
    if has_audio:
        a_s = {"codec_type": "audio"}
        if a_dur is not None:
            a_s["duration"] = str(a_dur)
        streams.append(a_s)
    return json.dumps({"format": {"duration": str(duration)}, "streams": streams})


class TestVideoBilgiAl(unittest.TestCase):
    def test_normal_ve_av_drift(self) -> None:
        fake = mock.Mock(stdout=_fake_ffprobe_stdout(duration=10.5, v_dur=10.5, a_dur=10.0))
        with mock.patch.object(vd.subprocess, "run", return_value=fake) as mrun:
            info = vd.video_bilgi_al("ornek.mp4", timeout=15)
        self.assertEqual(info["genislik"], 1920)
        self.assertEqual(info["yukseklik"], 1080)
        self.assertEqual(info["fps"], 30.0)
        self.assertFalse(info["fps_varsayilan_kullanildi"])
        self.assertEqual(info["av_drift_sn"], 0.5)
        self.assertEqual(mrun.call_args.kwargs.get("timeout"), 15)

    def test_eksik_fps_varsayilan_isaretler(self) -> None:
        fake = mock.Mock(stdout=_fake_ffprobe_stdout(fps=None))
        with mock.patch.object(vd.subprocess, "run", return_value=fake):
            info = vd.video_bilgi_al("ornek.mp4")
        self.assertTrue(info["fps_varsayilan_kullanildi"])
        self.assertEqual(info["fps"], 30.0)

    def test_ffprobe_yoksa_anlasilir_hata(self) -> None:
        with mock.patch.object(vd.subprocess, "run", side_effect=FileNotFoundError()):
            with self.assertRaises(RuntimeError) as ctx:
                vd.video_bilgi_al("ornek.mp4")
        self.assertIn("ffprobe", str(ctx.exception))

    def test_ffprobe_timeout_hatasi(self) -> None:
        with mock.patch.object(vd.subprocess, "run", side_effect=subprocess.TimeoutExpired("ffprobe", 5)):
            with self.assertRaises(RuntimeError) as ctx:
                vd.video_bilgi_al("ornek.mp4", timeout=5)
        self.assertIn("zaman aşımı", str(ctx.exception))


class TestVideoDenetleEsikler(unittest.TestCase):
    def _base_kare(self, aykiri_sayisi: int = 0) -> dict:
        olaylar = [{"sn": float(i * 2 + 1)} for i in range(aykiri_sayisi)]
        return {
            "aykiri": {"aykiri_sayisi": aykiri_sayisi, "olaylar": olaylar},
            "birlesim": {"hata_sayisi": 0},
            "donuk": {"donuk_kare_sayisi": 0, "gruplar": []},
            "kayip": {"yinelenen": 0, "sicrama": 0},
        }

    def _base_ses(self, lufs: float = -16.0, tp: float = -1.6, extra_uyari: list[str] | None = None) -> dict:
        return {
            "LUFS_I": lufs,
            "gercek_tepe_dBTP": tp,
            "LRA_LU": 5.0,
            "snr_kaba_dB": 40.0,
            "kirpik_ornek_ge_-0.1dBFS": 0,
            "duz_tepe_dizisi_ge3": 0,
            "uyarilar": list(extra_uyari or []),
        }

    def test_true_peak_ara_bolge_tek_uyari_verir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp, "sample.mp4")
            vid.write_bytes(b"fake")
            ses = self._base_ses(tp=-1.2, extra_uyari=["True Peak yüksek: -1.2 dBTP (> -1.5 dBTP)."])
            with mock.patch.object(vd, "video_bilgi_al", return_value={
                "sure_sn": 10.0, "genislik": 1920, "yukseklik": 1080, "fps": 30.0,
                "fps_varsayilan_kullanildi": False, "ses_izi_var": True, "av_drift_sn": 0.0,
            }), mock.patch.object(vd.ses_olc, "ses_olc", return_value=ses), \
               mock.patch.object(vd.kare_denetle, "kareleri_denetle", return_value=self._base_kare()):
                rapor = vd.video_denetle(str(vid), cikti_dir=tmp, pano_atla=True)
            self.assertEqual(rapor["durum"], "UYARI")
            tp_uyarilari = [u for u in rapor["uyarilar"] if "True Peak" in u]
            self.assertEqual(len(tp_uyarilari), 1)

    def test_true_peak_ust_tavan_kritik_hata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp, "sample.mp4")
            vid.write_bytes(b"fake")
            with mock.patch.object(vd, "video_bilgi_al", return_value={
                "sure_sn": 10.0, "genislik": 1920, "yukseklik": 1080, "fps": 30.0,
                "fps_varsayilan_kullanildi": False, "ses_izi_var": True, "av_drift_sn": 0.0,
            }), mock.patch.object(vd.ses_olc, "ses_olc", return_value=self._base_ses(tp=-0.8)), \
               mock.patch.object(vd.kare_denetle, "kareleri_denetle", return_value=self._base_kare()):
                rapor = vd.video_denetle(str(vid), cikti_dir=tmp, pano_atla=True)
            self.assertEqual(rapor["durum"], "KALDI")
            self.assertTrue(any("True Peak tavan" in h for h in rapor["kritik_hatalar"]))

    def test_eksik_sfx_dosyasi_uyari_uretir(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp, "sample.mp4")
            vid.write_bytes(b"fake")
            with mock.patch.object(vd, "video_bilgi_al", return_value={
                "sure_sn": 10.0, "genislik": 1920, "yukseklik": 1080, "fps": 30.0,
                "fps_varsayilan_kullanildi": False, "ses_izi_var": True, "av_drift_sn": 0.0,
            }), mock.patch.object(vd.ses_olc, "ses_olc", return_value=self._base_ses()), \
               mock.patch.object(vd.kare_denetle, "kareleri_denetle", return_value=self._base_kare()):
                rapor = vd.video_denetle(str(vid), cikti_dir=tmp, sfx="yok.wav", konusma="yok2.wav", pano_atla=True)
            self.assertEqual(rapor["durum"], "UYARI")
            self.assertTrue(any("SFX profili atlandı" in u for u in rapor["uyarilar"]))

    def test_av_drift_ve_cozunurluk_hatasi(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp, "sample.mp4")
            vid.write_bytes(b"fake")
            with mock.patch.object(vd, "video_bilgi_al", return_value={
                "sure_sn": 10.0, "genislik": None, "yukseklik": 0, "fps": 30.0,
                "fps_varsayilan_kullanildi": True, "ses_izi_var": False, "av_drift_sn": 1.4,
                "video_sure_sn": 10.0, "ses_sure_sn": 8.6,
            }), mock.patch.object(vd.kare_denetle, "kareleri_denetle", return_value=self._base_kare()):
                rapor = vd.video_denetle(str(vid), cikti_dir=tmp, pano_atla=True)
            self.assertEqual(rapor["durum"], "KALDI")
            self.assertTrue(any("çözünürlüğü" in h for h in rapor["kritik_hatalar"]))
            self.assertTrue(any("A/V drift" in h for h in rapor["kritik_hatalar"]))
            self.assertTrue(any("FPS" in u for u in rapor["uyarilar"]))

    def test_max_uyari_pano_limiti(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vid = Path(tmp, "sample.mp4")
            vid.write_bytes(b"fake")
            with mock.patch.object(vd, "video_bilgi_al", return_value={
                "sure_sn": 20.0, "genislik": 1920, "yukseklik": 1080, "fps": 30.0,
                "fps_varsayilan_kullanildi": False, "ses_izi_var": False, "av_drift_sn": None,
            }), mock.patch.object(vd.kare_denetle, "kareleri_denetle", return_value=self._base_kare(aykiri_sayisi=5)), \
               mock.patch.object(vd.goz, "pano_uret") as mpano:
                rapor = vd.video_denetle(str(vid), cikti_dir=tmp, pano_atla=False, max_uyari_pano=4)
            # 1 acilis + 4 uyari = 5 pano
            self.assertEqual(mpano.call_count, 5)
            self.assertEqual(len(rapor["panolar"]), 5)


if __name__ == "__main__":
    unittest.main()
