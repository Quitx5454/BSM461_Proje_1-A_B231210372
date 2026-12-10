"""Eski ve düzeltilmiş özetleri üzerine yazmadan karşılaştır."""
import csv
import json
from pathlib import Path
from olcum import ekle

k = Path(__file__).resolve().parent.parent / 'kanit'
out = k / 'adim07-dogrulama-karsilastirma.json'
if out.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
sonuc = {}
for label, key in [('t1', 'saat_tr'), ('t2', 'yol_norm')]:
    def oku(path):
        with path.open(encoding='utf-8', newline='') as f:
            return {r[key]: r for r in csv.DictReader(f)}
    once = oku(k / ('adim07-' + label + '.csv'))
    sonra = oku(k / ('adim07-dogrulama-' + label + '.csv'))
    fark = sorted(x for x in set(once) | set(sonra) if once.get(x) != sonra.get(x))
    sonuc[label] = {'once_grup': len(once), 'sonra_grup': len(sonra), 'farkli_anahtar': fark}
    ekle('adim-07', 'Z10 dogrulama ' + label + ' farkli grup', 'ayri cikti; Delta v2', 1, len(fark), 'grup')
with out.open('x', encoding='utf-8') as f:
    json.dump(sonuc, f, ensure_ascii=False, indent=2)
print(json.dumps(sonuc, ensure_ascii=False))
if any(r['farkli_anahtar'] for r in sonuc.values()):
    raise SystemExit('Özetlerde fark var; incelenmeli')
