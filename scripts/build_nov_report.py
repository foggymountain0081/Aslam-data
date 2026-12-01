"""Build the November 2026 executive visit & pipeline report from the Kerala EOD-report PDF.
Usage: python3 build_nov_report.py <kerala.pdf> <out_dir>"""
import sys, re, json, pdfplumber
from collections import OrderedDict

SRC, OUT = sys.argv[1], sys.argv[2]
SEGS = {'Schools':'schools','Colleges':'colleges','B2B':'b2b','Other Institutions':'other','Revisit/ Follow-Up':'revisit'}

# ---------- 1. extract raw daily reports ----------
recs, cur = [], None
for pi, pg in enumerate(pdfplumber.open(SRC).pages, 1):
    for t in pg.extract_tables():
        for r in t:
            r = [(c or '').replace('\n', ' ').strip() for c in r]
            k = r[0]
            if k.startswith('END OF THE DAY'):
                cur = {'page': pi, 'hdr': k}; recs.append(cur); continue
            if cur is None: continue
            if k in SEGS: cur[SEGS[k]] = r[1:]
            elif k.startswith('Market Visits') and re.search(r'\d', k): cur['mv_note'] = k
            for pre, f in (('Name of','name'),('Date','date'),('Area','area'),('Achieved','achieved'),
                           ('Today','today'),('Kilometer','km'),('Expected Business','value')):
                if k.startswith(pre): cur[f] = ' '.join(x for x in r[1:] if x)

def num(s):
    s = (s or '').strip().lower().replace('o', '0') if (s or '').strip().lower() in ('o',) else (s or '')
    d = re.sub(r'[^\d]', '', s.split('km')[0]) if s else ''
    return int(d) if d else None

def canon_name(n):
    n = n.lower()
    for key, full in (('musthafa','Musthafa (Malappuram)'),('aslam','Aslam (Malappuram – Kottakkal/Tirur)'),
                      ('athul','Athul S (Palakkad/Thrissur)'),('stino','Stino Joseph (Kasaragod/Kannur)'),
                      ('arshad','Arshad (Kozhikode)'),('nithin','Nithin Joy (Wayanad)')):
        if key in n: return full
    return n

def canon_date(rec):
    s = rec.get('date') or rec['hdr']
    m = re.search(r'(\d{1,2})\s*(?:th)?\s*[-./ ]\s*(?:11|nov)', s, re.I)
    if m: return f"{int(m.group(1)):02d}-11-2026"
    return None

notes = []
rows = []
for c in recs:
    name = canon_name(c.get('name', ''))
    d = canon_date(c)
    if d is None and 'arshad' in name.lower():
        d = '23-11-2026'
        notes.append('Arshad – one report (Poovattuparamba–Peruvayal) has a blank date; the date 23/11/26 was typed into the '
                     'previous sheet\'s "Market Visits" header and it fills the gap between 20/11 and 24/11, so it is dated 23-11-2026.')
    seg = {s: c.get(s, ['']*6) for s in SEGS.values()}
    def g(s, i): return num(seg[s][i]) if len(seg[s]) > i else None
    km = c.get('km', '')
    row = OrderedDict(
        executive=name, date=d, area=c.get('area', ''), page=c['page'],
        schools=g('schools',0) or 0, colleges=g('colleges',0) or 0, b2b=g('b2b',0) or 0,
        other_inst=g('other',0) or 0, revisits=g('revisit',0) or 0,
        qualified=sum(g(s,2) or 0 for s in ('schools','colleges','b2b','other')),
        leads=sum(g(s,3) or 0 for s in ('schools','colleges','b2b','other')),
        exp_conv=(seg['schools'][4] or seg['other'][4]) if seg['schools'][0] or seg['other'][0] else '',
        close_month=seg['schools'][5] if not re.fullmatch(r'\d+%?', seg['schools'][5] or '') else '',
        achieved_raw=c.get('achieved', ''), pipeline=num(c.get('value', '')) or 0,
        km=num(km) if '%' not in km else None,
        has_visit_table=any(any(v for v in seg[s]) for s in SEGS.values()),
    )
    row['close_month'] = {'NOVEMBE R,':'November','Navamber':'November'}.get(row['close_month'], row['close_month'])
    a = row['achieved_raw'].lower()
    row['achieved'] = None if (not a or a == 'nil' or 'aslam' in name.lower()) else num(a)
    row['other_total'] = row['colleges'] + row['b2b'] + row['other_inst']
    row['institutions'] = row['schools'] + row['other_total']
    rows.append(row)

notes += [
 'Source PDF contains 52 End-of-Day reports covering 16–30 November 2026 (no reports for 1–15 Nov were in the file).',
 '"Other institutions" = Colleges + B2B + Other Institutions columns. Revisits / follow-ups are shown separately and are NOT counted as new institutions.',
 'Pipeline = "Expected Business Value" entered on each daily sheet. Musthafa, Aslam and Arshad left this field blank on every sheet, so they show no pipeline.',
 'Athul S\'s pipeline entries of ₹15,00,000 (16 & 18 Nov) equal his monthly target – please confirm with him whether these are genuine deal values.',
 'Expected closing month is taken from the "Till date expected conversion" column where executives wrote a month/date (Athul, Stino).',
 'Achieved Target: Aslam wrote counts (12, 6) rather than rupees, so his achieved figures are excluded from revenue. Athul wrote "Nil" from 20 Nov. '
 'Arshad\'s 19/11 entry of ₹6,33,550 is far above his usual range – possible typo (₹63,550?) – it is included as written.',
 'Arshad\'s 30/11 (Beypore) sheet has no Market Visits table in the PDF, so no visits are recorded for that day.',
 'Musthafa 28/11: 13 visits were entered on the "Other Institutions" row (no school row); Kilometre field shows "50%" and is ignored.',
 'Nithin Joy\'s "Till date expected conversion" (29→47) is a running count and is not summed.',
]

json.dump({'rows': rows, 'notes': notes}, open(f'{OUT}/nov_data.json', 'w'), indent=1, default=str)

# ---------- 2. summary ----------
summ = OrderedDict()
for r in rows:
    s = summ.setdefault(r['executive'], dict(days=0, schools=0, colleges=0, b2b=0, other_inst=0, other_total=0,
                                             institutions=0, revisits=0, qualified=0, leads=0, achieved=0, pipeline=0, km=0))
    s['days'] += 1
    for k in ('schools','colleges','b2b','other_inst','other_total','institutions','revisits','qualified','leads','pipeline'):
        s[k] += r[k]
    s['achieved'] += r['achieved'] or 0
    s['km'] += r['km'] or 0
tot = {k: sum(s[k] for s in summ.values()) for k in next(iter(summ.values()))}
for e, s in summ.items(): print(e, s)
print('TOTAL', tot)

# ---------- 3. Excel ----------
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
wb = Workbook()
H = PatternFill('solid', fgColor='1F4E78'); HF = Font(bold=True, color='FFFFFF'); B = Font(bold=True)
thin = Side(style='thin', color='BFBFBF'); BR = Border(left=thin, right=thin, top=thin, bottom=thin)
INR = '[$₹-4009] #,##,##0'
def sheet(ws, title, headers, data, money=(), widths=None, total=None):
    ws.title = title
    ws.append(headers)
    for c in ws[1]: c.fill, c.font, c.alignment = H, HF, Alignment(wrap_text=True, vertical='center', horizontal='center')
    for d in data: ws.append(d)
    if total: ws.append(total); [setattr(c, 'font', B) for c in ws[ws.max_row]]
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
        for c in row:
            c.border = BR
            if c.column in money and c.row > 1: c.number_format = INR
    for i, w in enumerate(widths or [], 1): ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'A2'; ws.row_dimensions[1].height = 45

ws = wb.active
hd = ['Executive','Days reported','Schools visited','Colleges','B2B','Other Institutions','Total other institutions',
      'Total institutions covered','Revisits / follow-ups','Qualified visits','Leads to telecaller','Achieved (₹)','Pipeline – Expected Business Value (₹)','KM travelled']
data = [[e, s['days'], s['schools'], s['colleges'], s['b2b'], s['other_inst'], s['other_total'], s['institutions'],
         s['revisits'], s['qualified'], s['leads'], s['achieved'], s['pipeline'], s['km']] for e, s in summ.items()]
n = len(data) + 1
total = ['TOTAL'] + [f'=SUM({get_column_letter(i)}2:{get_column_letter(i)}{n})' for i in range(2, 15)]
sheet(ws, 'Summary', hd, data, money=(12, 13), widths=[38]+[13]*13, total=total)

pipe = [r for r in rows if r['pipeline']]
sheet(wb.create_sheet(), 'Pipeline', ['Executive','Date','Area / Route','Schools visited','Qualified','Expected Business Value (₹)','Expected closing'],
      [[r['executive'], r['date'], r['area'], r['schools'], r['qualified'], r['pipeline'], r['close_month']] for r in pipe],
      money=(6,), widths=[36,12,42,10,10,18,16],
      total=['TOTAL','','','','',f'=SUM(F2:F{len(pipe)+1})',''])

sheet(wb.create_sheet(), 'Daily Detail',
      ['Executive','Date','Area / Route','Schools','Colleges','B2B','Other Inst.','Revisits','Qualified','Leads','Exp. conv. rate',
       'Expected closing','Achieved (as written)','Achieved (₹, used)','Pipeline (₹)','KM','PDF page'],
      [[r['executive'], r['date'], r['area'], r['schools'], r['colleges'], r['b2b'], r['other_inst'], r['revisits'], r['qualified'],
        r['leads'], r['exp_conv'], r['close_month'], r['achieved_raw'], r['achieved'], r['pipeline'] or None, r['km'], r['page']] for r in rows],
      money=(14, 15), widths=[34,12,44,8,8,6,9,8,9,7,10,13,14,13,13,7,8])

nw = wb.create_sheet('Notes'); nw.column_dimensions['A'].width = 140
nw.append(['Notes & data-quality flags']); nw['A1'].font = B
for t in notes: nw.append(['• ' + t]); nw.cell(nw.max_row, 1).alignment = Alignment(wrap_text=True)
wb.save(f'{OUT}/November_2026_Executive_Visit_Pipeline_Report.xlsx')

# ---------- 4. PDF ----------
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import glob
fr = 'Helvetica'; fb = 'Helvetica-Bold'
dj = glob.glob('/usr/share/fonts/**/DejaVuSans.ttf', recursive=True)
if dj:
    pdfmetrics.registerFont(TTFont('DJ', dj[0])); pdfmetrics.registerFont(TTFont('DJB', dj[0].replace('DejaVuSans.ttf','DejaVuSans-Bold.ttf')))
    fr, fb = 'DJ', 'DJB'
ss = getSampleStyleSheet()
P = ParagraphStyle('p', parent=ss['Normal'], fontName=fr, fontSize=9, leading=12)
Ps = ParagraphStyle('ps', parent=P, fontSize=7.5, leading=9)
Hh = ParagraphStyle('h', parent=P, fontName=fb, fontSize=13, leading=16, spaceAfter=6, textColor=colors.HexColor('#1F4E78'))
T = ParagraphStyle('t', parent=P, fontName=fb, fontSize=18, leading=22, alignment=1)
def inr(v):
    if not v: return '–'
    s = str(int(v)); last3, rest = s[-3:], s[:-3]
    rest = re.sub(r'(\d)(?=(\d{2})+$)', r'\1,', rest)
    return '₹' + (rest + ',' + last3 if rest else last3)
def tbl(data, widths, bold_last=False, size=8):
    data = [[Paragraph(f'<font name="{fb}" color="white">{c}</font>', Ps) for c in data[0]]] + data[1:]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [('BACKGROUND',(0,0),(-1,0),colors.HexColor('#1F4E78')),('GRID',(0,0),(-1,-1),0.4,colors.HexColor('#BFBFBF')),
          ('FONTNAME',(0,1),(-1,-1),fr),('FONTSIZE',(0,1),(-1,-1),size),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
          ('ALIGN',(1,1),(-1,-1),'CENTER'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, colors.HexColor('#F2F6FA')])]
    if bold_last: st += [('FONTNAME',(0,-1),(-1,-1),fb),('BACKGROUND',(0,-1),(-1,-1),colors.HexColor('#DDEBF7'))]
    t.setStyle(TableStyle(st)); return t
def foot(cv, doc):
    cv.setFont(fr, 7.5); cv.drawCentredString(doc.pagesize[0]/2, 8*mm, f'Page {doc.page} | November 2026 Executive Visit & Pipeline Report')

doc = SimpleDocTemplate(f'{OUT}/November_2026_Executive_Visit_Pipeline_Report.pdf', pagesize=landscape(A4),
                        leftMargin=12*mm, rightMargin=12*mm, topMargin=12*mm, bottomMargin=14*mm,
                        title='November 2026 Executive Visit & Pipeline Report')
el = [Paragraph('EXECUTIVE VISIT & PIPELINE REPORT – NOVEMBER 2026', T),
      Paragraph('Kerala field team | Compiled from End-of-Day reports dated 16 – 30 November 2026', ParagraphStyle('c', parent=P, alignment=1)),
      Spacer(1, 8)]
k = (f'<b>{tot["schools"]}</b> schools and <b>{tot["other_total"]}</b> other institutions (colleges {tot["colleges"]}, B2B {tot["b2b"]}, '
     f'other {tot["other_inst"]}) were covered by {len(summ)} executives over {tot["days"]} reported field days, plus {tot["revisits"]} revisits/follow-ups. '
     f'{tot["qualified"]} visits were qualified and {tot["leads"]} leads were passed to telecallers. Achieved sales recorded: <b>{inr(tot["achieved"])}</b>. '
     f'Open pipeline (expected business value) for the period: <b>{inr(tot["pipeline"])}</b>.')
el += [Paragraph(k, P), Spacer(1, 8), Paragraph('1. Coverage summary by executive', Hh)]
h = ['Executive','Days','Schools visited','Colleges','B2B','Other Inst.','Total other inst.','Total covered','Revisits','Qualified','Leads','Achieved','Pipeline','KM']
d = [h] + [[Paragraph(e, Ps), s['days'], s['schools'], s['colleges'], s['b2b'], s['other_inst'], s['other_total'], s['institutions'],
            s['revisits'], s['qualified'], s['leads'], inr(s['achieved']), inr(s['pipeline']), s['km'] or '–'] for e, s in summ.items()]
d.append(['TOTAL', tot['days'], tot['schools'], tot['colleges'], tot['b2b'], tot['other_inst'], tot['other_total'], tot['institutions'],
          tot['revisits'], tot['qualified'], tot['leads'], inr(tot['achieved']), inr(tot['pipeline']), tot['km']])
el += [tbl(d, [62*mm]+[13*mm]*10+[22*mm,22*mm,13*mm], bold_last=True), Spacer(1, 10)]

el.append(Paragraph('2. November pipeline (Expected Business Value)', Hh))
d = [['Executive','Date','Area / Route','Schools visited','Qualified','Expected value','Expected closing']]
for r in pipe: d.append([Paragraph(r['executive'], Ps), r['date'], Paragraph(r['area'], Ps), r['schools'], r['qualified'], inr(r['pipeline']), r['close_month'] or '–'])
d.append(['TOTAL','','','','', inr(tot['pipeline']), ''])
el += [tbl(d, [60*mm,22*mm,85*mm,22*mm,20*mm,30*mm,30*mm], bold_last=True), Spacer(1, 4)]
pe = OrderedDict((e, s['pipeline']) for e, s in summ.items())
el.append(Paragraph('Pipeline by executive: ' + '; '.join(f'{e.split(" (")[0]} {inr(v)}' for e, v in pe.items()), Ps))

el += [PageBreak(), Paragraph('3. Day-wise detail', Hh)]
d = [['Executive','Date','Area / Route','Schools','Colleges','B2B','Other','Revisits','Qualified','Leads','Achieved','Pipeline','KM']]
for r in rows:
    d.append([Paragraph(r['executive'].split(' (')[0], Ps), r['date'], Paragraph(r['area'], Ps), r['schools'], r['colleges'] or '', r['b2b'] or '',
              r['other_inst'] or '', r['revisits'] or '', r['qualified'] or '', r['leads'] or '',
              inr(r['achieved']) if r['achieved'] else (r['achieved_raw'] or '–'), inr(r['pipeline']), r['km'] or '–'])
el.append(tbl(d, [30*mm,20*mm,80*mm,14*mm,14*mm,11*mm,12*mm,14*mm,15*mm,12*mm,22*mm,22*mm,12*mm], size=7.5))
el += [Spacer(1, 10), Paragraph('4. Notes & data-quality flags', Hh)] + [Paragraph('• ' + t, P) for t in notes]
doc.build(el, onFirstPage=foot, onLaterPages=foot)
print('done')
