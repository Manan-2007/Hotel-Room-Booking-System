#!/usr/bin/env python3
"""Builds the 5-minute presentation script (.docx) and copies each slide's lines
into the PPT's speaker notes. Run from this folder:  python3 make_script.py"""
import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pptx import Presentation

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.join(HERE, "..", "Hotel_Room_Booking_System_Presentation.pptx")
OUT = os.path.join(HERE, "..", "Hotel_Presentation_Script.docx")

INK = RGBColor(0x22, 0x25, 0x2B)
TEAL = RGBColor(0x2C, 0x50, 0x4E)
BRASS = RGBColor(0x8A, 0x6A, 0x38)
GREY = RGBColor(0x60, 0x67, 0x72)
WPM = 140

# (speaker, section title, slides label, [(slide no, slide title, words to say)], handoff line or None)
SECTIONS = [
    ("Atharv", "Opening and the project", "Slides 1–4", [
        (1, "Title",
         "Good morning, everyone. We're Atharv, Manan and Arshpreet, and this is our Hotel Room Booking System — a "
         "Java program that runs completely in the terminal."),
        (2, "The problem",
         "Many small hotels still manage bookings with a register and a calculator. That leads to double bookings, "
         "wrong bills, lost records, and no quick way to see the earnings."),
        (3, "The solution",
         "Our program solves all four. From one menu you can check free rooms for any dates, book, cancel, print the "
         "bill, list bookings and see a report — and every change is saved automatically."),
        (4, "Ten files, one folder",
         "It's ten Java files in one folder, using only core Java — no libraries, no database. Each file has one job: "
         "Hotel holds the rules, FileManager handles the file, and Display draws the screens."),
    ], "Now Manan will show how these classes work together."),
    ("Manan", "Design and OOP", "Slides 5–8", [
        (5, "How the classes work together",
         "Main only reads input and calls Hotel. Hotel is the heart — it keeps the rooms in an ArrayList, the bookings "
         "in a HashMap, and checks every rule. If a rule is broken, it throws a BookingException, and Main catches it "
         "and shows the reason."),
        (6, "One booking, step by step",
         "A booking goes through six steps, from dates to the bill. At each step the terminal shows what it's "
         "checking, then OK or FAIL — and wrong input is simply asked again."),
        (7, "Classes, objects and encapsulation",
         "Every class follows encapsulation. In Customer, the fields are private and final, the constructor sets them "
         "once, and getters let others read them. The bill even hides the ID proof except the last four characters."),
        (8, "Enum",
         "Room types are an enum — Single, Double, Deluxe and Suite — each carrying its own price. A spelling mistake "
         "becomes a compile error, and all prices live in one place."),
    ], "Now Arshpreet will explain how the data is stored and how the rules work."),
    ("Arshpreet", "Data, rules and closing", "Slides 9–14", [
        (9, "ArrayList and HashMap",
         "Rooms are in an ArrayList because we show them in order. Bookings are in a HashMap with the booking ID as "
         "the key, so we find any booking directly, without a loop. A Comparator sorts them by date."),
        (10, "The rule that stops double bookings",
         "Our most important rule: two stays clash when each one starts before the other ends. So a guest can check in "
         "the day the last one leaves, but not earlier — and cancelled bookings never block a room."),
        (11, "The bill",
         "The bill counts nights with ChronoUnit, multiplies by the price, and adds GST — five percent up to "
         "seventy-five hundred rupees a night, eighteen percent above. Two nights in our suite is twenty-one thousand "
         "two hundred and forty rupees."),
        (12, "BookingException",
         "BookingException is our own exception, extending Exception. It's checked, so Java forces us to catch it — a "
         "wrong date or a taken room shows a clear message instead of a crash."),
        (13, "bookings.txt",
         "Bookings are saved in bookings.txt, one line each, fields separated by a pipe. We write with "
         "try-with-resources so the file always closes, and on start we read it back — a broken line is just skipped."),
        (14, "Thank you",
         "In all, the project uses fifteen Java topics, each where it fits, and we kept it simple so each of us can "
         "explain every line. Thank you — we're happy to take questions or show a live demo."),
    ], None),
]

DEMO = [
    ("Open a terminal in the project folder", "cd Hotel-Room-Booking-System"),
    ("Compile and start", "javac *.java   then   java Main"),
    ("[1] View all rooms", "Shows 10 rooms, their price, GST rate and tonight's status."),
    ("[3] Book a room", "Use tomorrow's date. Pick 401 (Suite) so the bill shows 18% GST. Type a wrong phone number "
                         "once to show the [ FAIL ] message and the retry."),
    ("[2] Same dates again", "Room 401 is now missing from the free list — no double booking."),
    ("[7] Reports", "Revenue goes up by the new bill total."),
    ("[4] Cancel it", "Confirm with y; the room is free again."),
    ("[0] Exit, then show the file", "cat bookings.txt  (Windows: type bookings.txt) — the booking is saved, marked true for cancelled."),
]


# ---------------- docx helpers (same look as the Synora script) ----------------
doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(11.5); st.font.color.rgb = INK
st.paragraph_format.space_after = Pt(6); st.paragraph_format.line_spacing = 1.12
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Inches(0.9)
    sec.top_margin = sec.bottom_margin = Inches(0.8)


def shade(cell, hexv):
    tc = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:fill"), hexv)
    tc.append(sh)


def kicker(text, color=BRASS):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text.upper()); r.bold = True; r.font.size = Pt(9.5); r.font.color.rgb = color
    sp = OxmlElement("w:spacing"); sp.set(qn("w:val"), "36"); r._r.get_or_add_rPr().append(sp)


def heading(text, sub):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = INK
    p.add_run("    ")
    s = p.add_run(sub); s.italic = True; s.font.size = Pt(11); s.font.color.rgb = BRASS


def cue(text):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run("▸ " + text); r.bold = True; r.font.size = Pt(10.5); r.font.color.rgb = TEAL


def say(text):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.22); p.paragraph_format.space_after = Pt(4)
    p.add_run(text)


def action(text):
    p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.22); p.paragraph_format.space_after = Pt(6)
    r = p.add_run("[ " + text + " ]"); r.italic = True; r.font.size = Pt(10); r.font.color.rgb = GREY


def rule():
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(6); p.paragraph_format.space_after = Pt(6)
    pb = OxmlElement("w:pBdr"); bo = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "D9DDE0")):
        bo.set(qn(k), v)
    pb.append(bo); p._p.get_or_add_pPr().append(pb)


def table(rows, widths, total_row=True, first_bold=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.alignment = WD_TABLE_ALIGNMENT.LEFT
    t.autofit = False
    for ci, wd in enumerate(widths):
        t.columns[ci].width = wd
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            c = t.cell(ri, ci); c.width = widths[ci]; c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(2); p.paragraph_format.space_before = Pt(2)
            run = p.add_run(val); run.font.size = Pt(10.5)
            if ri == 0:
                run.bold = True; run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF); shade(c, "22252B")
            elif total_row and ri == len(rows) - 1:
                run.bold = True; shade(c, "EBEDEF")
            else:
                if ci == 0 and first_bold:
                    run.bold = True; run.font.color.rgb = TEAL
                if ci == len(row) - 1 and total_row:
                    run.bold = True; run.font.color.rgb = BRASS
                shade(c, "FFFFFF" if ri % 2 else "F6F7F8")
    return t


def words(t): return len(t.split())


def mmss(sec):
    sec = int(round(sec)); return f"{sec // 60}:{sec % 60:02d}"


# ---------------- title + timing ----------------
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
r = p.add_run("Hotel Room Booking System — Presentation Script"); r.bold = True; r.font.size = Pt(21)
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(2)
r = p.add_run("Atharv Bains   ·   Manan Kochhar   ·   Arshpreet Kaur"); r.bold = True; r.font.size = Pt(12); r.font.color.rgb = TEAL
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(8)
r = p.add_run("Target: 3–4 minutes   ·   Order: Atharv → Manan → Arshpreet")
r.italic = True; r.font.size = Pt(10.5); r.font.color.rgb = GREY

kicker("Timing at a glance")
rows = [("Presenter", "Section", "Slides", "Words", "Target")]
total_w = 0
for spk, title, label, lines, hand in SECTIONS:
    w = sum(words(t) for _, _, t in lines) + (words(hand) if hand else 0)
    total_w += w
    rows.append((spk, title, label.replace("Slides ", ""), str(w), mmss(w / WPM * 60)))
rows.append(("", "TOTAL", "1–14", str(total_w), "~" + mmss(total_w / WPM * 60 + 10)))
table(rows, [Inches(1.2), Inches(3.0), Inches(0.8), Inches(0.8), Inches(0.9)])

doc.add_paragraph().paragraph_format.space_after = Pt(2)
kicker("Delivery notes", color=TEAL)
for n in ["Explain each idea and how we used it, then move on. Point at the slide instead of reading it.",
          "Code words to say clearly: ArrayList, HashMap, BookingException, try-with-resources, lambda.",
          "Keep each handoff to one sentence. The next speaker clicks to their first slide.",
          "If you blank on a line, say what the slide shows in your own words — every slide has one main idea."]:
    say("•  " + n)

# ---------------- the script ----------------
for idx, (spk, title, label, lines, hand) in enumerate(SECTIONS):
    rule()
    kicker(spk + " speaks", color=TEAL)
    w = sum(words(t) for _, _, t in lines) + (words(hand) if hand else 0)
    heading(f"{spk.upper()} — {title}", f"{label} · ~{mmss(w / WPM * 60)}")
    for n, st_, txt in lines:
        cue(f"Slide {n} — {st_}")
        say(txt)
    if hand:
        action("hand over to " + SECTIONS[idx + 1][0])
        say(hand)

# ---------------- handoffs + demo ----------------
rule(); kicker("Speaker handoffs (one line each)", color=TEAL)
for a, b, (_, _, _, _, hand) in [("Atharv", "Manan", SECTIONS[0]), ("Manan", "Arshpreet", SECTIONS[1])]:
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(f"{a} → {b}:  "); r.bold = True; r.font.color.rgb = BRASS; r.font.size = Pt(10.5)
    r2 = p.add_run("“" + hand + "”"); r2.font.size = Pt(10.5)

rule(); kicker("If sir asks for a live demo (about 2 minutes)", color=TEAL)
say("Before the viva: compile once and make one test booking, so bookings.txt already has data.")
table([("Do this", "What it shows")] + DEMO, [Inches(2.2), Inches(4.5)], total_row=False)

rule(); kicker("Length check", color=TEAL)
p = doc.add_paragraph()
p.add_run("Word count: ").bold = True; p.add_run(f"{total_w} words.   ")
p.add_run("Speaking time: ").bold = True
p.add_run(f"about {mmss(total_w / WPM * 60)} at 140 words a minute, plus a few seconds for handoffs.")

doc.save(OUT)
print("saved", os.path.abspath(OUT), total_w, "words", mmss(total_w / WPM * 60))

# ---------------- speaker notes in the PPT ----------------
prs = Presentation(DECK)
for spk, _, _, lines, hand in SECTIONS:
    for i, (n, _, txt) in enumerate(lines):
        note = spk + ": " + txt
        if hand and i == len(lines) - 1:
            note += " " + hand
        prs.slides[n - 1].notes_slide.notes_text_frame.text = note
prs.save(DECK)
print("notes written to", os.path.abspath(DECK))
