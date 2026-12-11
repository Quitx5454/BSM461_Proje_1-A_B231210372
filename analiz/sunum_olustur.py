# -*- coding: utf-8 -*-
"""Ölçüm kanıtlarından düzenlenebilir PPTX ve eşdeğer PDF sunum üretir."""
from pathlib import Path
import re
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parent.parent
NAME = os.environ.get('BSM461_SUNUM_ADI', 'BSM461_Proje_1-A_B231210372_sunum')
PPT = ROOT / (NAME + '.pptx')
PDF = ROOT / (NAME + '.pdf')
if PPT.exists() or PDF.exists():
    raise SystemExit('Sunum dosyası zaten var; üzerine yazılmaz.')
pdfmetrics.registerFont(TTFont('Arial', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold', 'C:/Windows/Fonts/arialbd.ttf'))
p = Presentation(); p.slide_width = Inches(13.333); p.slide_height = Inches(7.5)
c = canvas.Canvas(str(PDF), pagesize=(960, 540))
W, H = 960, 540
navy='#102b46'; blue='#245da1'; teal='#007f86'; gray='#4b5b6b'; pale='#e8f1fa'; green='#e5f4f1'

def rgb(v): return RGBColor.from_string(v.lstrip('#'))
def slide(title, subtitle=''):
    global s
    s=p.slides.add_slide(p.slide_layouts[6]); c.setFillColorRGB(1,1,1); c.rect(0,0,W,H,fill=1,stroke=0)
    rect(0,0,W,9,blue); text(40,24,880,32,title,25,navy,True)
    if subtitle: text(40,62,880,22,subtitle,12,gray)
def rect(x,y,w,h,color):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x/72), Inches(y/72), Inches(w/72), Inches(h/72)); sh.fill.solid(); sh.fill.fore_color.rgb=rgb(color); sh.line.fill.background()
    c.setFillColor(color); c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def text(x,y,w,h,value,size=16,color=navy,bold=False):
    box=s.shapes.add_textbox(Inches(x/72), Inches(y/72), Inches(w/72), Inches(h/72)); tf=box.text_frame; tf.word_wrap=True
    tf.margin_left=0; tf.margin_right=0; tf.margin_top=0; tf.margin_bottom=0
    for i,line in enumerate(value.split('\n')):
        a=tf.paragraphs[0] if i==0 else tf.add_paragraph(); a.text=line; a.font.name='Arial'; a.font.size=Pt(size); a.font.bold=bold; a.font.color.rgb=rgb(color); a.space_after=Pt(0)
    c.setFillColor(color); c.setFont('ArialBold' if bold else 'Arial',size)
    for i,line in enumerate(value.split('\n')): c.drawString(x,H-y-size-i*(size*1.2),line)
def image(path,x,y,w,h):
    s.shapes.add_picture(str(ROOT/path), Inches(x/72), Inches(y/72), width=Inches(w/72), height=Inches(h/72)); c.drawImage(str(ROOT/path),x,H-y-h,w,h,mask='auto')
def image_crop(path,x,y,w,h,left,top,right,bottom):
    pic=s.shapes.add_picture(str(ROOT/path), Inches(x/72), Inches(y/72), width=Inches(w/72), height=Inches(h/72))
    pic.crop_left=left; pic.crop_top=top; pic.crop_right=right; pic.crop_bottom=bottom
    iw=w/(1-left-right); ih=h/(1-top-bottom)
    c.saveState(); clip=c.beginPath(); clip.rect(x,H-y-h,w,h); c.clipPath(clip,stroke=0,fill=0)
    c.drawImage(str(ROOT/path), x-left*iw, H-y-h-bottom*ih, iw, ih, mask='auto'); c.restoreState()
def box(x,y,w,h,title,sub,color=pale):
    rect(x,y,w,h,color); text(x+7,y+9,w-14,20,title,13,navy,True); text(x+7,y+29,w-14,h-30,sub,10,gray)
def footer(n): text(40,514,880,15,f'BSM461  |  1-A · B231210372                                      {n} / 8',9,gray); c.showPage()

slide('Web Sunucu Log Analizi ve Pano', 'Sakarya Üniversitesi · Bilgisayar Mühendisliği · BSM 461 · Dr. Öğr. Üyesi Sümeyye Kaynak · Şablon 1')
text(40,91,870,20,'AKIŞ HATTI  ·  temizleme → tekrar ayıklama → HMAC  ·  checkpoint',13,blue,True)
for x,t,u in [(40,'Üretici','JSON'),(170,'Kafka','71 bölüm · RF=1'),(300,'Spark akış','temizle · HMAC'),(430,'S3 temiz','Parquet'),(560,'Pencere','5 dk · 10 dk WM'),(690,'Elasticsearch','pencere özeti'),(820,'Kibana','pano')]:
    box(x,120,110,58,t,u)
    if x<820: text(x+112,137,18,20,'→',15,blue)
text(40,188,870,18,'Checkpoint: temizleme ve pencere işleri · Watermark: 10 dk',12,blue,True)
text(40,220,870,20,'TOPLU HAT  ·  hatalı zorunlu alanlar ayrı Delta karantinasına',13,teal,True)
for x,t,u in [(40,'Üretici','JSON'),(220,'S3 ham','SeaweedFS'),(400,'Spark Batch','join + HMAC'),(580,'Delta Lake','v0 · v1 · v2'),(760,'Python','grafikler')]:
    box(x,250,150,58,t,u,green)
    if x<760: text(x+152,267,20,20,'→',15,teal)
text(400,315,510,18,'Karantina: geçersiz / eksik zorunlu alanlar → ayrı Delta tablosu',11,teal,True)
text(40,330,880,24,'Kafka 4.0 · Spark 3.5.3 · Delta 3.2.1 · SeaweedFS 4.48 · ES/Kibana 8.15.3',14,gray)
text(40,383,880,55,'Osman Oğuzhan Kırık — B231210372     Belkıs Nilay Yılmaz — B231210376\nZekiye Nur Kırat — B231210388                         Şube 1-A',14,navy,True); footer(1)

slide('Senaryo ve sorular', 'E-ticaret web sunucuları · hedefler, ölçülmüş kapasite değildir')
for x,t,u in [(40,'25.000 / 100.000','ortalama / tepe olay/s'),(270,'≤ 600 s','uyarı hedefi'),(500,'≤ %1','geç veri kaybı'),(730,'≤ 50 ms','servis sorgusu p99')]: box(x,110,190,78,t,u)
text(40,230,850,25,'Batch',19,blue,True); text(40,265,850,60,'• Günün saatine göre trafik nasıl değişiyor?\n• En çok 5xx hatası hangi yollarda?',17)
text(40,345,850,25,'Streaming',19,teal,True); text(40,380,850,60,'• Son 5 dakikada 5xx oranı %15 eşiğini aştı mı?\n• En yavaş yollar hangileri?',17)
text(40,475,850,20,'Ham veri saklama hedefi: 365 gün; yerelde üretim politikası uygulanmış değil.',12,gray); footer(2)

slide('Karar 1 · Parquet + zstd', 'Mac-M2-16GB · 3.000.000 ham kayıt · aynı deney koşulları')
data=[('JSON',540.16,1.010),('Parquet snappy',48.85,.310),('Parquet zstd',40.68,.269),('Parquet gzip',40.91,.249)]
for i,(label,mb,sec) in enumerate(data):
    y=125+i*65; text(45,y,180,25,label,16); rect(225,y,mb/540.16*440,25,teal if i==2 else blue); text(680,y,230,24,f'{mb:.2f} MB   |   {sec:.3f} s'.replace('.',','),14)
text(45,414,850,45,'zstd: JSON’dan yaklaşık %92,5 küçük; snappy’den yaklaşık %16,7 küçük.\nOkuma farkı dönüşümlü deneylerde ölçüm saçılımı içinde.',16,navy,True)
text(45,475,850,22,'112 küçük dosya → 14; Q1 0,409 s → 0,221 s. Kayıt: adım 02.',11,gray); footer(3)

slide('Karar 2 · 10 dakika watermark', 'Windows-Yerel · 30 saniyelik üretim deneyleri · tekil olay farkı')
text(45,105,870,25,'5 dk pencere  |  1 dk kayma  |  10 dk watermark',19,navy,True)
rect(45,145,335,6,blue); rect(112,158,335,6,teal)
text(45,169,580,16,'← 5 dk pencere →   |   kayma 1 dk',11,gray)
text(555,145,350,30,'Watermark: en büyük olay zamanı − 10 dk',11,gray)
for i,(lab,a,b) in enumerate([('%5 geç veri',2.375,0),('%30 geç veri',14.570,0)]):
    y=215+i*90; text(45,y,210,25,lab,18); rect(260,y,250*a/15,24,blue); text(520,y,180,22,f'2 dk: %{a:.3f}'.replace('.',','),15)
    rect(260,y+31,3,21,teal); text(275,y+31,570,20,('10 dk: net sayı eşit' if i==0 else '10 dk: kaynak/çıktı kümesi eşit'),14,teal)
text(45,420,870,48,'2 dk, %1 hedefini aştı; 10 dk seçildi. Sayı eşitliği küme eşitliğini tek başına kanıtlamaz.',14,navy,True)
text(45,480,870,20,'İlk pencere sonucu: 36,851 s; hafif yük, tek örnek, pencere bitişinden itibaren.',11,gray); footer(4)

slide('Demo · Kafka ve Spark Streaming', 'Üretici → Kafka → Spark temizleme → S3 → pencere analizi → Elasticsearch')
image_crop('kanit/bagimsiz-test/03-akis-sonuclari.png',45,118,580,300,.68,.04,0,.35)
box(650,125,260,90,'71 Kafka bölümü','Doğrusal ilk tahmin;\n100.000 olay/s doğrulanmadı.')
box(650,240,260,90,'Örnek akış','%15 eşik · 5 dk pencere\n10 dk watermark',green)
text(45,423,850,22,'Gerçek test: 3.007 Kafka kaydı okundu, 7 tekrar ayıklandı.',15,navy,True)
text(45,453,850,38,'Görüntü: Zekiye’nin ES pencere sonuçları; canlı demo / video henüz hazırlanmadı.\nKaynak: bağımsız test akış ilerleme kaydı ve ES ekranı.',12,gray); footer(5)

slide('Demo · Elasticsearch ve Kibana', 'Pencere özetleri · %15 eşik · trafik · yavaş yollar · güncellik')
image_crop('kanit/adim11-kibana-pano-teslim.png',40,122,590,300,0,.235,0,.39)
text(660,115,250,25,'p99 sorgu gecikmesi',18,navy,True)
for i,(label,val) in enumerate([('Son hata','20,66 ms'),('Yol arama','8,88 ms'),('Yol toplama','15,33 ms')]):
    y=170+i*64; box(660,y,250,50,label,val)
text(660,390,260,80,'Hedef ≤ 50 ms\nTek düğüm · küçük indeks\nTek seri istemci',13,gray)
text(40,449,590,30,'Ekran: Windows-Yerel · son pencere BAYAT / GEÇİCİ',12,gray,True)
text(40,494,890,16,'600 s üstü bayat. Üst zaman/KQL filtresi Vega sorgularına uygulanmaz.',10,gray); footer(6)

slide('Gerçek kırılma · Elasticsearch kesintisi', 'Windows-Yerel · servis durduruldu, aynı checkpoint ile yeniden başlatıldı')
for x,t,u in [(40,'Normal','ES açık'),(190,'Kesinti','ES durduruldu'),(340,'Hata','Spark yazamadı'),(490,'Yeniden','ES başlatıldı'),(640,'Devam','aynı checkpoint'),(790,'Kontrol','belge eşleşti')]:
    box(x,125,130,65,t,u)
    if x<790: text(x+132,148,18,20,'→',15,blue)
text(45,250,870,32,'15 oran + 155 yol = 170 belge',23,navy,True)
text(45,300,870,30,'Eksik 0     |     Fazla 0     |     İçerik farkı 0',20,teal,True)
text(45,346,870,25,'Mekanizmalar: checkpoint + deterministik belge kimliği',16,blue,True)
text(45,383,870,55,'Toplam toparlanma süresi bilinmiyor; uçtan uca exactly-once kanıtlanmadı.\nDiğer riskler: sıcak bölüm · kısa watermark · yarım Parquet · S3 healthcheck.',14,gray)
text(45,463,850,23,'Düzeltilmiş otomasyonun tamamı yeniden çalıştırılmadı.',12,gray); footer(7)

slide('Analiz bulgusu · trafik saatleri', 'Delta v2 · 3.206.125 temiz kayıt · Europe/Istanbul')
image('kanit/adim07-g1-guncel.png',45,112,570,330)
text(650,155,260,25,'19.00  →  18.258',19,blue,True); text(650,205,260,25,'03.00  →    1.404',19,teal,True)
text(650,260,260,45,'Yaklaşık 13 kat fark\ngünlük ortalama / saat',15)
text(45,470,850,25,'Kapasite planı tepeye göre yapılmalı; gerçek 100.000 olay/s hâlâ doğrulanmadı.',13,gray); footer(8)
notes = (ROOT/'sunum-konusma-notlari.md').read_text(encoding='utf-8')
sections = re.split(r'(?m)^## [1-8] — ', notes)[1:]
if len(sections) != len(p.slides):
    raise SystemExit('Konuşma notları slayt sayısıyla eşleşmiyor')
for page, note in zip(p.slides, sections):
    page.notes_slide.notes_text_frame.text = note.split('\n\n', 1)[0] + '\n\n' + note.split('\n\n', 1)[1].split('\n\nToplam planlanan', 1)[0].strip()
c.save(); p.save(str(PPT)); print('Oluşturuldu:',PPT,PDF)
