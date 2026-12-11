"""Taslak rapor PDF'ini okur; sonuçları yeni kanıt dosyasına kaydeder."""
import json
import sys
from pathlib import Path
from pypdf import PdfReader
from olcum import ekle

root = Path(__file__).resolve().parent.parent
out = root / 'kanit/adim13-rapor-dogrulama.json'
if out.exists():
    raise SystemExit('Doğrulama kanıtı mevcut; üzerine yazılmaz')
p = PdfReader(str(root / 'BSM461_Proje_1-A_B231210372.pdf'))
text = [page.extract_text() for page in p.pages]
sizes = []
for page in p.pages:
    page.extract_text(visitor_text=lambda t, cm, tm, font, size: sizes.append(float(size)) if t.strip() else None)
full = '\n'.join(text)
required = ['1. Kapak', '2. Özet', '3. Mimari', '4. Ölçek', '5. Depolama', '6. Bölümleme',
            '7. Toplu hat', '8. Akış hattı', '9. Servis deposu', '10. Veri kalitesi',
            '11. Bu sistem nerede kırılır?', '12. Yapay zekâ kullanım beyanı', '13. Katkı beyanı',
            'Kaynakça', 'Ek A. Veri sözlüğü']
missing = [section for section in required if section not in full]
result = {'toplam_sayfa': len(p.pages), 'metin_asgari_punto': min(sizes),
          'gorsel_sayisi': sum(len(page.images) for page in p.pages),
          'eksik_basliklar': missing, 'katki_son_sayfada': '13. Katkı beyanı' in text[-1],
          'taslak_isaretli': 'TASLAK' in text[0], 'bozuk_unicode_karakteri': '\ufffd' in full,
          'kapak_teslim_kimligi_bekliyor': 'teslim etiketi oluşturulduğunda' in text[0]}
with out.open('x', encoding='utf-8') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
for name, value, unit in [('pdf_sayfa', result['toplam_sayfa'], 'sayfa'),
                          ('pdf_en_kucuk_metin', result['metin_asgari_punto'], 'punto'),
                          ('pdf_gorsel', result['gorsel_sayisi'], 'gorsel'),
                          ('pdf_eksik_baslik', len(missing), 'baslik')]:
    ekle('adim-13', 'Z12 ' + name, 'taslak PDF; pypdf yapisal kontrol', 1, value, unit)
print(json.dumps(result, ensure_ascii=False))
if missing or len(p.pages)>25 or min(sizes)<11 or not result['katki_son_sayfada'] or result['bozuk_unicode_karakteri']:
    raise SystemExit('Yapısal doğrulama başarısız; raporu inceleyin')
