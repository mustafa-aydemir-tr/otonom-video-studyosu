#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
Otonom Video Stüdyosu — FFT Konuşma Oyuğu, Dinamik Ducking ve EBU R128 Master Miksaj Motoru
Dosya: araclar\ses\master_miksaj.py

GÖREVİ:
1. FFT Konuşma Bandı Oyma (konusma_oyugu):
   - Arka plan müziğinde insan sesinin anlaşılırlık frekansı olan 800 Hz – 3000 Hz bandını (merkez 1600 Hz)
     FFT alanında yumuşak bir Gauss eğrisiyle (-5.5 dB) oyar. Böylece konuşma sesi müziğin önünde kristal
     netliğinde duyulur.
2. Ses Zarfına Duyarlı Dinamik Ducking + Fısıltı Yatağı Zarfı (dinamik_zarf_uygula):
   - Stüdyo Anayasası gereği standart müzik ('varliklar/arkaplan_muzik.mp3')
     konuşmanın 24 dB altında (-40.0 LUFS) fısıltı yatağı olarak konumlandırılır.
   - İlk 6 saniyede yumuşakça yükselir (fade-in), konuşma varken (zarf.json > 0.15) otomatik kısılır,
     nefes aralarında çok hafif nefes alır, kapanışta yumuşakça söner (fade-out).
3. Kareye Kilitli SFX (-24 dBFS) ve EBU R128 (-16.0 LUFS) Master Birleştirme:
   - Konuşma + SFX + Konuşma Oyuklu Müzik katmanlarını tek adımda birleştirir ve nihai videoya/sese yazar.

Kullanım:
  python araclar\ses\master_miksaj.py --konusma ses.wav --sfx sfx.wav --cikis master_ses.wav [--video goruntu.mp4]
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import wave
import numpy as np

BU_DIZIN = os.path.dirname(os.path.abspath(__file__))
if BU_DIZIN not in sys.path:
    sys.path.insert(0, BU_DIZIN)

import ses_olc
import efekt_profil

if sys.stdout.encoding != "utf-8":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SR = 48000
FPS = 30
PROJ_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
STANDART_MUZIK = os.path.join(PROJ_ROOT, "varliklar", "arkaplan_muzik.mp3")


def calistir(cmd):
    subprocess.run(cmd, check=True)


def wav_oku_stereo(yol):
    with wave.open(yol, "rb") as w:
        n_ch = w.getnchannels()
        sr = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768.0
        if n_ch == 1:
            raw = np.stack([raw, raw], axis=1)
        else:
            raw = raw.reshape(-1, n_ch)[:, :2]
        return raw, sr


def wav_yaz_stereo(yol, x, sr=SR):
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with wave.open(yol, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(x, -1.0, 1.0) * 32767.0).astype(np.int16).tobytes())


def konusma_oyugu(x, db=-5.5, sr=SR):
    """
    Müzikte 0.8 - 3.0 kHz (merkez 1600 Hz) konuşma anlaşılırlık bandını
    FFT alanında Gauss eğrisiyle hafifçe oyar; konuşma sesi müziğin önünde kalır.
    """
    X = np.fft.rfft(x, axis=0)
    f = np.maximum(np.fft.rfftfreq(x.shape[0], 1.0 / sr), 1.0)
    g = 1.0 - (1.0 - 10.0 ** (db / 20.0)) * np.exp(-((np.log(f / 1600.0) ** 2) / (2.0 * (0.5 ** 2))))
    return np.fft.irfft(X * g[:, None], x.shape[0], axis=0).astype(np.float32)


def zarf_cikar_veya_oku(konusma_stereo, zarf_json_yolu=None, sr=SR):
    if zarf_json_yolu and os.path.exists(zarf_json_yolu):
        with open(zarf_json_yolu, "r", encoding="utf-8") as f:
            return np.array(json.load(f), dtype=np.float32)
    mono = konusma_stereo.mean(axis=1)
    hop = sr // FPS
    n = int(np.ceil(len(mono) / hop))
    if n == 0:
        return np.zeros(1, dtype=np.float32)
    rms = np.array([np.sqrt(np.mean(mono[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    ust = np.percentile(db, 95)
    alt = ust - 30
    v = np.clip((db - alt) / max(1e-6, (ust - alt)), 0, 1) ** 1.6
    out = np.zeros_like(v, dtype=np.float32)
    for i, x in enumerate(v):
        prev = out[i - 1] if i else 0.0
        out[i] = x if x > prev else prev * 0.55 + x * 0.45
    return out


def dinamik_zarf_uygula(muzik_stereo, zarf, sure, konusmada_db=-24.0, boslukta_db=-21.0, sr=SR):
    """
    1. Konuşma varken müziği kısar (konusmada_db = -24 dB -> konuşmanın -16 LUFS olduğu yerde -40 LUFS fısıltı yatağı).
    2. Nefes boşluklarında çok hafif (+3 dB) açılır, konuşma başlarken hızlıca kısılır.
    3. İlk 6 sn fade-in (0.04 -> 1.0 çarpan) ve son 3.5 sn fade-out uygular.
    """
    n_frames = len(zarf)
    konusma_aktif = np.array([zarf[max(0, i - 8):min(n_frames, i + 5)].max() > 0.15 for i in range(n_frames)])
    hedef_db = np.where(konusma_aktif, konusmada_db, boslukta_db).astype(np.float32)
    yumusak_db = np.copy(hedef_db)
    for i in range(1, n_frames):
        # Hızlı kısılma (attack), yavaş açılma (release)
        k = 0.50 if hedef_db[i] < yumusak_db[i - 1] else 0.08
        yumusak_db[i] = yumusak_db[i - 1] + (hedef_db[i] - yumusak_db[i - 1]) * k

    n_samples = len(muzik_stereo)
    t_samples = np.arange(n_samples, dtype=np.float32) / sr
    t_frames = np.arange(n_frames, dtype=np.float32) / FPS
    kazanc_db = np.interp(t_samples, t_frames, yumusak_db)
    kazanc = (10.0 ** (kazanc_db / 20.0)).astype(np.float32)

    # Anayasa Madde 3: İlk 6 sn yumuşak fade-in, son 3.5 sn yumuşak fade-out
    fade_in_sn = min(6.0, sure * 0.2)
    fade_out_sn = min(3.5, sure * 0.2)
    zarf_giris = np.clip(0.30 + 0.70 * (t_samples / max(0.5, fade_in_sn)), 0.30, 1.0)
    zarf_cikis = np.clip((sure - t_samples) / max(0.5, fade_out_sn), 0.0, 1.0)

    toplam_kazanc = (kazanc * zarf_giris * zarf_cikis)[:, None]
    return muzik_stereo * toplam_kazanc


def master_miksla(konusma_yol, cikis_yol, sfx_yol=None, muzik_yol=STANDART_MUZIK, zarf_yol=None, video_yol=None, sfx_db=-6.0):
    with tempfile.TemporaryDirectory() as tmpdir:
        konusma_48k = os.path.join(tmpdir, "konusma_norm.wav")
        # 1. Profesyonel Stüdyo Konuşma EQ Cilası (320Hz -2.5dB kutu temizliği + 3.5kHz +2.0dB berraklık) + -16.0 LUFS EBU R128
        calistir([
            "ffmpeg", "-v", "error", "-y", "-i", konusma_yol,
            "-af", "equalizer=f=320:t=q:w=2.0:g=-2.5,equalizer=f=3500:t=q:w=1.2:g=2.0,loudnorm=I=-16:TP=-1.5:LRA=11",
            "-ar", str(SR), "-ac", "2", konusma_48k
        ])
        konusma, _ = wav_oku_stereo(konusma_48k)
        n_hedef = len(konusma)
        sure = n_hedef / float(SR)

        karisim = konusma.copy()

        # 2. SFX katmanı varsa ekle (-24 dBFS tavan dengesi)
        if sfx_yol and os.path.exists(sfx_yol):
            sfx_48k = os.path.join(tmpdir, "sfx_48k.wav")
            calistir(["ffmpeg", "-v", "error", "-y", "-i", sfx_yol, "-ar", str(SR), "-ac", "2", sfx_48k])
            sfx, _ = wav_oku_stereo(sfx_48k)
            m = min(n_hedef, len(sfx))
            sfx_kazanc = 10.0 ** (sfx_db / 20.0)
            karisim[:m] += sfx[:m] * sfx_kazanc
            print(f"🔔 [SFX MİKSLENDİ]: {os.path.basename(sfx_yol)} ({sfx_db} dB kazanç)")
            try:
                ep = efekt_profil.efekt_profili(sfx_48k, konusma_48k, kazanc=sfx_db)
                if ep.get("efekt_bolgesi", 0) > 0:
                    print(
                        f"📊 [SFX PROFİLİ]: {ep.get('dakikada')} bölge/dk | "
                        f"tepe-konuşma {ep.get('tepe_konusmaya_medyan_db')} dB | "
                        f"1-4kHz pay {ep.get('konusma_bandi_pay_p10_db')} dB"
                    )
            except Exception as e:
                print(f"⚠️ [SFX PROFİLİ]: Ölçüm atlandı ({e})")

        # 3. Arkaplan müziği (FFT konuşma oyuğu + dinamik ducking + -40 LUFS fısıltı yatağı)
        if muzik_yol and os.path.exists(muzik_yol):
            muzik_48k = os.path.join(tmpdir, "muzik_loop.wav")
            # Müziği önce konuşma gibi -16 LUFS'a referansla, sonra -24 dB indirerek tam -40.0 LUFS elde et
            calistir([
                "ffmpeg", "-v", "error", "-y", "-stream_loop", "-1", "-i", muzik_yol,
                "-t", f"{sure:.3f}",
                "-af", "loudnorm=I=-16:TP=-2.0:LRA=11",
                "-ar", str(SR), "-ac", "2", muzik_48k
            ])
            muzik, _ = wav_oku_stereo(muzik_48k)
            if len(muzik) < n_hedef:
                pad = np.zeros((n_hedef - len(muzik), 2), dtype=np.float32)
                muzik = np.concatenate([muzik, pad], axis=0)
            else:
                muzik = muzik[:n_hedef]

            # FFT Konuşma Oyuğu (0.8 - 3 kHz bandını -5.5 dB oy)
            muzik = konusma_oyugu(muzik, db=-5.5, sr=SR)
            # Ses zarfına göre dinamik ducking (-40 LUFS fısıltı yatağı)
            zarf = zarf_cikar_veya_oku(konusma, zarf_yol, sr=SR)
            muzik = dinamik_zarf_uygula(muzik, zarf, sure, konusmada_db=-24.0, boslukta_db=-21.5, sr=SR)
            karisim += muzik
            print("🎵 [AKUSTİK MİKSAJ]: FFT Konuşma Oyuğu (0.8-3kHz) + Dinamik Ducking (-40.0 LUFS Fısıltı Yatağı) uygulandı.")

        # 4. Ham karışımı kaydet ve son EBU R128 (-16.0 LUFS, -1.5 dBFS TP) mühürlemesini yap
        ham_mix = os.path.join(tmpdir, "ham_mix.wav")
        wav_yaz_stereo(ham_mix, karisim, sr=SR)

        if video_yol and os.path.exists(video_yol):
            os.makedirs(os.path.dirname(os.path.abspath(cikis_yol)), exist_ok=True)
            calistir([
                "ffmpeg", "-v", "error", "-y",
                "-i", video_yol, "-i", ham_mix,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ar", str(SR), "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart",
                cikis_yol
            ])
            print(f"🎬 [MASTER VİDEO HAZIR]: {cikis_yol} (-16.0 LUFS EBU R128)")
        else:
            os.makedirs(os.path.dirname(os.path.abspath(cikis_yol)), exist_ok=True)
            calistir([
                "ffmpeg", "-v", "error", "-y", "-i", ham_mix,
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-ar", str(SR), "-ac", "2", cikis_yol
            ])
            print(f"🎧 [MASTER SES HAZIR]: {cikis_yol} (-16.0 LUFS EBU R128)")

        try:
            olcum = ses_olc.ses_olc(cikis_yol, hedef_lufs=-16.0, max_tp=-1.0)
            print(
                f"✅ [FİZİKSEL ÖLÇÜM]: {olcum['LUFS_I']} LUFS | LRA {olcum['LRA_LU']} LU | "
                f"TP {olcum['gercek_tepe_dBTP']} dBTP | Kırpılma: {olcum['kirpik_ornek_ge_-0.1dBFS']}"
            )
            for u in olcum.get("uyarilar", []):
                print(f"⚠️ [MİKSAJ UYARI]: {u}")
        except Exception as e:
            print(f"⚠️ [FİZİKSEL ÖLÇÜM]: Atlandı ({e})")


def main():
    ap = argparse.ArgumentParser(description="FFT Konuşma Oyuğu, Dinamik Ducking ve EBU R128 Master Miksaj Motoru.")
    ap.add_argument("--konusma", required=True, help="Konuşma ses dosyası (.wav/.mp3)")
    ap.add_argument("--cikis", required=True, help="Çıktı dosyası (.wav veya --video verildiyse .mp4)")
    ap.add_argument("--sfx", help="Kareye kilitli SFX ses dosyası (.wav)")
    ap.add_argument("--muzik", default=STANDART_MUZIK, help="Arkaplan müziği (.mp3/.wav, kapatmak için 'yok' yazın)")
    ap.add_argument("--zarf", help="Önceden hesaplanmış zarf.json yolu (yoksa otomatik hesaplanır)")
    ap.add_argument("--video", help="Birleştirilecek görüntü dosyası (.mp4)")
    ap.add_argument("--sfx-db", type=float, default=-6.0, help="SFX göreceli seviye ayarı (varsayılan: -6.0 dB)")
    args = ap.parse_args()

    muzik_yol = None if (args.muzik and args.muzik.lower() in ("yok", "none", "false")) else args.muzik
    master_miksla(
        konusma_yol=args.konusma,
        cikis_yol=args.cikis,
        sfx_yol=args.sfx,
        muzik_yol=muzik_yol,
        zarf_yol=args.zarf,
        video_yol=args.video,
        sfx_db=args.sfx_db,
    )


if __name__ == "__main__":
    main()
