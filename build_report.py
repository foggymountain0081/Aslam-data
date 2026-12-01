from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, KeepTogether, CondPageBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import sys

OUT = sys.argv[1]
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
from reportlab.pdfbase.pdfmetrics import registerFontFamily
registerFontFamily("DV", normal="DV", bold="DVB", italic="DV", boldItalic="DVB")

NAVY = colors.HexColor("#1f3a5f")
BLUE = colors.HexColor("#257de0")
INK = colors.HexColor("#191919")
MUTED = colors.HexColor("#666666")
RULE = colors.HexColor("#d9dee5")
TINT = colors.HexColor("#f2f5f9")
AMBER = colors.HexColor("#b26a00")
GREEN = colors.HexColor("#1e7b34")


def inr(v):
    if v is None:
        return "–"
    v = int(round(v))
    s = str(abs(v))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts) + "," + tail
    return ("-" if v < 0 else "") + "₹" + s


def lakh(v):
    return "₹%.2f L" % (v / 1e5)


def n(v):
    return "–" if v is None else f"{v:,}"


# ---------------------------------------------------------------- data
# keys: name, territory, state, team, sales (Nov sales report), days (EOD reports), schools, colleges,
# b2b, other, revisits, qualified, leads, pipeline, km, eod_ach (Kerala EOD achieved 16-30 Nov),
# exp_conv (TN/KA till-date expected conversions)
E = [
    dict(name="Musthafa", terr="Malappuram (Manjeri / Mongam)", region="Kerala", sales=1660040, days=12,
         schools=115, colleges=0, b2b=0, other=13, revisits=8, qualified=65, leads=43, pipeline=None, km=710,
         eod_ach=945720,
         good=["Highest revenue in the company for November: ₹16.60 L (25.4% of executive revenue).",
               "Steady daily discipline: 12 EOD reports, ~10 schools a day, achieved sales logged every day.",
               "65 qualified visits and 43 leads passed to telecallers – joint-highest lead hand-off in Kerala."],
         focus=["Expected Business Value was left blank on every report – pipeline for December is not visible.",
                "28 Nov: 13 visits logged only as ‘Other Institutions’; KM field showed ‘50%’."]),
    dict(name="Arshad", terr="Kozhikode", region="Kerala", sales=1534590, days=12,
         schools=148, colleges=14, b2b=13, other=1, revisits=14, qualified=None, leads=None, pipeline=None,
         km=None, eod_ach=1537310,
         good=["Second-highest revenue: ₹15.35 L; EOD achieved total (₹15.37 L) reconciles closely with the sales report.",
               "Widest coverage in Kerala: 176 institutions incl. 14 colleges and 13 B2B accounts, plus 14 revisits.",
               "Sales recorded on every one of 12 field days."],
         focus=["Qualified visits, leads, pipeline and KM were not filled in on any report.",
                "19 Nov achieved entry of ₹6,33,550 is far above his usual range – confirm (possible ₹63,550 typo).",
                "30 Nov (Beypore) report has no visit table; 23 Nov report was missing its date."]),
    dict(name="Aslam", terr="Malappuram (Kottakkal / Tirur)", region="Kerala", sales=1046660, days=5,
         schools=31, colleges=0, b2b=0, other=18, revisits=14, qualified=13, leads=10, pipeline=None, km=325,
         eod_ach=None,
         good=["Third-highest revenue: ₹10.47 L (16.0% of executive revenue).",
               "Strong follow-up focus: 14 revisits in 5 field days, joint-highest in Kerala.",
               "Good institutional mix – 18 non-school institutions out of 49 covered."],
         focus=["Only 5 EOD reports were submitted for 16–30 Nov; daily reporting needs to be regular.",
                "‘Achieved’ field was filled with counts (12, 6) instead of rupee values.",
                "Expected Business Value left blank – no pipeline visible."]),
    dict(name="Biju Thomas", terr="Kannur", region="Kerala", sales=776370, days=None,
         schools=None, colleges=None, b2b=None, other=None, revisits=None, qualified=None, leads=None,
         pipeline=None, km=None, eod_ach=None,
         good=["Fourth-highest revenue: ₹7.76 L (11.9% of executive revenue) – the strongest in Kannur."],
         focus=["No End-of-Day reports were found in the November EOD files, so field activity and pipeline cannot be assessed.",
                "Bring onto the standard daily EOD format from December."]),
    dict(name="Jayarajan", terr="Kozhikode", region="Kerala", sales=483520, days=None,
         schools=None, colleges=None, b2b=None, other=None, revisits=None, qualified=None, leads=None,
         pipeline=None, km=None, eod_ach=None,
         good=["Revenue of ₹4.84 L (7.4% of executive revenue)."],
         focus=["No End-of-Day reports were found in the November EOD files – activity and pipeline cannot be assessed.",
                "Bring onto the standard daily EOD format from December."]),
    dict(name="Vethaprabhu R", terr="Erode / Tiruchengode", region="Tamil Nadu", sales=411000, days=13,
         schools=70, colleges=14, b2b=19, other=13, revisits=0, qualified=80, leads=1, pipeline=1080000, km=1245,
         exp_conv=8,
         good=["Only Tamil Nadu executive with meaningful billed revenue: ₹4.11 L.",
               "Balanced coverage – 116 institutions, 40% of them colleges, B2B or companies.",
               "80 qualified visits (51 schools) and ₹10.80 L pipeline."],
         focus=["No revisits recorded – qualified schools need structured follow-up to convert.",
                "Only 1 lead passed to telecallers.",
                "24 Nov report was submitted in three versions; the final one is used."]),
    dict(name="Athul S", terr="Palakkad / Thrissur", region="Kerala", sales=353790, days=8,
         schools=65, colleges=0, b2b=8, other=3, revisits=0, qualified=39, leads=0, pipeline=3200000, km=840,
         eod_ach=106000,
         good=["Largest pipeline in Kerala: ₹32.00 L across 3 reported days.",
               "76 institutions covered with 39 qualified visits (51% qualification rate)."],
         focus=["Two pipeline entries of ₹15,00,000 (16 & 18 Nov) equal his monthly target – confirm they are real deal values.",
                "Achieved recorded as ‘Nil’ from 20 Nov; no leads passed to telecallers; no revisits.",
                "No EOD reports after 25 Nov."]),
    dict(name="Nithin Joy", terr="Wayanad", region="Kerala", sales=151240, days=5,
         schools=41, colleges=2, b2b=0, other=0, revisits=7, qualified=40, leads=0, pipeline=1244300, km=415,
         eod_ach=240610,
         good=["Best qualification rate in the company: 40 of 43 institutions qualified (93%).",
               "₹12.44 L pipeline built in 5 field days with expected value on every report."],
         focus=["EOD achieved (₹2,40,610) is higher than billed revenue in the sales report (₹1,51,240) – reconcile.",
                "Only 5 EOD reports (16–20 Nov); none for the last 10 days of the month.",
                "No leads passed to telecallers."]),
    dict(name="Stino Joseph", terr="Kannur / Kasaragod", region="Kerala", sales=107680, days=10,
         schools=93, colleges=0, b2b=3, other=0, revisits=0, qualified=45, leads=43, pipeline=765000, km=897,
         eod_ach=98000,
         good=["Highly consistent reporting: 10 EOD reports, ~9–11 schools a day.",
               "45 qualified visits and 43 leads to telecallers – joint-highest lead hand-off in Kerala.",
               "₹7.65 L pipeline with expected closing timelines recorded."],
         focus=["Revenue of ₹1.08 L is low relative to activity – focus on converting the 43 leads.",
                "Highest travel in Kerala (897 km) – review route planning."]),
    dict(name="Saravanan S", terr="Salem / Namakkal", region="Tamil Nadu", sales=11880, days=14,
         schools=106, colleges=7, b2b=20, other=1, revisits=8, qualified=84, leads=18, pipeline=2427250, km=1611,
         exp_conv=23,
         good=["Most schools qualified in the company: 75 (84 total qualified).",
               "Second-largest pipeline in TN/KA: ₹24.27 L; 18 leads to telecallers (highest in TN/KA).",
               "Most EOD reports submitted (14)."],
         focus=["Billed revenue only ₹11,880 – pipeline conversion is the priority.",
                "4 early reports were undated; 25 Nov report was submitted twice."]),
    dict(name="A. Vijay", terr="Tiruppur / Avinashi", region="Tamil Nadu", sales=0, days=13,
         schools=107, colleges=13, b2b=8, other=27, revisits=8, qualified=82, leads=5, pipeline=1999560, km=2062,
         exp_conv=33,
         good=["Widest coverage in the company: 155 institutions.",
               "Highest till-date expected conversions (33) and ₹20.00 L pipeline."],
         focus=["No billed revenue in November.",
                "Highest travel (2,062 km).",
                "Monthly target shown as ₹1,50,000 vs ₹15,00,000 for peers; till-date conversions reset to 2 on 30 Nov – correct the template."]),
    dict(name="Vivek", terr="Karur", region="Tamil Nadu", sales=0, days=12,
         schools=60, colleges=5, b2b=0, other=25, revisits=18, qualified=23, leads=0, pipeline=2940000, km=1406,
         exp_conv=13,
         good=["Largest pipeline in TN/KA: ₹29.40 L.",
               "Most revisits / follow-ups in the company (18)."],
         focus=["No billed revenue in November.",
                "₹9,00,000 (30 Nov) and ₹6,00,000 (24 Nov) entries make up half the pipeline – validate them.",
                "Only 23 of 60 schools qualified; no leads passed to telecallers."]),
    dict(name="N Subburaj", terr="Dindigul / Batlagundu", region="Tamil Nadu", sales=0, days=4,
         schools=25, colleges=6, b2b=6, other=2, revisits=11, qualified=9, leads=0, pipeline=200000, km=215,
         exp_conv=12,
         good=["11 revisits in 4 field days – good follow-up intensity."],
         focus=["No billed revenue; only 4 EOD reports (25–30 Nov).",
                "Pipeline is understated – business value on 3 of 4 reports was unreadable in the screenshots.",
                "Conversion rate given as % instead of a count."]),
    dict(name="Mohammed Moin", terr="Mysore", region="Karnataka", sales=None, days=13,
         schools=37, colleges=24, b2b=36, other=0, revisits=1, qualified=30, leads=0, pipeline=1510000, km=838,
         exp_conv=8,
         good=["Strongest college / B2B mix: 60 of 97 institutions covered were colleges or B2B.",
               "₹15.10 L pipeline with expected value on every report."],
         focus=["Not listed in the November sales report – confirm whether Mysore revenue is booked elsewhere.",
                "Only 1 revisit; no leads to telecallers.",
                "3 reports undated; 19 Nov dated ‘2020’."]),
]
DEPT_SALES = 179265
REPORTED_TOTAL = 6715975

for e in E:
    if e["schools"] is not None:
        e["total"] = e["schools"] + e["colleges"] + e["b2b"] + e["other"]
    else:
        e["total"] = None

exec_rev = sum(e["sales"] or 0 for e in E)
grand = exec_rev + DEPT_SALES
for e in E:
    e["share"] = (e["sales"] or 0) / exec_rev * 100
pipe_total = sum(e["pipeline"] or 0 for e in E)
inst_total = sum(e["total"] or 0 for e in E)
days_total = sum(e["days"] or 0 for e in E)
qual_total = sum(e["qualified"] or 0 for e in E)
leads_total = sum(e["leads"] or 0 for e in E)
km_total = sum(e["km"] or 0 for e in E)

ranked = sorted(E, key=lambda e: -(e["sales"] if e["sales"] is not None else -1))
rank = {e["name"]: i + 1 for i, e in enumerate(ranked)}

# ---------------------------------------------------------------- styles
ss = {}
ss["body"] = ParagraphStyle("body", fontName="DV", fontSize=9, leading=13, textColor=INK)
ss["small"] = ParagraphStyle("small", parent=ss["body"], fontSize=7.5, leading=10, textColor=MUTED)
ss["h1"] = ParagraphStyle("h1", fontName="DVB", fontSize=20, leading=24, textColor=NAVY)
ss["h2"] = ParagraphStyle("h2", fontName="DVB", fontSize=13, leading=17, textColor=NAVY, spaceBefore=8, spaceAfter=6)
ss["h3"] = ParagraphStyle("h3", fontName="DVB", fontSize=11, leading=14, textColor=INK)
ss["bullet"] = ParagraphStyle("bullet", parent=ss["body"], leftIndent=10, bulletIndent=0, spaceAfter=2)
ss["cell"] = ParagraphStyle("cell", fontName="DV", fontSize=7.5, leading=9.5, textColor=INK)
ss["cellb"] = ParagraphStyle("cellb", parent=ss["cell"], fontName="DVB")
ss["cellr"] = ParagraphStyle("cellr", parent=ss["cell"], alignment=TA_RIGHT)
ss["kpiv"] = ParagraphStyle("kpiv", fontName="DVB", fontSize=15, leading=18, textColor=NAVY, alignment=TA_LEFT)
ss["kpil"] = ParagraphStyle("kpil", fontName="DV", fontSize=7.5, leading=9.5, textColor=MUTED)
ss["tag"] = ParagraphStyle("tag", fontName="DVB", fontSize=8, leading=10, textColor=GREEN)
ss["tag2"] = ParagraphStyle("tag2", parent=ss["tag"], textColor=AMBER)

W, H = A4
M = 16 * mm
CW = W - 2 * M


def on_page(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, H - 9 * mm, W, 9 * mm, stroke=0, fill=1)
    c.setFillColor(colors.white)
    c.setFont("DVB", 8)
    c.drawString(M, H - 6 * mm, "MARKETING DEPARTMENT  |  EXECUTIVE PERFORMANCE REPORT")
    c.setFont("DV", 8)
    c.drawRightString(W - M, H - 6 * mm, "November 2026")
    c.setStrokeColor(RULE)
    c.line(M, 12 * mm, W - M, 12 * mm)
    c.setFillColor(MUTED)
    c.setFont("DV", 7)
    c.drawString(M, 8 * mm, "Sources: November Sales-Marketing statement; Kerala EOD & Pipeline report (16–30 Nov); Tamil Nadu & Mysore EOD report.")
    c.drawRightString(W - M, 8 * mm, "Page %d" % doc.page)
    c.restoreState()


doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=17 * mm,
                      title="Executive Performance Report – November 2026", author="Marketing Department",
                      subject="Consolidated sales, field coverage and pipeline by executive")
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(M, 17 * mm, CW, H - 33 * mm, id="f", leftPadding=0,
                                                         rightPadding=0, topPadding=0, bottomPadding=0)],
                                   onPage=on_page)])


def P(t, s="body"):
    return Paragraph(t, ss[s])


def kpi_row(items, cols=4):
    cells = [[P(v, "kpiv"), P(l, "kpil")] for v, l in items]
    data = [[Table([[c[0]], [c[1]]], colWidths=[CW / cols - 6]) for c in cells]]
    t = Table(data, colWidths=[CW / cols] * cols)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TINT),
        ("LINEBEFORE", (1, 0), (-1, -1), 3, colors.white),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def bar_chart(rows, title_unit, width=CW, bar_h=12, gap=5, label_w=88, fmt=lakh, color=BLUE):
    vmax = max(v for _, v in rows) or 1
    h = len(rows) * (bar_h + gap) + 8
    d = Drawing(width, h)
    plot_w = width - label_w - 70
    for i, (lab, v) in enumerate(rows):
        y = h - (i + 1) * (bar_h + gap)
        d.add(String(label_w - 6, y + 3, lab, fontName="DV", fontSize=8, fillColor=INK, textAnchor="end"))
        w = plot_w * v / vmax
        if v > 0:
            d.add(Rect(label_w, y, max(w, 1.5), bar_h, fillColor=color, strokeColor=None, rx=2, ry=2))
        d.add(String(label_w + w + 5, y + 3, fmt(v) if v > 0 else "Nil", fontName="DV", fontSize=7.5,
                     fillColor=MUTED if v == 0 else INK))
    d.add(Line(label_w, 2, label_w, h - 2, strokeColor=RULE, strokeWidth=0.8))
    return d


def std_table(data, widths, header_rows=1, total_row=False, zebra=True):
    t = Table(data, colWidths=widths, repeatRows=header_rows)
    st = [
        ("FONT", (0, 0), (-1, -1), "DV", 7.5),
        ("BACKGROUND", (0, 0), (-1, header_rows - 1), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, header_rows - 1), colors.white),
        ("FONT", (0, 0), (-1, header_rows - 1), "DVB", 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("LINEBELOW", (0, header_rows), (-1, -1), 0.4, RULE),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    if zebra:
        for r in range(header_rows, len(data) - (1 if total_row else 0)):
            if (r - header_rows) % 2 == 1:
                st.append(("BACKGROUND", (0, r), (-1, r), TINT))
    if total_row:
        st += [("FONT", (0, -1), (-1, -1), "DVB", 7.5), ("LINEABOVE", (0, -1), (-1, -1), 1, NAVY)]
    t.setStyle(TableStyle(st))
    return t


story = []

# ---------------------------------------------------------------- page 1: summary
story += [Spacer(1, 6), P("Executive Performance Report", "h1"),
          P("November 2026  ·  Kerala, Tamil Nadu &amp; Karnataka field sales teams  ·  Prepared for the Marketing Department", "small"),
          Spacer(1, 12)]
story.append(kpi_row([
    (lakh(grand), "Total November revenue<br/>(15 executives + department)"),
    (lakh(pipe_total), "Open pipeline (expected<br/>business value)"),
    (f"{inst_total:,}", "Institutions covered<br/>(schools, colleges, B2B, other)"),
    (f"{days_total}", "Field days reported<br/>(End-of-Day reports)"),
]))
story.append(Spacer(1, 4))
story.append(kpi_row([
    (f"{qual_total:,}", "Qualified visits"),
    (f"{leads_total}", "Leads passed to telecallers"),
    (f"{km_total:,} km", "Distance travelled<br/>(where reported)"),
    ("4 of 14", "Executives with<br/>zero / no billed revenue"),
]))

kerala_rev = sum(e["sales"] or 0 for e in E if e["region"] == "Kerala")
tn_rev = sum(e["sales"] or 0 for e in E if e["region"] == "Tamil Nadu")
kerala_pipe = sum(e["pipeline"] or 0 for e in E if e["region"] == "Kerala")
tnk_pipe = sum(e["pipeline"] or 0 for e in E if e["region"] != "Kerala")
top3 = ranked[:3]
top3_share = sum(e["share"] for e in top3)

story += [Spacer(1, 6), P("Key findings", "h2")]
findings = [
    f"<b>Revenue is concentrated in Kerala.</b> Kerala executives billed {lakh(kerala_rev)} "
    f"({kerala_rev / exec_rev * 100:.1f}% of executive revenue); Tamil Nadu billed {lakh(tn_rev)} and "
    f"Mysore has no entry in the sales statement.",
    f"<b>Three executives deliver {top3_share:.0f}% of executive revenue</b> – Musthafa ({lakh(1660040)}), "
    f"Arshad ({lakh(1534590)}) and Aslam ({lakh(1046660)}).",
    f"<b>Tamil Nadu &amp; Mysore hold the pipeline, not the revenue.</b> They carry {lakh(tnk_pipe)} of open "
    f"pipeline ({tnk_pipe / pipe_total * 100:.0f}% of the total) but billed only {lakh(tn_rev)}. "
    f"Vijay, Vivek and Subburaj billed nothing in November.",
    "<b>Kerala's pipeline is under-reported.</b> The three top earners (Musthafa, Arshad, Aslam) left Expected "
    f"Business Value blank on every report, so Kerala's visible pipeline ({lakh(kerala_pipe)}) comes only from "
    "Athul, Nithin and Stino.",
    "<b>Reporting gaps.</b> Biju Thomas and Jayarajan (₹12.60 L combined) submitted no EOD reports in the files "
    "received; Aslam, Nithin and Subburaj reported 5 days or fewer.",
    f"<b>Sales statement total needs a check.</b> Line items add up to {inr(grand)}, while the statement shows "
    f"{inr(REPORTED_TOTAL)} (difference {inr(grand - REPORTED_TOTAL)}).",
]
for f in findings:
    story.append(Paragraph(f, ss["bullet"], bulletText="•"))

# ---------------------------------------------------------------- page 2: revenue ranking + scorecard
story += [PageBreak(), P("1. November revenue by executive", "h2"),
          P("Billed revenue from the November Sales-Marketing statement, ranked. Department revenue "
            f"({inr(DEPT_SALES)}) is excluded from the ranking.", "small"), Spacer(1, 6)]
rows = [(e["name"], e["sales"] or 0) for e in ranked]
story.append(bar_chart(rows, "₹"))
story.append(P("Mohammed Moin (Mysore) does not appear in the sales statement and is shown as Nil.", "small"))

story += [Spacer(1, 8), P("2. Consolidated executive scorecard", "h2")]
hdr = ["#", "Executive", "Territory", "Revenue", "Share", "Field\ndays", "Instit.\ncovered", "Re-\nvisits",
       "Quali-\nfied", "Leads", "Pipeline", "KM"]
data = [hdr]
for e in ranked:
    data.append([str(rank[e["name"]]), P(f"<b>{e['name']}</b>", "cell"), P(e["terr"], "cell"),
                 inr(e["sales"]) if e["sales"] is not None else "Not listed",
                 f"{e['share']:.1f}%", n(e["days"]), n(e["total"]), n(e["revisits"]), n(e["qualified"]),
                 n(e["leads"]), inr(e["pipeline"]), n(e["km"])])
data.append(["", "Marketing Dept.", "", inr(DEPT_SALES), "", "", "", "", "", "", "", ""])
data.append(["", "TOTAL", "", inr(grand), "100%", str(days_total), f"{inst_total:,}",
             str(sum(e["revisits"] or 0 for e in E)), f"{qual_total}", str(leads_total), inr(pipe_total),
             f"{km_total:,}"])
widths = [14, 66, 80, 56, 30, 26, 34, 26, 30, 28, 66, 36]
scale = CW / sum(widths)
sc = std_table(data, [w * scale for w in widths], total_row=True)
sc.setStyle(TableStyle([("ALIGN", (1, 0), (2, -1), "LEFT")]))
story.append(sc)
story.append(Spacer(1, 3))
story.append(P("Share = share of executive revenue (excl. department). Kerala activity covers EOD reports of 16–30 Nov; "
               "TN/KA covers 18–30 Nov plus some undated early reports. ‘–’ = not reported. Arshad did not fill in "
               "qualified visits, leads, pipeline or KM.", "small"))

# ---------------------------------------------------------------- page 3: regional + pipeline
story += [PageBreak(), P("3. Regional summary", "h2")]
regions = [("Kerala", "Kozhikode, Malappuram, Palakkad, Kannur, Wayanad"),
           ("Tamil Nadu", "Salem, Erode, Tiruppur, Karur, Dindigul"),
           ("Karnataka", "Mysore")]
rd = [["Region", "Districts", "Execs", "Revenue", "Pipeline", "Instit.\ncovered", "Qualified", "Leads"]]
for r, dist in regions:
    xs = [e for e in E if e["region"] == r]
    rd.append([r, P(dist, "cell"), str(len(xs)), inr(sum(e["sales"] or 0 for e in xs)),
               inr(sum(e["pipeline"] or 0 for e in xs)), n(sum(e["total"] or 0 for e in xs)),
               n(sum(e["qualified"] or 0 for e in xs)), n(sum(e["leads"] or 0 for e in xs))])
rd.append(["Department", "Marketing Department", "–", inr(DEPT_SALES), "–", "–", "–", "–"])
rd.append(["TOTAL", "", "14", inr(grand), inr(pipe_total), f"{inst_total:,}", str(qual_total), str(leads_total)])
w2 = [58, 160, 30, 62, 62, 44, 44, 36]
rt = std_table(rd, [w * CW / sum(w2) for w in w2], total_row=True)
rt.setStyle(TableStyle([("ALIGN", (1, 0), (1, -1), "LEFT")]))
story.append(rt)

story += [Spacer(1, 10), P("4. Open pipeline by executive", "h2"),
          P("Sum of ‘Expected Business Value’ from daily EOD reports. Executives who left the field blank "
            "(Musthafa, Arshad, Aslam) or did not submit EODs (Biju Thomas, Jayarajan) are not shown.", "small"),
          Spacer(1, 6)]
prow = sorted([(e["name"], e["pipeline"]) for e in E if e["pipeline"]], key=lambda x: -x[1])
story.append(bar_chart(prow, "₹"))

story += [Spacer(1, 8), P("5. Coverage mix by executive", "h2")]
cd = [["Executive", "Schools", "Colleges", "B2B", "Other", "Total", "Non-school\nshare", "Qualification\nrate"]]
for e in sorted([e for e in E if e["total"]], key=lambda e: -e["total"]):
    ns = (e["total"] - e["schools"]) / e["total"] * 100
    qr = f"{e['qualified'] / e['total'] * 100:.0f}%" if e["qualified"] is not None else "–"
    cd.append([e["name"], str(e["schools"]), str(e["colleges"]), str(e["b2b"]), str(e["other"]), str(e["total"]),
               f"{ns:.0f}%", qr])
w3 = [90, 45, 45, 40, 40, 40, 55, 60]
story.append(std_table(cd, [w * CW / sum(w3) for w in w3]))
story.append(P("Qualification rate = qualified visits ÷ institutions covered.", "small"))

# ---------------------------------------------------------------- individual profiles
story += [PageBreak(), P("6. Individual executive reports", "h2"),
          P("One consolidated profile per executive, combining billed revenue with field activity and pipeline "
            "from End-of-Day reports. Ordered by November revenue.", "small"), Spacer(1, 6)]


def profile(e):
    head = Table([[P(f"<font color='#ffffff'><b>{rank[e['name']]}. {e['name']}</b></font>", "h3"),
                   P(f"<font color='#ffffff'>{e['terr']}  ·  {e['region']}</font>", "cellr")]],
                 colWidths=[CW * 0.5, CW * 0.5])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                              ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    rev = inr(e["sales"]) if e["sales"] is not None else "Not listed"
    share = f"{e['share']:.1f}% of exec revenue" if e["sales"] else ("no billed revenue" if e["sales"] == 0 else "not in sales statement")
    qr = f"{e['qualified'] / e['total'] * 100:.0f}%" if (e["qualified"] is not None and e["total"]) else "–"
    k1 = [(rev, f"November revenue · {share}"),
          (inr(e["pipeline"]) if e["pipeline"] else "–", "Open pipeline"),
          (n(e["total"]), "Institutions covered"),
          (n(e["days"]), "EOD field days")]
    # detail row
    if e["total"] is not None:
        det = [["Schools", "Colleges", "B2B", "Other inst.", "Revisits", "Qualified", "Qual. rate",
                "Leads", "KM",
                "EOD achieved" if e["region"] == "Kerala" else "Exp. conv."],
               [n(e["schools"]), n(e["colleges"]), n(e["b2b"]), n(e["other"]), n(e["revisits"]),
                n(e["qualified"]), qr, n(e["leads"]), n(e["km"]),
                inr(e.get("eod_ach")) if e["region"] == "Kerala" else n(e.get("exp_conv"))]]
        dt = Table(det, colWidths=[CW / 10] * 10)
        dt.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), "DV", 6.8), ("TEXTCOLOR", (0, 0), (-1, 0), MUTED),
                                ("FONT", (0, 1), (-1, 1), "DVB", 8.5), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                ("LINEBELOW", (0, 1), (-1, 1), 0.4, RULE),
                                ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    else:
        dt = P("<i>No End-of-Day field reports received – activity metrics not available.</i>", "small")
    good = [Paragraph(x, ss["bullet"], bulletText="•") for x in e["good"]]
    focus = [Paragraph(x, ss["bullet"], bulletText="•") for x in e["focus"]]
    two = Table([[[P("STRENGTHS", "tag")] + good, [P("FOCUS AREAS / DATA FLAGS", "tag2")] + focus]],
                colWidths=[CW / 2, CW / 2])
    two.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 2),
                             ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 4)]))
    return KeepTogether([head, Spacer(1, 4), kpi_row(k1), Spacer(1, 4), dt, Spacer(1, 2), two, Spacer(1, 12)])


for e in ranked:
    story.append(profile(e))

# ---------------------------------------------------------------- recommendations & notes
story += [CondPageBreak(120 * mm), P("7. Recommendations for the Marketing Department", "h2")]
recs = [
    "<b>Convert the TN &amp; Mysore pipeline.</b> ₹1.02 Cr of expected business sits with six executives who billed "
    "₹4.23 L. Run a December closing drive on the qualified schools of Saravanan (75), Vijay (65) and Vethaprabhu (51), "
    "with telecaller and senior-manager support.",
    "<b>Make Expected Business Value mandatory.</b> Musthafa, Arshad and Aslam generate 65% of executive revenue but "
    "report no pipeline – the December forecast is blind for Kozhikode and Malappuram.",
    "<b>Enforce daily EOD submission.</b> Bring Biju Thomas and Jayarajan onto the EOD format; Aslam, Nithin and "
    "Subburaj to report every field day.",
    "<b>Use telecallers consistently.</b> Only Musthafa, Stino, Aslam and Saravanan passed leads on; Athul, Nithin, "
    "Vivek, Moin and Subburaj passed none despite qualified visits.",
    "<b>Validate outsized entries before forecasting.</b> Athul's two ₹15 L entries, Vivek's ₹9 L and ₹6 L entries, "
    "and Arshad's ₹6.34 L achieved figure on 19 Nov.",
    "<b>Standardise the EOD template.</b> Fixed date field, rupee-only ‘Achieved’ column, conversion as a count, and "
    "one monthly target format across all executives.",
    "<b>Review travel efficiency.</b> Vijay (2,062 km) and Saravanan (1,611 km) travelled the most; cluster routes "
    "around qualified schools to cut km per closed deal.",
]
for r in recs:
    story.append(Paragraph(r, ss["bullet"], bulletText="•"))

story += [Spacer(1, 6), P("8. Data sources &amp; notes", "h2")]
notes = [
    "<b>Revenue</b> is from the ‘November Month Sales-Marketing’ statement (full month). "
    f"Its line items total {inr(grand)}; the statement's printed total is {inr(REPORTED_TOTAL)}.",
    "<b>Kerala activity</b> is from the Kerala EOD &amp; Pipeline report: 52 EOD reports dated 16–30 Nov. No 1–15 Nov "
    "reports were included, so activity figures cover the second half of the month only. ‘EOD achieved’ is the "
    "sales executives logged on those reports.",
    "<b>Tamil Nadu &amp; Mysore activity</b> is from the Field Executive Coverage &amp; Pipeline report: 69 EOD reports "
    "(18–30 Nov plus some undated early reports), de-duplicated. Subburaj's pipeline is understated (3 values unreadable).",
    "<b>Institutions covered</b> = schools + colleges + B2B + other institutions. Revisits are counted separately.",
    "<b>Pipeline</b> = sum of daily ‘Expected Business Value’. It is an executive estimate, not a confirmed order book.",
    "Executives in the sales statement without EOD data: Biju Thomas, Jayarajan. Executive with EOD data but no sales "
    "entry: Mohammed Moin.",
]
for x in notes:
    story.append(Paragraph(x, ss["bullet"], bulletText="•"))

doc.build(story)
print("ok", exec_rev, grand, pipe_total, inst_total, days_total, qual_total, leads_total, km_total, top3_share)
