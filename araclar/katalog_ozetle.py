import subprocess
import json

res = subprocess.run("npx hyperframes catalog --json", shell=True, capture_output=True, text=True)
stdout = res.stdout
json_start = stdout.find('[')
data = json.loads(stdout[json_start:])

categories = {
    '1. Canlı UI, Sosyal Feed & İmleç Simülasyonu': ['mock-ui', 'cursor', 'product-demo', 'feed', 'chat', 'browser'],
    '2. Grafik, Veri & Finansal Göstergeler': ['data', 'chart', 'metric', 'counter', 'gauge', 'graph'],
    '3. Kinetik Tipografi, Redaksiyon & Kod': ['typography', 'reveal', 'code', 'typewriter', 'highlight', 'redaction'],
    '4. Karşılaştırma, Dönüşüm & Bölünmüş Ekran': ['carousel', 'before-after', 'split', 'compare', 'wipe', 'morph'],
    '5. 3D Sahneleme, Cihaz & Doküman/Kitap': ['3d', 'book', 'card', 'device', 'isometric', 'perspective'],
    '6. Dokusal Katmanlar, Kamera & Efektler': ['overlay', 'texture', 'shader', 'background', 'grain', 'zoom', 'blur']
}

summary = {cat: [] for cat in categories}

for item in data:
    tags = [t.lower() for t in item.get('tags', [])]
    name = item.get('name', '').lower()
    title = item.get('title', '')
    desc = item.get('description', '')
    full_text = f"{name} {title.lower()} {desc.lower()} {' '.join(tags)}"
    
    assigned = False
    for cat, match_words in categories.items():
        if any(w in full_text for w in match_words):
            summary[cat].append({
                'name': item.get('name'),
                'title': title,
                'desc': desc
            })
            assigned = True
            break

for cat, items in summary.items():
    print(f"\n### {cat} (Toplam: {len(items)} bileşen)")
    for it in items[:12]:
        print(f"- **`{it['name']}`**: {it['title']} — {it['desc']}")
