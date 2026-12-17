#!/usr/bin/env python3
"""istemler.json + kareler -> istemler.md ve istemler.html (kopyala düğmeli interaktif pano).

Kullanım:
  python html_yap.py <analiz klasörü>
"""
import html
import json
import sys
from pathlib import Path

ALANLAR = [("kamera", "Kamera"), ("isik", "Işık"), ("konu", "Konu / Hareket"),
           ("doku_renk", "Doku / Renk"), ("gecis", "Geçiş"), ("hyperframes_bilesen", "Önerilen HyperFrames")]


def main():
    if len(sys.argv) < 2:
        sys.exit("Kullanım: python html_yap.py <analiz klasörü>")
    p = Path(sys.argv[1]).expanduser().resolve()
    
    bul_dosya = p / "sahneler.json"
    if not bul_dosya.exists():
        sys.exit(f"sahneler.json bulunamadı: {p}")
    bul = json.loads(bul_dosya.read_text(encoding="utf-8"))
    
    ist_dosya = p / "istemler.json"
    if not ist_dosya.exists():
        # Henüz istemler yazılmadıysa sahneler.json'dan otomatik taslak oluştur
        taslak = {
            "video": bul.get("video", "Referans Video"),
            "ozet": "Referans videodan otomatik çıkarılan sahne analizi taslağı.",
            "stil": "Kurumsal Tasarım Kimliği (#F4F6F9 Açık Tema, Editorial Swiss)",
            "sahneler": [
                {
                    "no": s["no"],
                    "sure": s["sure"],
                    "aciklama": f"{s['baslangic']:.1f}s - {s['bitis']:.1f}s arası sahne",
                    "kamera": "Statik / Yumuşak kayma",
                    "isik": "Yumuşak editoryal ışık",
                    "konu": "Kart / şema animasyonu",
                    "doku_renk": "Açık gri zemin, lacivert kart",
                    "gecis": "Dikişsiz kesim",
                    "istem": f"Scene {s['no']} HyperFrames composition matching duration {s['sure']}s"
                }
                for s in bul["sahneler"]
            ]
        }
        ist_dosya.write_text(json.dumps(taslak, ensure_ascii=False, indent=2), encoding="utf-8")
        ist = taslak
    else:
        ist = json.loads(ist_dosya.read_text(encoding="utf-8"))

    kareler = {s["no"]: s["kareler"] for s in bul["sahneler"]}
    zaman = {s["no"]: (s["baslangic"], s["bitis"]) for s in bul["sahneler"]}

    # --- istemler.md
    md = [f"# Sahne & Stil Analizi: {ist.get('video', '')}", "", ist.get("ozet", ""), "",
          f"**Ortak Stil:** {ist.get('stil', '')}", ""]
    for s in ist["sahneler"]:
        md += [f"## Sahne {s['no']} ({s['sure']} sn)", "", s.get("aciklama", ""), ""]
        for k, ad in ALANLAR:
            if s.get(k):
                md.append(f"- **{ad}:** {s[k]}")
        md += ["", "```", s.get("istem", ""), "```", ""]
    (p / "istemler.md").write_text("\n".join(md), encoding="utf-8")

    # --- istemler.html
    e = html.escape
    kartlar = []
    for s in ist["sahneler"]:
        b, t = zaman.get(s["no"], (0, 0))
        no = int(s["no"])
        sure = float(s["sure"])
        imgs = "".join(f'<img src="{e(k)}" alt="sahne {no} karesi">' for k in kareler.get(s["no"], []))
        satirlar = "".join(f"<tr><th>{ad}</th><td>{e(str(s[k]))}</td></tr>" for k, ad in ALANLAR if s.get(k))
        kartlar.append(f"""<section class="kart">
<header><h2>Sahne {no}</h2><span class="sure">{sure:g} sn &middot; {b:.1f}-{t:.1f}. sn</span></header>
<div class="kareler">{imgs}</div>
<p class="acik">{e(s.get('aciklama', ''))}</p>
<table>{satirlar}</table>
<pre id="i{no}">{e(s.get('istem', ''))}</pre>
<button onclick="kopyala({no}, this)">Kopyala</button>
</section>""")

    tum = "\n\n".join(s.get("istem", "") for s in ist["sahneler"])
    sayfa = f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Sahne Analizi: {e(ist.get('video', ''))}</title>
<style>
:root{{--zemin:#F4F6F9;--kart:#FFFFFF;--yazi:#0F172A;--soluk:#64748B;--vurgu:#2563EB;--cizgi:#E2E8F0}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--zemin);color:var(--yazi);font:16px/1.5 'Segoe UI',-apple-system,Roboto,sans-serif;padding:32px 20px}}
main{{max-width:920px;margin:auto}}h1{{font-size:1.6rem;margin:0 0 6px;color:#0F172A}}.ozet{{color:var(--soluk);margin:0 0 8px;font-size:1.05rem}}
.stil{{font-size:.95rem;margin:0 0 20px;padding:8px 14px;background:#EBF2FE;color:#1E40AF;border-radius:6px;display:inline-block}}
.kart{{background:var(--kart);border:1px solid var(--cizgi);border-radius:12px;padding:20px;margin:0 0 20px;box-shadow:0 4px 12px rgba(0,0,0,0.03)}}
header{{display:flex;justify-content:space-between;align-items:baseline;gap:8px;border-bottom:1px solid var(--cizgi);padding-bottom:10px}}
h2{{margin:0;font-size:1.25rem;color:var(--vurgu)}}
.sure{{color:var(--soluk);font-size:.85rem;font-weight:600}}.kareler{{display:flex;gap:10px;margin:14px 0}}
.kareler img{{flex:1;min-width:0;width:33%;border-radius:6px;border:1px solid var(--cizgi);object-fit:cover}}
.acik{{margin:8px 0;font-weight:500}}table{{border-collapse:collapse;width:100%;font-size:.9rem;margin:10px 0}}
th{{text-align:left;color:var(--soluk);font-weight:600;padding:4px 14px 4px 0;white-space:nowrap;vertical-align:top}}td{{padding:4px 0}}
pre{{white-space:pre-wrap;word-wrap:break-word;background:var(--zemin);border:1px solid var(--cizgi);border-radius:8px;padding:12px;font:13px/1.45 'Fira Code',ui-monospace,Menlo,monospace;margin:10px 0;color:#1E293B}}
button{{background:var(--vurgu);color:#fff;border:0;border-radius:6px;padding:8px 18px;font:inherit;font-size:.9rem;font-weight:600;cursor:pointer;transition:background .2s}}
button:hover{{background:#1D4ED8}}
button.hepsi{{background:#0F172A;color:#fff;margin-bottom:20px}}
</style></head><body><main>
<h1>Video Sahne Analizi: {e(ist.get('video', ''))}</h1>
<p class="ozet">{e(ist.get('ozet', ''))}</p>
<div class="stil"><b>Tasarım Dili:</b> {e(ist.get('stil', ''))}</div><br>
<button class="hepsi" onclick="kopyala(0, this)">Tüm İstemleri Kopyala</button>
{chr(10).join(kartlar)}
<pre id="hepsi" hidden>{e(tum)}</pre>
<script>
function kopyala(n, d){{
  var m = n===0 ? document.getElementById('hepsi').textContent : document.getElementById('i'+n).textContent;
  var bitti = function(){{ var o=d.textContent; d.textContent='Kopyalandı \u2713'; setTimeout(function(){{d.textContent=o}},1500) }};
  var yedek = function(){{ var t=document.createElement('textarea'); t.value=m; document.body.appendChild(t); t.select();
    try{{document.execCommand('copy'); bitti()}}catch(e){{}} document.body.removeChild(t) }};
  if(navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(m).then(bitti, yedek); else yedek();
}}
</script></main></body></html>"""
    (p / "istemler.html").write_text(sayfa, encoding="utf-8")
    print(f"Başarılı: {p/'istemler.md'} ve {p/'istemler.html'} oluşturuldu.")


if __name__ == "__main__":
    main()
