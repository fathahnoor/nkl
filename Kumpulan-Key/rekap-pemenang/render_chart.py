from pathlib import Path
from collections import Counter
from datetime import date
from io import BytesIO
from html import escape

import fitz
from PIL import Image
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg
import json, csv, hashlib, base64

from check_publication import MONTHS, format_period

root=Path(__file__).resolve().parent
source=root/'kartu-2026-11-01--2026-12-18.json'
out=root
rows=json.loads(source.read_text(encoding='utf-8-sig'))
source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
assert len(rows)==528
assert len({(r['source'],r['source_card']) for r in rows})==528
assert all(r['source'] and r['source_card'] and r['verification'] for r in rows)
def prize(r): return 'umrah' if 'umrah' in r['prize'].lower() else 'zamzam'
dates = sorted({date.fromisoformat(row['date']) for row in rows})
assert len(dates) == (dates[-1] - dates[0]).days + 1 == 48
date_index = {day.isoformat(): index for index, day in enumerate(dates, 1)}
period = format_period(dates[0], dates[-1])
day_numbers = range(1, len(dates) + 1)
counts=Counter((prize(r),r['code'],date_index[r['date']]) for r in rows)
totals=Counter(prize(r) for r in rows)
assert totals=={'umrah':48,'zamzam':480}
for d in day_numbers:
    assert sum(v for (p,c,day),v in counts.items() if p=='umrah' and day==d)==1
    assert sum(v for (p,c,day),v in counts.items() if p=='zamzam' and day==d)==10
umrah=Counter({c:sum(counts['umrah',c,d] for d in day_numbers) for c in {r['code'] for r in rows}})
assert +umrah=={'EG':14,'PK':9,'BD':4,'MA':1,'SY':1,'IN':2,'ID':6,'SN':1,'DZ':4,'JO':3,'NG':1,'MU':1,'TN':1}
assert {c:counts['zamzam',c,8] for c in ['IN','EG','SA','PK','BD']}=={'IN':2,'EG':3,'SA':3,'PK':1,'BD':1}
for day,expected in [(48,{'SA':3,'EG':2,'PK':3,'ER':1,'SD':1}),(47,{'PK':4,'IN':2,'EG':2,'SA':2}),(46,{'EG':4,'PK':3,'SD':1,'IN':1,'BD':1}),(45,{'PK':4,'SD':1,'EG':3,'IN':1,'XX':1}),(44,{'EG':4,'IN':2,'MA':1,'SA':1,'YE':1,'PK':1}),(43,{'EG':3,'SA':4,'PK':2,'IN':1}),(42,{'EG':2,'YE':2,'BD':2,'SY':1,'ID':1,'SA':1,'PK':1}),(41,{'EG':4,'PK':2,'IN':2,'BD':1,'YE':1}),(40,{'EG':3,'SA':3,'DE':1,'PK':1,'IN':1,'YE':1}),(39,{'EG':5,'PK':4,'YE':1}),(38,{'PK':4,'EG':3,'SD':1,'SA':1,'BD':1}),(37,{'PK':6,'SD':1,'SA':1,'AF':1,'EG':1}),(36,{'EG':1,'PK':3,'YE':1,'BD':1,'ID':1,'SD':1,'SA':1,'SO':1}),(35,{'PK':2,'EG':2,'IN':2,'CM':1,'TR':1,'YE':2}),(34,{'EG':3,'SA':2,'JO':1,'CN':1,'IN':1,'SD':1,'PK':1}),(33,{'IN':1,'EG':2,'AF':1,'SD':1,'PK':3,'JO':1,'SA':1}),(32,{'EG':1,'KW':1,'SA':3,'PK':2,'BD':1,'IN':2}),(10,{'PK':3,'EG':2,'BD':1,'YE':1,'PH':1,'IN':1,'AF':1}),(11,{'EG':4,'PK':3,'BD':2,'TD':1}),(12,{'PK':5,'EG':3,'BD':1,'SD':1}),(13,{'EG':4,'ID':1,'LK':1,'MA':1,'BD':1,'SA':1,'PK':1}),(14,{'EG':3,'PK':3,'IN':2,'SN':1,'SA':1}),(15,{'IN':1,'SA':2,'EG':3,'SY':1,'BD':2,'PK':1}),(16,{'PK':3,'SD':1,'EG':2,'IN':1,'SA':1,'BD':2}),(17,{'PK':4,'SD':1,'ID':1,'IN':1,'MA':1,'BD':1,'EG':1}),(18,{'EG':6,'PK':1,'MA':1,'YE':1,'IN':1}),(19,{'EG':3,'YE':2,'PK':2,'JO':1,'PS':1,'IN':1}),(20,{'PK':1,'EG':4,'IN':2,'XX':1,'YE':1,'SD':1}),(21,{'EG':2,'PK':2,'JO':1,'NE':1,'ID':1,'BD':1,'IN':2}),(22,{'BD':1,'SA':2,'PK':4,'IN':1,'MA':1,'LB':1}),(23,{'IN':3,'EG':4,'PK':3}),(24,{'SA':2,'EG':6,'PK':1,'BD':1}),(25,{'SA':3,'IN':3,'ID':1,'PK':2,'EG':1}),(26,{'PK':5,'BD':1,'BJ':1,'EG':2,'YE':1}),(27,{'US':1,'EG':2,'SA':4,'IN':2,'PK':1}),(28,{'EG':5,'IN':2,'PK':1,'YE':1,'SD':1}),(29,{'PK':4,'EG':3,'MA':1,'SA':1,'SD':1}),(30,{'PK':5,'IN':3,'SA':1,'EG':1}),(31,{'EG':3,'PK':2,'BD':2,'IN':1,'SA':1,'YE':1})]:
    assert {c:n for (p,c,d),n in counts.items() if p=='zamzam' and d==day}==expected
assert counts['umrah','BD',10]==1 and counts['umrah','PK',11]==1 and counts['umrah','IN',12]==1 and counts['umrah','BD',13]==1 and counts['umrah','PK',14]==1 and counts['umrah','ID',15]==1 and counts['umrah','SN',16]==1 and counts['umrah','EG',17]==1 and counts['umrah','EG',18]==1 and counts['umrah','ID',19]==1 and counts['umrah','DZ',20]==1 and counts['umrah','JO',21]==1 and counts['umrah','EG',22]==1 and counts['umrah','EG',23]==1 and counts['umrah','ID',24]==1 and counts['umrah','NG',25]==1 and counts['umrah','DZ',26]==1 and counts['umrah','EG',27]==1 and counts['umrah','PK',28]==1 and counts['umrah','ID',29]==1 and counts['umrah','PK',30]==1 and counts['umrah','MU',31]==1 and counts['umrah','EG',32]==1 and counts['umrah','TN',33]==1 and counts['umrah','JO',34]==1 and counts['umrah','EG',35]==1 and counts['umrah','DZ',36]==1 and counts['umrah','PK',37]==1
assert counts['umrah','ID',47]==counts['umrah','EG',48]==1
assert counts['umrah','EG',38]==1 and counts['umrah','JO',39]==1 and counts['umrah','PK',40]==1 and counts['umrah','DZ',41]==1 and counts['umrah','EG',42]==1 and counts['umrah','PK',43]==1 and counts['umrah','ID',44]==1 and counts['umrah','EG',45]==1 and counts['umrah','IN',46]==1
codes = sorted({r['code'] for r in rows})
country_totals = Counter()
last_win = {}
for (category, code, day), count in counts.items():
    country_totals[category, code] += count
    last_win[category, code] = max(day, last_win.get((category, code), 0))

ranked_countries = {
    category: sorted(
        (code for code in codes if country_totals[category, code]),
        key=lambda code: (-country_totals[category, code], -last_win[category, code], code),
    )
    for category in ('umrah', 'zamzam')
}
flags_path=root/'flag-assets.json'
flags={r['code'].upper():Image.open(BytesIO(base64.b64decode(r['data']))).convert('RGBA') for r in json.loads(flags_path.read_text())}
assert set(codes)-{'XX'}<=set(flags)
zamzam_codes = ranked_countries['zamzam']
assert len(zamzam_codes)==30 and {'ER','DE','SO','CM','TR','CN','JO','PS','MA','SY','XX','NE','LB','KW'} <= set(zamzam_codes)
S=2; W,H=2796,2312
elements = []

def rect(x, y, width, height, fill, radius=0, extra=''):
    elements.append(
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{radius}" '
        f'fill="{fill}"{extra} />'
    )

def text(x, y, t, size=20, bold=False, fill='#f1f7ff', anchor='la'):
    text_anchor = {'la': 'start', 'ma': 'middle', 'mm': 'middle', 'ra': 'end'}[anchor]
    baseline = y + size * (0.35 if anchor == 'mm' else 0.9)
    weight = 'bold' if bold else 'normal'
    elements.append(
        f'<text x="{x}" y="{baseline:.2f}" font-family="Helvetica" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{text_anchor}">{escape(t)}</text>'
    )

rect(0, 0, W, H, '#0e1b2c')
palette=['#172c3c','#165564','#176b78','#45f4e5','#d6ff58']
def color(n): return palette[0 if n==0 else 1 if n==1 else 2 if n<=3 else 3 if n<=5 else 4]
def box(x,y,size,n):
    rect(x, y, size, size, color(n), 4)
text(48,26,'Nusuk Challenge',34,True,fill='#45f4e5')
text(48,75,f'Pemenang per negara | {period}',21,fill='#a8bdd2')
X,STEP,SIZE=204,52,36
rendered=[]
for p,title,top in [('umrah','Umrah',132),('zamzam','Zamzam',852)]:
    countries = ranked_countries[p]
    text(48,top,title,28,True,fill='#45f4e5')
    text(W-48,top,f'{totals[p]} pemenang',20,True,fill='#d6ff58',anchor='ra')
    text(48,top+50,'Negara',16,fill='#a8bdd2')
    text(W-48,top+50,'Total',16,fill='#a8bdd2',anchor='ra')
    for d, day in enumerate(dates, 1):
        label = f'{day.day:02}'
        if day.month != dates[0].month and day.day == 1:
            label += f' {MONTHS[day.month - 1][:3]}'
        text(X+(d-1)*STEP+SIZE/2,top+50,label,15 if len(label)>2 else 18,True,anchor='ma')
    for i,c in enumerate(countries):
        y=top+84+i*42
        if c == 'ID':
            rect(38, y - 3, W - 76, 42, '#173d49', 5, ' stroke="#45f4e5" stroke-width="2" data-country="ID"')
        if c in flags:
            flag=flags[c].copy(); flag.thumbnail((43*S,27*S),Image.Resampling.LANCZOS)
            flag_bytes = BytesIO()
            flag.save(flag_bytes, format='PNG')
            uri = base64.b64encode(flag_bytes.getvalue()).decode('ascii')
            elements.append(
                f'<image x="48" y="{y+3}" width="{flag.width/S}" height="{flag.height/S}" '
                f'xlink:href="data:image/png;base64,{uri}" />'
            )
        text(108,y+3,'Unknown' if c=='XX' else c,18 if c=='XX' else 21,True)
        text(W-48,y+3,str(country_totals[p, c]),21,True,anchor='ra')
        for d in day_numbers:
            n=counts[p,c,d];x=X+(d-1)*STEP
            rendered.append({'hadiah':p,'kode_negara':c,'tanggal':dates[d-1].isoformat(),'jumlah':n})
            box(x,y,SIZE,n)
            text(x+SIZE/2,y+SIZE/2,str(n),20 if n else 15,bool(n),'#07111f' if n>=4 else '#f1f7ff' if n else '#a8bdd2','mm')
    y=top+84+len(countries)*42+12
    text(48,y,'Per hari',16,fill='#a8bdd2')
    for d in day_numbers:text(X+(d-1)*STEP+SIZE/2,y,str(sum(counts[p,c,d] for c in countries)),17,True,anchor='ma')
    text(W-48,y,str(totals[p]),17,True,anchor='ra')
elements.append(f'<line x1="48" y1="818" x2="{W-48}" y2="818" stroke="#23485e" />')
text(48,2252,'528 kartu terverifikasi | 1 kartu = 1 pemenang',16,fill='#a8bdd2')
for k,(n,label) in enumerate([(0,'0'),(1,'1'),(2,'2-3'),(4,'4-5'),(6,'6+')]):
    x=510+k*74;box(x,2248,21,n);text(x+27,2250,label,15,fill='#a8bdd2')
text(48,2282,'Sumber: Aplikasi Nusuk',14,fill='#a8bdd2')
stem='Pemenang-Nusuk-01-November-18-Desember-2026-NKL'
slug = stem.lower()
svg = (
    f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
    f'width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
    f'aria-labelledby="{slug}-title {slug}-desc">\n'
    f'<title id="{slug}-title">Pemenang Nusuk Challenge, {period}</title>\n'
    f'<desc id="{slug}-desc">Jumlah pemenang Umrah dan Zamzam per tanggal dan negara, '
    f'diurutkan menurut total dan tanggal kemenangan terakhir. '
    f'Garis teal menandai baris Indonesia di kedua grafik.</desc>\n'
    + '\n'.join(elements) + '\n</svg>'
)
(out / f'{stem}.html').write_text(
    '<!doctype html>\n<html lang="id"><head><meta charset="utf-8">'
    '<meta name="viewport" content="width=device-width, initial-scale=1">'
    '<title>Rekap Pemenang Nusuk Challenge</title>'
    '<style>body{margin:0;background:#0e1b2c}.frame{overflow-x:auto}svg{display:block;'
    f'min-width:{W}px'
    '}</style></head><body><main class="frame">\n'
    f'{svg}\n</main></body></html>\n',
    encoding='utf-8', newline='\n',
)
drawing = svg2rlg(BytesIO(svg.encode('utf-8')))
pdf_path = out / f'{stem}.pdf'
renderPDF.drawToFile(drawing, str(pdf_path), title='Rekap Pemenang Nusuk Challenge')
with fitz.open(pdf_path) as pdf:
    page = pdf[0]
    pixmap = page.get_pixmap(matrix=fitz.Matrix(W*S/page.rect.width, H*S/page.rect.height))
    assert (pixmap.width, pixmap.height) == (W*S, H*S)
    pixmap.set_dpi(200, 200)
    pixmap.save(out / f'{stem}.png')

with (out/'agregat-grafik.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=['hadiah','kode_negara','tanggal','jumlah'],lineterminator='\n');writer.writeheader();writer.writerows(rendered)
validation={'source':source.name,'source_sha256':source_hash,'rows':len(rows),'unique_source_cards':528,'totals':dict(totals),'umrah_country_totals':{code: umrah[code] for code in ranked_countries['umrah']},'daily':{dates[d-1].isoformat():{p:sum(counts[p,c,d] for c in codes) for p in ['umrah','zamzam']} for d in day_numbers},'rendered_cells':len(rendered),'rendered_total':sum(r['jumlah'] for r in rendered),'flag_assets_source':'Prior chart assets retained. The ER, DE, SO, CM, TR, CN, TN, KW, MU and LB flag sources and hashes are recorded in sumber.json. Unknown has no flag.','source_unchanged':source_hash==hashlib.sha256(source.read_bytes()).hexdigest(),'chart':f'{stem}.png','chart_sha256':hashlib.sha256((out/f'{stem}.png').read_bytes()).hexdigest(),'scope':'Baseline audit99 retained; 407 previously appended cards retained. 22 cards for 17 and 18 December verified against 606426.jpg and 606424.jpg.'}
assert validation['rendered_total']==528 and validation['source_unchanged']
validation.update(theme='NKL dark navy, teal and lime',palette=palette,zamzam_country_rows=len(zamzam_codes),zamzam_country_codes=zamzam_codes,footer='Sumber: Aplikasi Nusuk',image_dimensions=[W*S,H*S])
(out/'validasi.json').write_bytes(json.dumps(validation,indent=2).encode('utf-8'))
print(json.dumps(validation,indent=2))
