"""Akışın hata oranı ve eşik bayrağını, sayımları üzerinden bağımsız kontrol et."""
import json
from pathlib import Path
from olcum import ekle

k = Path(__file__).resolve().parent.parent / 'kanit'
out = k / 'adim10-oran-hesap-kontrol.json'
if out.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
rows = [json.loads(line) for line in (k / 'adim04-gec30kontrol01-oran-sonuc.jsonl').read_text(encoding='utf-8').splitlines()]
different_ratio = different_alert = 0
for row in rows:
    expected = row['hata'] / row['durumlu'] if row['durumlu'] else None
    actual = row.get('oran')
    different_ratio += int((actual is None) != (expected is None) or
                           (actual is not None and expected is not None and abs(actual - expected) > 1e-12))
    alert = expected > .15 if expected is not None else None
    different_alert += int(row.get('esik_asildi') != alert)
result = {'guncelleme_sayisi': len(rows), 'oran_hatasi': different_ratio, 'esik_hatasi': different_alert, 'esik': .15}
with out.open('x', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
for key in ('guncelleme_sayisi', 'oran_hatasi', 'esik_hatasi'):
    ekle('adim-10', 'Z8 gec30 ' + key, 'akis ciktisi; yuzde 15 esik', 1, result[key], 'guncelleme')
print(json.dumps(result, ensure_ascii=False))
if different_ratio or different_alert or not rows:
    raise SystemExit('Oran/eşik farkı var veya sonuç boş')
