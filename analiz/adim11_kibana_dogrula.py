"""Pano ve ES kaynaklarını salt okunur kontrol edip ayrı kanıt kaydeder."""
import json
import urllib.request
from pathlib import Path
from datetime import datetime, timezone
from olcum import ekle

k = Path(__file__).resolve().parent.parent / 'kanit/adim11-kibana-dogrulama.json'
if k.exists():
    raise SystemExit('Kanıt mevcut; üzerine yazılmaz')
def get(url, payload=None):
    request = urllib.request.Request(url, data=None if payload is None else json.dumps(payload).encode(),
                                     headers={'Content-Type':'application/json', 'kbn-xsrf':'bsm461'})
    with urllib.request.urlopen(request, timeout=20) as r:
        return json.load(r)
base='http://localhost:9200/'
status=get('http://localhost:5601/api/status')
dashboard=get('http://localhost:5601/api/saved_objects/dashboard/b231210372-pano-v1')
counts={name:get(base+'z6z9-es01-'+name+'/_count')['count'] for name in ('oran','yollar')}
latest=get(base+'z6z9-es01-oran/_search', {'size':1,'sort':[{'window.end':'desc'}]})['hits']['hits'][0]['_source']
end=latest['window']['end']
paths=get(base+'z6z9-es01-yollar/_search', {'size':100,'query':{'term':{'window.end':end}},'sort':[{'ortalama_ms':'desc'}]})['hits']['hits']
now=datetime.now(timezone.utc)
parse=lambda s:datetime.fromisoformat(s.replace('Z','+00:00')).astimezone(timezone.utc)
stale=(now-parse(end)).total_seconds()>600 or (now-parse(latest['yayin_zamani_utc'])).total_seconds()>600
result={'kibana_surumu':status['version']['number'], 'kibana_durum':status['status']['overall']['level'],
        'pano_baslik':dashboard['attributes']['title'], 'pano_referans':len(dashboard['references']),
        'belge_sayilari':counts, 'son_pencere':latest, 'yol_sayisi':len(paths),
        'en_yavas_yol':paths[0]['_source']['yol_norm'], 'en_yavas_ortalama_ms':paths[0]['_source']['ortalama_ms'],
        'sorgu_utc':now.isoformat(), 'bayat':stale, 'kesinlesme':'bilinmiyor'}
with k.open('x', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
for name, value, unit in [('oran_belge',counts['oran'],'belge'),('yol_belge',counts['yollar'],'belge'),
                          ('son_pencere_durumlu',latest['durumlu'],'istek'),('son_pencere_hata',latest['hata'],'istek'),
                          ('son_pencere_oran',latest['oran'],'oran'),('son_pencere_yol_sayisi',len(paths),'yol'),
                          ('en_yavas_ortalama',result['en_yavas_ortalama_ms'],'ms'),('bayat',int(stale),'1=evet')]:
    ekle('adim-11','Z9 Kibana '+name,'canli ES; son pencere; tek sorgu',1,value,unit)
print(json.dumps(result, ensure_ascii=False))
