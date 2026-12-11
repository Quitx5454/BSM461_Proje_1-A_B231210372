# -*- coding: utf-8 -*-
"""rapor-taslak.md dosyasını kanıtları koruyarak PDF taslağına dönüştürür.

Kullanım: python analiz/rapor_pdf_olustur.py <yeni-pdf-yolu>
Gereksinim: reportlab; Windows'ta Arial, diğer sistemlerde DejaVu Sans.
"""
import html
import re
import sys
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image, KeepTogether

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) != 2:
    raise SystemExit('Kullanım: python analiz/rapor_pdf_olustur.py <yeni-pdf-yolu>')
target = Path(sys.argv[1]).resolve()
if target.exists():
    raise SystemExit('PDF mevcut; üzerine yazılmaz')
fonts = [(Path('C:/Windows/Fonts/arial.ttf'), Path('C:/Windows/Fonts/arialbd.ttf')),
         (Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'), Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))]
normal, bold = next(((n, b) for n, b in fonts if n.exists() and b.exists()), (None, None))
if normal is None:
    raise SystemExit('Unicode destekli Arial veya DejaVu Sans bulunamadı')
pdfmetrics.registerFont(TTFont('Rapor', str(normal)))
pdfmetrics.registerFont(TTFont('RaporBold', str(bold)))
pdfmetrics.registerFontFamily('Rapor', normal='Rapor', bold='RaporBold', italic='Rapor', boldItalic='RaporBold')
body = ParagraphStyle('Govde', fontName='Rapor', fontSize=11, leading=15, spaceAfter=7, splitLongWords=True)
small = ParagraphStyle('Tablo', parent=body, fontSize=11, leading=13, spaceAfter=0)
h1 = ParagraphStyle('Baslik', parent=body, fontName='RaporBold', fontSize=18, leading=23, alignment=TA_CENTER, spaceAfter=18)
h2 = ParagraphStyle('Bolum', parent=body, fontName='RaporBold', fontSize=15, leading=19, spaceBefore=4, spaceAfter=11)
h3 = ParagraphStyle('AltBolum', parent=body, fontName='RaporBold', fontSize=12, leading=16, spaceBefore=7, spaceAfter=6)
available_width = A4[0] - 4 * cm

def markup(s):
    s = html.escape(s.strip())
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`([^`]+)`', r'\1', s)
    return s

def diagram():
    d = Drawing(available_width, 148)
    rows = [(['Kaynak','Kafka 4.0','Spark temiz','S3 temiz','Spark analiz','ES + Kibana'], 94),
            (['Üretici','S3 ham','Spark toplu','Delta Lake','Python grafik'], 25)]
    for labels, y in rows:
        width = 74 if len(labels) == 6 else 84
        gap = (available_width-len(labels)*width)/(len(labels)-1)
        for i, label in enumerate(labels):
            x = i*(width+gap)
            d.add(Rect(x,y,width,34,rx=4,ry=4,fillColor=colors.HexColor('#e8f1fb'),strokeColor=colors.HexColor('#4472a4')))
            d.add(String(x+width/2,y+12,label,textAnchor='middle',fontName='Rapor',fontSize=11))
            if i < len(labels)-1:
                end = x+width+gap-3
                d.add(Line(x+width,y+17,end,y+17,strokeColor=colors.HexColor('#4472a4')))
                d.add(Polygon([end,y+17,end-5,y+20,end-5,y+14],fillColor=colors.HexColor('#4472a4'),strokeColor=None))
    return d

doc = SimpleDocTemplate(str(target), pagesize=A4, leftMargin=2*cm, rightMargin=2*cm,
                        topMargin=1.8*cm, bottomMargin=1.8*cm, title='BSM461 Rapor Taslağı')
lines = (ROOT/'rapor-taslak.md').read_text(encoding='utf-8').splitlines()
story = []
i = 0
first_section = True
while i < len(lines):
    line = lines[i].strip()
    if not line:
        i += 1; continue
    if line == '[[PAGEBREAK]]':
        story.append(PageBreak()); i += 1; continue
    if line == '[[MIMARI]]':
        story.append(diagram()); i += 1; continue
    if line.startswith('# '):
        story.append(Paragraph(markup(line[2:]), h1)); i += 1; continue
    if line.startswith('## '):
        if not first_section:
            story.append(PageBreak())
        first_section = False
        story.append(Paragraph(markup(line[3:]), h2)); i += 1; continue
    if line.startswith('### '):
        story.append(Paragraph(markup(line[4:]), h3)); i += 1; continue
    image = re.fullmatch(r'!\[(.*?)\]\((.*?)\)', line)
    if image:
        img = Image(str(ROOT/image.group(2)))
        ratio = min(available_width/img.imageWidth, 9*cm/img.imageHeight)
        img.drawWidth, img.drawHeight = img.imageWidth*ratio, img.imageHeight*ratio
        following = i + 1
        while following < len(lines) and not lines[following].strip():
            following += 1
        if following < len(lines) and lines[following].strip().startswith('**Şekil'):
            story.append(KeepTogether([img, Spacer(1, 5), Paragraph(markup(lines[following]), body)]))
            i = following + 1
        else:
            story.append(img); story.append(Spacer(1, 5)); i += 1
        continue
    if line.startswith('|'):
        rows = []
        while i < len(lines) and lines[i].strip().startswith('|'):
            cells = [x.strip() for x in lines[i].strip().strip('|').split('|')]
            if not all(re.fullmatch(r'[-: ]+', c) for c in cells):
                rows.append([Paragraph(markup(c), small) for c in cells])
            i += 1
        if rows:
            count = len(rows[0])
            widths = ([available_width*.32, available_width*.68] if count == 2 else
                      [available_width/count]*count)
            t = Table(rows, colWidths=widths, repeatRows=1, hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e8f1fb')),
                                   ('GRID',(0,0),(-1,-1),0.3,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),
                                   ('LEFTPADDING',(0,0),(-1,-1),5),('RIGHTPADDING',(0,0),(-1,-1),5),
                                   ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
            story.append(t); story.append(Spacer(1, 8))
        continue
    story.append(Paragraph(markup(line), body)); i += 1

def page(canvas, doc):
    canvas.saveState()
    canvas.setFont('Rapor', 11)
    canvas.drawString(2*cm, 1.05*cm, 'B231210372 · TASLAK — grup onayı ve teslim bilgileri bekliyor')
    canvas.drawRightString(A4[0]-2*cm, 1.05*cm, str(doc.page))
    canvas.restoreState()

doc.build(story, onFirstPage=page, onLaterPages=page)
print('PDF oluşturuldu:', target)
