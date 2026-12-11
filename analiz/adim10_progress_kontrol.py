"""İki akış sorgusunun ilerleme kayıtlarındaki watermark sayaçlarını özetle."""
import json
from pathlib import Path
from olcum import ekle

k = Path(__file__).resolve().parent.parent / 'kanit'
out = k / 'adim10-progress-ozet.json'
if out.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
rows = [json.loads(s) for s in (k / 'adim04-gec30kontrol01-analiz-progress.jsonl').read_text(encoding='utf-8').splitlines()]
queries = {}
for r in rows:
    q = queries.setdefault(r['id'], {'girdi': 0, 'watermark_atilan': 0, 'partiler': 0})
    q['girdi'] += r['numInputRows']
    q['watermark_atilan'] += sum(x.get('numRowsDroppedByWatermark', 0) for x in r['stateOperators'])
    q['partiler'] += 1
with out.open('x', encoding='utf-8') as f:
    json.dump(queries, f, ensure_ascii=False, indent=2)
for n, q in enumerate(queries.values(), 1):
    for key, val in q.items():
        ekle('adim-10', 'Z8 gec30 analiz ' + key, 'iki sorgu, available-now, 10 dk watermark', n, val, 'parti' if key == 'partiler' else 'kayit')
print(json.dumps(queries, ensure_ascii=False))
