"""
Builds the speaker script (Word) from viva_content.py, the same text as the slides' speaker notes.
    python3 make_script.py      -> ../Sagewood_Speaker_Script.docx
"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor, Cm

from viva_content import SLIDES, SECTIONS, HANDOFFS, DEMO, TEAM

OUT = "../Sagewood_Speaker_Script.docx"
SAGE, SAGE9, INK, MUTED, MIST = "5E7261", "26302A", "1F2A22", "6B766E", "D9E1D9"
WPM = 140

doc = Document()
sec = doc.sections[0]
sec.left_margin = sec.right_margin = Cm(2.2)
sec.top_margin = sec.bottom_margin = Cm(2.0)
base = doc.styles["Normal"]
base.font.name = "Calibri"
base.font.size = Pt(11.5)
base.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")


def color(run, hexcode):
    run.font.color.rgb = RGBColor.from_string(hexcode)


def para(text="", size=11.5, bold=False, col=INK, italic=False, after=6, before=0, align=None, font=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(before)
    if align:
        p.alignment = align
    if text:
        r = p.add_run(text)
        r.font.size, r.bold, r.italic = Pt(size), bold, italic
        if font:
            r.font.name = font
        color(r, col)
    return p


def shade(cell, hexcode):
    tcPr = cell._element.get_or_add_tcPr()
    sh = OxmlElement("w:shd")
    sh.set(qn("w:val"), "clear")
    sh.set(qn("w:color"), "auto")
    sh.set(qn("w:fill"), hexcode)
    tcPr.append(sh)


def table(rows, widths, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.style = "Table Grid"
    t.autofit = False
    for c, wd in enumerate(widths):
        t.columns[c].width = Cm(wd)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.width = Cm(widths[c])
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            run.font.size = Pt(10.5)
            run.bold = header and r == 0 or (c == 0 and r > 0 and len(row) > 2)
            if header and r == 0:
                shade(cell, SAGE)
                color(run, "FFFFFF")
            elif r == len(rows) - 1 and str(row[1]).upper() == "TOTAL":
                shade(cell, MIST)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


def words(text):
    return len(text.split())


def mmss(n_words):
    sec = round(n_words / WPM * 60)
    return f"{sec // 60}:{sec % 60:02d}"


# ---------------------------------------------------------------- title block
para("Sagewood: Hotel Room Booking System", 24, True, SAGE9, after=2)
para("Final viva: presentation script", 15, False, SAGE, after=10)
para("   ·   ".join(TEAM), 12, True, INK, after=2)
total_words = sum(words(s[3]) for s in SLIDES) + sum(words(h) for h in HANDOFFS.values())
para(f"{len(SLIDES)} slides   ·   about {mmss(total_words)} at {WPM} words a minute   ·   Order: Atharv → Arshpreet → Manan "
     "(the same order and topics as the first viva)", 11, False, MUTED, after=14)

# ---------------------------------------------------------------- timing
para("TIMING AT A GLANCE", 12, True, SAGE, after=4)
rows = [["Presenter", "Section", "Slides", "Words", "Time"]]
for name, title, (a, b) in SECTIONS:
    w = sum(words(s[3]) for s in SLIDES if a <= s[0] <= b) + sum(words(h) for k, h in HANDOFFS.items() if a <= k <= b)
    rows.append([name, title, f"{a}–{b}", w, mmss(w)])
rows.append(["", "TOTAL", f"1–{len(SLIDES)}", total_words, mmss(total_words)])
table(rows, [3.0, 6.0, 2.0, 2.0, 2.0])

# ---------------------------------------------------------------- delivery notes
para("DELIVERY NOTES", 12, True, SAGE, after=4)
for note in ["Say each line in your own words if you like; the slide shows the facts, you give the reason.",
             "Point at the slide instead of reading it. Every slide has one main idea, in its title.",
             "Words to say clearly: Servlet, ArrayList, HashSet, TreeMap, EnumMap, PreparedStatement, FOR UPDATE, BookingException.",
             "Keep each handoff to one sentence. The next speaker clicks to their first slide.",
             "The speaker notes in the PowerPoint hold exactly these lines (Presenter view shows them)."]:
    p = para(after=3)
    r = p.add_run("•  " + note)
    r.font.size = Pt(11)

# ---------------------------------------------------------------- the script
for name, title, (a, b) in SECTIONS:
    w = sum(words(s[3]) for s in SLIDES if a <= s[0] <= b) + sum(words(h) for k, h in HANDOFFS.items() if a <= k <= b)
    para(f"{name.upper()} SPEAKS", 10, True, MUTED, before=14, after=0)
    p = para(after=8)
    r = p.add_run(f"{name.upper()}: {title}")
    r.bold, r.font.size = True, Pt(16)
    color(r, SAGE9)
    r = p.add_run(f"     Slides {a}–{b}  ·  ~{mmss(w)}")
    r.font.size = Pt(11)
    color(r, MUTED)
    for n, speaker, stitle, line in SLIDES:
        if a <= n <= b:
            para(f"▸ Slide {n}: {stitle}", 11.5, True, SAGE, after=2, before=4)
            para(line, 12, after=6)
            if n in HANDOFFS:
                para("[ hand over ]", 10, False, MUTED, italic=True, after=0)
                para(HANDOFFS[n], 12, False, INK, italic=True, after=6)

# ---------------------------------------------------------------- handoffs
para("SPEAKER HANDOFFS (ONE LINE EACH)", 12, True, SAGE, before=12, after=4)
(h1, h2) = sorted(HANDOFFS)
para(f"Atharv → Arshpreet:  “{HANDOFFS[h1]}”", 11.5, after=3)
para(f"Arshpreet → Manan:  “{HANDOFFS[h2]}”", 11.5, after=10)

# ---------------------------------------------------------------- questions to own
para("QUESTIONS EACH OF YOU SHOULD BE READY FOR", 12, True, SAGE, before=6, after=4)
own = [("Atharv", ["Why Servlets and not Spring? (The brief asks for Servlets + JDBC; no framework is needed.)",
                   "What does Tomcat do? (It runs our servlets: it turns each HTTP request into a doGet/doPost call.)",
                   "What is a JSP? (An HTML page with JSTL tags; the servlet forwards objects to it.)"]),
       ("Arshpreet", ["Why a BaseServlet? (Shared helpers in one parent class: inheritance instead of copy-paste.)",
                      "Why enums? (A fixed set of values with their own fields and methods; typos become compile errors.)",
                      "ArrayList or HashSet? (A list keeps order for showing rooms; a set answers contains() at once.)",
                      "TreeMap, EnumMap or HashMap? (Sorted keys, enum order, or no order but fastest lookup.)",
                      "Why check input twice? (The browser check is quick, but anyone can skip it; Java's check can't be skipped.)"]),
       ("Manan", ["What is a PreparedStatement for? (Placeholders: faster, and typed text can't change the SQL.)",
                  "Why SELECT ... FOR UPDATE? (It locks the room's row, so two bookings can't both pass the check.)",
                  "Checked vs unchecked exception? (BookingException extends Exception, so the compiler makes callers catch it.)",
                  "Why copy price_per_night into bookings? (So changing a room's price never changes an old bill.)"])]
for name, qs in own:
    para(name, 11.5, True, INK, after=2, before=4)
    for q in qs:
        p = para(after=2)
        r = p.add_run("•  " + q)
        r.font.size = Pt(10.5)

# ---------------------------------------------------------------- demo
para("IF SIR ASKS FOR A LIVE DEMO (ABOUT 3 MINUTES)", 12, True, SAGE, before=12, after=4)
para("Before the viva: reset the demo data (run database/01 and 02 in MySQL Workbench), start the site, "
     "and open database/04_viva_queries.sql in Workbench. Demo logins are in README.md (Demo accounts).",
     10.5, False, MUTED, after=6)
table([["Do this", "What it shows"]] + [[a, b] for a, b in DEMO], [5.2, 10.8])

# ---------------------------------------------------------------- length
para("LENGTH CHECK", 12, True, SAGE, before=8, after=4)
para(f"Word count: {total_words} words. Speaking time: about {mmss(total_words)} at {WPM} words a minute, "
     "plus a few seconds for each handoff and slide change.", 11, after=4)

doc.save(OUT)
print("saved", OUT, total_words, "words")
