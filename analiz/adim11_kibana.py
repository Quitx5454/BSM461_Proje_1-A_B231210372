# -*- coding: utf-8 -*-
"""Mevcut ES özetlerinden yeni Kibana nesneleri ve taşınabilir dışa aktarma oluşturur."""
import json
import urllib.error
import urllib.request
from pathlib import Path

BASE = 'http://localhost:5601'
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'kanit' / 'adim11-kibana-dashboard.ndjson'
PREFIX = 'b231210372-pano-v1'
if OUT.exists():
    raise SystemExit('Dışa aktarma zaten var; üzerine yazılmaz')

def call(method, path, body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    req = urllib.request.Request(BASE + path, data=data, method=method,
                                 headers={'kbn-xsrf': 'bsm461', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()

def data(index, sort, size=1000):
    return {'url': {'index': index, 'body': {'size': size, 'sort': sort}}, 'format': {'property': 'hits.hits'}}

def plot(title, spec):
    vis = {'title': title, 'type': 'vega', 'params': {'spec': json.dumps(spec, ensure_ascii=False)}, 'aggs': []}
    return {'title': title, 'visState': json.dumps(vis, ensure_ascii=False), 'uiStateJSON': '{}',
            'description': 'BSM461 pencere özetleri; zaman filtresi uygulanmaz, son veriler okunur.',
            'kibanaSavedObjectMeta': {'searchSourceJSON': '{}'}}

schema = 'https://vega.github.io/schema/vega-lite/v5.json'
ratio_data = data('z6z9-es01-oran', [{'window.end': 'desc'}])
extract = [{'calculate': "toDate(datum._source.window.end)", 'as': 'bitis'},
           {'calculate': 'datum._source.oran * 100', 'as': 'yuzde'},
           {'calculate': 'datum._source.durumlu', 'as': 'durumlu'},
           {'calculate': 'datum._source.hata', 'as': 'hata'}]
ratio = {'$schema': schema, 'data': ratio_data, 'transform': extract,
         'layer': [{'mark': {'type': 'line', 'point': True}, 'encoding': {
             'x': {'field': 'bitis', 'type': 'temporal', 'title': 'Pencere bitişi (UTC)', 'scale': {'type': 'utc'}, 'axis': {'format': '%H:%M'}},
             'y': {'field': 'yuzde', 'type': 'quantitative', 'title': '5xx (%)'},
             'tooltip': [{'field': x, 'type': t} for x, t in [('bitis','temporal'),('yuzde','quantitative'),('hata','quantitative'),('durumlu','quantitative')]]}},
             {'data': {'values': [{'esik': 15}]}, 'mark': {'type': 'rule', 'color': 'red'},
              'encoding': {'y': {'field': 'esik', 'type': 'quantitative'}}}]}
traffic = {'$schema': schema, 'data': ratio_data, 'transform': extract, 'mark': {'type': 'bar', 'color': '#0072b2'},
           'encoding': {'x': {'field': 'bitis', 'type': 'temporal', 'title': 'Pencere bitişi (UTC)', 'scale': {'type': 'utc'}, 'axis': {'format': '%H:%M'}},
                        'y': {'field': 'durumlu', 'type': 'quantitative', 'title': 'Durum kodu bilinen istek'},
                        'tooltip': [{'field': 'bitis', 'type': 'temporal'}, {'field': 'durumlu', 'type': 'quantitative'}]}}
slow = {'$schema': schema, 'data': data('z6z9-es01-yollar', [{'window.end':'desc'}]),
        'transform': [{'calculate': 'toDate(datum._source.window.end)', 'as': 'bitis'},
                      {'joinaggregate': [{'op': 'max', 'field': 'bitis', 'as': 'son'}]},
                      {'filter': 'datum.bitis == datum.son'},
                      {'calculate': 'datum._source.yol_norm', 'as': 'yol'},
                      {'calculate': 'datum._source.ortalama_ms', 'as': 'sure'},
                      {'calculate': 'datum._source.istek', 'as': 'istek'}],
        'mark': {'type':'bar','color':'#cc6677'}, 'encoding': {
            'y': {'field':'yol','type':'nominal','sort':'-x','title':'Yol (son pencere)'},
            'x': {'field':'sure','type':'quantitative','title':'Ortalama süre (ms)'},
            'tooltip': [{'field': x, 'type': t} for x,t in [('yol','nominal'),('sure','quantitative'),('istek','quantitative'),('bitis','temporal')]]}}
status = {'$schema': schema, 'data': data('z6z9-es01-oran', [{'window.end':'desc'}], 1),
          'transform': [{'calculate': 'toDate(datum._source.window.end)', 'as': 'bitis'},
                        {'calculate': 'toDate(datum._source.window.start)', 'as': 'baslangic'},
                        {'calculate': 'toDate(datum._source.yayin_zamani_utc)', 'as': 'yayin'},
                        {'calculate': "datum.baslangic > now() || datum.yayin > now() ? 'GELECEK ZAMAN — kontrol edin' : (now() - datum.bitis > 600000 || now() - datum.yayin > 600000 ? 'BAYAT (>600 sn)' : 'GÜNCEL (<600 sn)')", 'as': 'durum'},
                        {'calculate': "'Durum: ' + datum.durum + ' | Pencere bitişi: ' + utcFormat(datum.bitis, '%Y-%m-%d %H:%M:%S UTC') + ' | GEÇİCİ: kesinleşme bilinmiyor'", 'as': 'metin'}],
          'mark': {'type':'text','align':'left','baseline':'middle','fontSize':14},
          'encoding': {'text': {'field':'metin','type':'nominal'}}}
specs = [('oran','5xx oranı ve %15 eşik',ratio), ('trafik','Penceredeki durum kodu bilinen trafik',traffic),
         ('yollar','Son pencerede en yavaş yollar',slow), ('durum','Pencere zamanı ve veri durumu',status)]
objects = [('visualization', PREFIX+'-'+name, plot(title, spec)) for name,title,spec in specs]
panels=[]
for i,(name,title,spec) in enumerate(specs):
    layouts=[(0,0,24,4),(0,4,24,12),(24,4,24,12),(0,16,48,15)]
    x,y,w,h=layouts[i]
    panels.append({'version':'8.15.3','type':'visualization','panelIndex':str(i+1),
                   'gridData':{'x':x,'y':y,'w':w,'h':h,'i':str(i+1)},'embeddableConfig':{},'panelRefName':'panel_'+str(i+1)})
refs=[{'name':'panel_'+str(i+1),'type':'visualization','id':PREFIX+'-'+name} for i,(name,_,_) in enumerate(specs)]
dashboard={'title':'BSM461 — Web log özeti (zaman/KQL filtresi uygulanmaz)', 'description':'Son pencere verisi; kesinleşme bilinmiyor. 600 sn bayatlık sınırı.',
           'panelsJSON':json.dumps(panels),'optionsJSON':json.dumps({'useMargins':True,'hidePanelTitles':False}),
           'timeRestore':False,'kibanaSavedObjectMeta':{'searchSourceJSON':'{"query":{"language":"kuery","query":""},"filter":[]}'}}
all_ids=[(typ, ident) for typ,ident,_ in objects]+[('dashboard',PREFIX)]
for typ,ident in all_ids:
    try:
        call('GET','/api/saved_objects/'+typ+'/'+ident)
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
    else:
        raise SystemExit('Nesne zaten var; üzerine yazılmaz: '+ident)
for typ,ident,attrs in objects:
    call('POST','/api/saved_objects/'+typ+'/'+ident,{'attributes':attrs,'references':[]})
call('POST','/api/saved_objects/dashboard/'+PREFIX,{'attributes':dashboard,'references':refs})
export = call('POST','/api/saved_objects/_export',{'objects':[{'type':'dashboard','id':PREFIX}], 'includeReferencesDeep':True})
with OUT.open('xb') as f:
    f.write(export)
print('Pano oluşturuldu, nesneler:', len(all_ids), 'dışa aktarma:', OUT.name)
print('Pano: http://localhost:5601/app/dashboards#/view/'+PREFIX)
