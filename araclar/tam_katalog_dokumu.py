import subprocess
import json
from collections import defaultdict

res = subprocess.run("npx hyperframes catalog --json", shell=True, capture_output=True, text=True)
stdout = res.stdout
json_start = stdout.find('[')
data = json.loads(stdout[json_start:])

# Classify each item into broad functional families
families = {
    "1. Canlı Uygulama, UI, Chat & Sosyal Ekranlar": [],
    "2. Finansal Grafikler, Veri, İbreler & Borsa": [],
    "3. Kinetik Yazı, Tipografi, Başlık & Redaksiyon": [],
    "4. Geçişler (Sahne Değiştirme Efektleri)": [],
    "5. 3D Sahneleme, Cihazlar (Mockup) & Küreler": [],
    "6. Video Üstü Katmanlar (Overlays, HUD, Glitch, Scanline)": [],
    "7. Arkaplanlar, Shaders, Parçacıklar & Dokular": [],
    "8. Galeri, Carousel & Çoklu Görsel Yolları": [],
    "9. Altyazı Stilleri & Kinetik Kelime Vurguları": []
}

for item in data:
    tags = [t.lower() for t in item.get('tags', [])]
    name = item.get('name', '').lower()
    desc = item.get('description', '').lower()
    title = item.get('title', '').lower()
    blob = f"{name} {desc} {title} {' '.join(tags)}"

    if any(k in blob for k in ['transition', 'wipe', 'crossfade', 'dissolve', 'zoom-through', 'seam', 'slide-in', 'cut']):
        families["4. Geçişler (Sahne Değiştirme Efektleri)"].append(item)
    elif any(k in blob for k in ['chat', 'slack', 'message', 'ui', 'browser', 'terminal', 'notification', 'app', 'notes', 'ios', 'android']):
        families["1. Canlı Uygulama, UI, Chat & Sosyal Ekranlar"].append(item)
    elif any(k in blob for k in ['chart', 'data', 'graph', 'race', 'count', 'finance', 'metric', 'gauge', 'hud', 'stock']):
        families["2. Finansal Grafikler, Veri, İbreler & Borsa"].append(item)
    elif any(k in blob for k in ['caption', 'subtitle']):
        families["9. Altyazı Stilleri & Kinetik Kelime Vurguları"].append(item)
    elif any(k in blob for k in ['typography', 'text', 'title', 'letter', 'headline', 'diff', 'highlight', 'redaction', 'typewriter']):
        families["3. Kinetik Yazı, Tipografi, Başlık & Redaksiyon"].append(item)
    elif any(k in blob for k in ['carousel', 'gallery', 'orbit', 'path-carousel', 'card-stack']):
        families["8. Galeri, Carousel & Çoklu Görsel Yolları"].append(item)
    elif any(k in blob for k in ['3d', 'sphere', 'orb', 'device', 'isometric', 'model', 'gltf', 'cube']):
        families["5. 3D Sahneleme, Cihazlar (Mockup) & Küreler"].append(item)
    elif any(k in blob for k in ['overlay', 'hud', 'camcorder', 'glitch', 'scanline', 'crt', 'grain', 'dust', 'noise']):
        families["6. Video Üstü Katmanlar (Overlays, HUD, Glitch, Scanline)"].append(item)
    else:
        families["7. Arkaplanlar, Shaders, Parçacıklar & Dokular"].append(item)

total_categorized = sum(len(v) for v in families.values())
print(f"Total processed: {total_categorized}")
for fam, items in families.items():
    print(f"\n==========================================")
    print(f"{fam} (Toplam: {len(items)} adet)")
    print(f"==========================================")
    # print top 6 with names and what they do
    for it in items[:6]:
        print(f"* [{it['name']}] -> {it['title']}: {it['description'][:90]}...")
