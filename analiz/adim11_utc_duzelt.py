"""Bu adımda oluşturulan iki görselin zaman eksenini UTC yap ve yeni dışa aktar."""
import json
import urllib.request
from pathlib import Path

BASE = 'http://localhost:5601'
OUT = Path(__file__).resolve().parent.parent / 'kanit/adim11-kibana-dashboard-teslim.ndjson'
if OUT.exists():
    raise SystemExit('Dışa aktarma var; üzerine yazılmaz')

def call(method, path, body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    req = urllib.request.Request(BASE + path, method=method, data=data,
                                 headers={'kbn-xsrf': 'bsm461', 'Content-Type':'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

for name in ('oran', 'trafik'):
    path = '/api/saved_objects/visualization/b231210372-pano-v1-' + name
    obj = json.loads(call('GET', path))
    vis = json.loads(obj['attributes']['visState'])
    spec = json.loads(vis['params']['spec'])
    axis = spec['layer'][0]['encoding']['x'] if name == 'oran' else spec['encoding']['x']
    axis['title'], axis['scale'], axis['axis'] = 'Pencere bitişi (UTC)', {'type':'utc'}, {'format':'%H:%M'}
    vis['params']['spec'] = json.dumps(spec, ensure_ascii=False)
    call('PUT', path, {'attributes': {'visState': json.dumps(vis, ensure_ascii=False)}})
call('PUT', '/api/saved_objects/dashboard/b231210372-pano-v1',
     {'attributes': {'title': 'BSM461 — Web log özeti (zaman/KQL filtresi uygulanmaz)'}})
result = call('POST', '/api/saved_objects/_export', {'objects':[{'type':'dashboard','id':'b231210372-pano-v1'}], 'includeReferencesDeep': True})
with OUT.open('xb') as f:
    f.write(result)
print('İki zaman ekseni UTC; yeni dışa aktarma:', OUT.name)
