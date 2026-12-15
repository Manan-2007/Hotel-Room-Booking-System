"""
Builds the final viva deck (editable PowerPoint) from the real screenshots and diagrams.
    python3 build_deck.py        -> ../Sagewood_Final_Viva.pptx

Fonts are Cambria (titles) and Calibri (text): both come with Microsoft Office on Windows and Mac,
so the deck looks the same on any college computer.
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

from viva_content import SLIDES, HANDOFFS, TEAM

SHOTS, DIAG, ICONS = "../screenshots/", "../diagrams/", "icons/"
OUT = "../Sagewood_Final_Viva.pptx"

SAGE, SAGE6, SAGE7, SAGE9 = "6B7F6E", "5E7261", "4E6151", "26302A"
MOSS, MIST, IVORY, SAND = "A7B8A7", "D9E1D9", "F4EFE8", "C9BDAF"
INK, MUTED, LINE, WHITE, SURFACE = "1F2A22", "5F6B63", "E2DACE", "FFFFFF", "FBF9F5"
CLAY, CLAYBG, OKBG = "9A4F40", "F4E4DE", "E4EBE4"
HEAD, BODY, MONO = "Cambria", "Calibri", "Courier New"
W, H = 13.333, 7.5

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
BLANK = prs.slide_layouts[6]


def rgb(h):
    return RGBColor.from_string(h)


def background(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = rgb(color)


def shadow(shape, alpha=16000, blur=228600, dist=50800):
    spPr = shape._element.spPr
    eff = etree.SubElement(spPr, qn("a:effectLst"))
    sh = etree.SubElement(eff, qn("a:outerShdw"), blurRad=str(blur), dist=str(dist), dir="5400000", algn="t", rotWithShape="0")
    c = etree.SubElement(sh, qn("a:srgbClr"), val=INK)
    etree.SubElement(c, qn("a:alpha"), val=str(alpha))


def box(slide, x, y, w, h, fill=WHITE, line=None, radius=0.18, name=None, shade=False):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shp.adjustments[0] = min(0.5, radius / min(w, h))
    shp.fill.solid()
    shp.fill.fore_color.rgb = rgb(fill)
    if line:
        shp.line.color.rgb = rgb(line)
        shp.line.width = Pt(1)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    if shade:
        shadow(shp)
    if name:
        shp.name = name
    shp.text_frame.text = ""
    return shp


def text(slide, x, y, w, h, paras, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=1.1, after=0, italic=False, name=None):
    """paras: a string, or a list of paragraphs; each paragraph a string or a list of (text, options) runs."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    if isinstance(paras, str):
        paras = [paras]
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        para.line_spacing = spacing
        para.space_after = Pt(after)
        runs = [(p, {})] if isinstance(p, str) else p
        for t, o in runs:
            r = para.add_run()
            r.text = t
            f = r.font
            f.name = o.get("font", font)
            f.size = Pt(o.get("size", size))
            f.bold = o.get("bold", bold)
            f.italic = o.get("italic", italic)
            f.color.rgb = rgb(o.get("color", color))
    if name:
        tb.name = name
    return tb


def picture(slide, path, x, y, w, h, radius=0.18, border=None, shade=False, focus=0.5):
    """Places an image filling the box (cropped, never stretched), with rounded corners."""
    iw, ih = Image.open(path).size
    box_ratio, img_ratio = w / h, iw / ih
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    if img_ratio > box_ratio:          # too wide: crop the sides
        cut = 1 - box_ratio / img_ratio
        pic.crop_left, pic.crop_right = cut * focus, cut * (1 - focus)
    elif img_ratio < box_ratio:        # too tall: crop top and bottom
        cut = 1 - img_ratio / box_ratio
        pic.crop_top, pic.crop_bottom = cut * focus, cut * (1 - focus)
    if radius:
        geom = pic._element.spPr.find(qn("a:prstGeom"))
        geom.set("prst", "roundRect")
        av = geom.find(qn("a:avLst"))
        if av is None:
            av = etree.SubElement(geom, qn("a:avLst"))
        gd = etree.SubElement(av, qn("a:gd"), name="adj")
        gd.set("fmla", f"val {int(min(50000, radius / min(w, h) * 100000))}")
    if border:
        pic.line.color.rgb = rgb(border)
        pic.line.width = Pt(1)
    if shade:
        shadow(pic, 22000, 304800, 63500)
    return pic


def diagram(slide, path, x, y, w, h, pad=0.12):
    """A diagram scaled to fit inside a white rounded frame, never cropped."""
    box(slide, x, y, w, h, WHITE, LINE, 0.16)
    iw, ih = Image.open(path).size
    aw, ah = w - 2 * pad, h - 2 * pad
    scale = min(aw / iw, ah / ih)
    pw, ph = iw * scale, ih * scale
    return slide.shapes.add_picture(path, Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def icon(slide, name, x, y, size=0.55, style="dark"):
    return slide.shapes.add_picture(f"{ICONS}{style}-{name}.png", Inches(x), Inches(y), Inches(size), Inches(size))


def pill(slide, x, y, label, fill=MIST, color=SAGE7, size=13, w=None, line=None, h=0.42):
    w = w or (len(label) * size * 0.0082 + 0.5)
    b = box(slide, x, y, w, h, fill, line, radius=h / 2)
    tf = b.text_frame
    tf.margin_left = tf.margin_right = Inches(0.12)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.color.rgb, r.font.bold = BODY, Pt(size), rgb(color), True
    return w


def code(slide, x, y, w, h, lines, size=12.5):
    box(slide, x, y, w, h, SAGE9, radius=0.16)
    paras = []
    for ln in lines:
        col = "9FB29F" if ln.strip().startswith(("//", "/**", "*")) else "EEF1EC"
        paras.append([(ln if ln else " ", {"color": col})])
    text(slide, x + 0.3, y + 0.25, w - 0.6, h - 0.4, paras, size=size, font=MONO, spacing=1.12)


def slide_base(n, title, lede=None, dark=False):
    s = prs.slides.add_slide(BLANK)
    background(s, SAGE9 if dark else IVORY)
    if title:
        text(s, 0.6, 0.48, W - 1.2, 0.75, title, 34, WHITE if dark else INK, HEAD, True, name="Title")
    if lede:
        text(s, 0.6, 1.28, W - 1.2, 0.45, lede, 16, "C9D1CA" if dark else MUTED, name="Lede")
    speaker = SLIDES[n - 1][1]
    if not dark:
        text(s, 0.6, 7.02, 6, 0.3, "Sagewood  |  Hotel Room Booking System", 10, "8A948C")
        text(s, W - 3.6, 7.02, 3.0, 0.3, f"{speaker}   {n} / {len(SLIDES)}", 10, "8A948C", align=PP_ALIGN.RIGHT)
    notes = f"{speaker}: {SLIDES[n - 1][3]}"
    if n in HANDOFFS:
        notes += f"\n{speaker}: {HANDOFFS[n]}"
    s.notes_slide.notes_text_frame.text = notes
    return s


# ---------------------------------------------------------------- 1. title (Atharv)
s = slide_base(1, None, dark=True)
picture(s, "../../../src/main/webapp/images/hero.jpg", 6.85, 0.55, 5.9, 6.4, radius=0.32, focus=0.55)
icon(s, "leaf", 0.7, 0.72, 0.56, "light")
text(s, 1.42, 0.78, 4, 0.5, "Sagewood", 24, WHITE, HEAD, True)
text(s, 0.7, 2.0, 5.9, 1.9, "Hotel Room Booking System", 44, IVORY, HEAD, True, spacing=0.95)
text(s, 0.7, 3.75, 5.7, 0.9, "A ten-room hill retreat that guests book online and the front desk runs from one dashboard.",
     18, "C9D1CA", spacing=1.15)
cx = 0.7
for label in ["HTML5 + CSS3", "Java Servlets", "JDBC", "MySQL"]:
    cx += pill(s, cx, 4.95, label, "34413A", "DCE4DC", 13) + 0.12
text(s, 0.7, 6.0, 6, 0.4, "   ".join(TEAM), 17, WHITE, bold=True)
text(s, 0.7, 6.42, 6, 0.35, "Java Programming, Semester 3: final evaluation", 13, "9AA79D")

# ---------------------------------------------------------------- 2. the problem (Atharv)
s = slide_base(2, "Small hotels still run on a register and a phone",
               "What goes wrong when every booking lives on paper")
cards = [("calendar", "Double bookings", "Two guests are promised the same room for the same night."),
         ("rupee", "Wrong bills", "Nights and GST are worked out by hand, so 5% and 18% get mixed up."),
         ("search", "No view of free rooms", "Every question about availability is a phone call to the desk."),
         ("list", "No history, no reports", "Past stays and earnings sit in a notebook, not in a database.")]
for i, (ic, head, body) in enumerate(cards):
    x, y = 0.6 + (i % 2) * 3.75, 2.05 + (i // 2) * 2.45
    box(s, x, y, 3.55, 2.25, SURFACE, LINE, 0.2, shade=True)
    icon(s, ic, x + 0.3, y + 0.3, 0.6, "dark")
    text(s, x + 0.3, y + 1.05, 3.0, 0.4, head, 18, INK, bold=True)
    text(s, x + 0.3, y + 1.45, 3.0, 0.75, body, 14, MUTED, spacing=1.12)
picture(s, "../../../src/main/webapp/images/lounge.jpg", 8.3, 2.05, 4.43, 4.7, radius=0.28, focus=0.45)

# ---------------------------------------------------------------- 3. the solution (Atharv)
s = slide_base(3, "Sagewood: book online, run the desk from one screen",
               "The project brief's features, split between the two kinds of user")
groups = [("For guests", ["Browse rooms, search by type", "Check availability for any dates",
                          "Register, log in and book", "Change the dates or cancel", "See every bill and booking"]),
          ("For the front desk", ["Room board and revenue", "Check guests in and out",
                                  "Search and filter all bookings", "Add, edit and delete rooms"])]
y = 2.0
for head, items in groups:
    text(s, 0.6, y, 4.8, 0.4, head, 18, SAGE7, bold=True)
    y += 0.5
    for it in items:
        icon(s, "check", 0.6, y + 0.02, 0.3, "light")
        text(s, 1.05, y, 4.4, 0.35, it, 15, INK)
        y += 0.39
    y += 0.2
picture(s, SHOTS + "01-home.jpg", 5.75, 2.0, 6.98, 4.36, radius=0.18, border=LINE, shade=True, focus=0.0)
picture(s, SHOTS + "14-mobile-home.jpg", 10.95, 3.55, 1.95, 3.25, radius=0.2, border="BFB6AA", shade=True, focus=0.0)

# ---------------------------------------------------------------- 4. stack and architecture (Atharv)
s = slide_base(4, "Built with the course's stack, no framework",
               "HTML and CSS pages, Java Servlets on Tomcat, JDBC and MySQL")
stack = [("globe", "HTML5 + CSS3, JSP + JSTL", "14 pages, one stylesheet, one optional script"),
         ("grid", "Java Servlets on Tomcat 10.1", "16 servlets and 1 filter, mapped with @WebServlet"),
         ("leaf", "Core Java", "OOP, collections, streams, exceptions"),
         ("key", "JDBC (MySQL Connector/J)", "PreparedStatement, ResultSet, transactions"),
         ("list", "MySQL 9", "3 tables with keys and constraints")]
for i, (ic, head, body) in enumerate(stack):
    y = 2.05 + i * 0.93
    icon(s, ic, 0.6, y, 0.55, "dark")
    text(s, 1.35, y - 0.02, 3.6, 0.35, head, 15.5, INK, bold=True)
    text(s, 1.35, y + 0.33, 3.6, 0.35, body, 13, MUTED)
diagram(s, DIAG + "01-architecture.png", 5.25, 2.0, 7.48, 4.82)

# ---------------------------------------------------------------- 5. packages + UML (Arshpreet)
s = slide_base(5, "Five packages, one job each", "How the classes work together")
pk = [("model", "Room, Booking, User and the two enums: plain objects"),
      ("dao", "All the SQL. RoomDAO, BookingDAO, UserDAO, DBConnection"),
      ("service", "The hotel's rules: BookingService, Report, BookingException"),
      ("web", "One servlet per page, BaseServlet, AuthFilter"),
      ("util", "Validator (regex checks) and PasswordUtil (hashing)")]
for i, (name, desc) in enumerate(pk):
    y = 2.05 + i * 0.95
    box(s, 0.6, y, 4.3, 0.8, SURFACE, LINE, 0.16)
    text(s, 0.85, y + 0.13, 1.2, 0.4, name, 16, SAGE7, MONO, True)
    text(s, 2.0, y + 0.1, 2.75, 0.62, desc, 12.5, INK, spacing=1.05, anchor=MSO_ANCHOR.MIDDLE)
diagram(s, DIAG + "03-uml.png", 5.25, 2.0, 7.48, 4.82)

# ---------------------------------------------------------------- 6. one booking (Arshpreet)
s = slide_base(6, "One booking, step by step", "BookingService.book(): the check and the save happen in one transaction")
diagram(s, DIAG + "04-sequence.png", 0.6, 2.0, 6.1, 4.82)
steps = [("Check the request", "checkDates() and the room's capacity"),
         ("Start a transaction", "con.setAutoCommit(false)"),
         ("Lock the room", "SELECT ... FOR UPDATE: others wait"),
         ("Look for a clash", "Booking.overlaps() on each active booking"),
         ("Save it", "INSERT the booking, then commit()"),
         ("Or undo it", "rollback() and show the BookingException")]
for i, (head, body) in enumerate(steps):
    y = 2.05 + i * 0.79
    b = box(s, 7.15, y, 0.5, 0.5, SAGE6 if i < 5 else CLAY, radius=0.25)
    text(s, 7.15, y + 0.07, 0.5, 0.4, str(i + 1), 15, WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, 7.85, y - 0.01, 4.9, 0.35, head, 15.5, INK, bold=True)
    text(s, 7.85, y + 0.32, 4.9, 0.35, body, 13.5, MUTED)

# ---------------------------------------------------------------- 7. OOP (Arshpreet)
s = slide_base(7, "The OOP ideas from class, in our code", "Every idea below is in a file you can open during the viva")
ideas = [("key", "Encapsulation", "Booking's fields are private; other classes use getters. The bill is worked out inside the class."),
         ("grid", "Inheritance", "16 servlets extend BaseServlet, which extends HttpServlet. BookingException extends Exception."),
         ("login", "Interface", "AuthFilter implements Filter: Tomcat calls its doFilter() before every private page."),
         ("list", "Enums and nested classes", "RoomType knows its photos, BookingStatus knows holdsRoom(). Room.Amenity is nested.")]
for i, (ic, head, body) in enumerate(ideas):
    x, y = 0.6 + (i % 2) * 3.45, 2.05 + (i // 2) * 2.45
    box(s, x, y, 3.25, 2.25, SURFACE, LINE, 0.2, shade=True)
    icon(s, ic, x + 0.28, y + 0.28, 0.55, "dark")
    text(s, x + 0.28, y + 0.98, 2.8, 0.4, head, 17, INK, bold=True)
    text(s, x + 0.28, y + 1.36, 2.8, 0.85, body, 12.5, MUTED, spacing=1.1)
code(s, 7.6, 2.05, 5.13, 4.7, [
    "public enum BookingStatus {",
    "    BOOKED(\"Confirmed\"),",
    "    CHECKED_IN(\"Checked in\"),",
    "    CHECKED_OUT(\"Checked out\"),",
    "    CANCELLED(\"Cancelled\");",
    "",
    "    // only these two hold the room",
    "    public boolean holdsRoom() {",
    "        return this == BOOKED",
    "            || this == CHECKED_IN;",
    "    }",
    "}",
    "",
    "class BaseServlet extends HttpServlet",
    "class AuthFilter implements Filter",
    "class BookingException extends Exception"], size=12)

# ---------------------------------------------------------------- 8. redesign (Arshpreet)
s = slide_base(8, "A calm hotel website, on every screen", "The palette, type and components behind the redesign")
sw = [("Sage", "6B7F6E"), ("Moss", "A7B8A7"), ("Mist", "D9E1D9"), ("Ivory", "F4EFE8"), ("Sand", "C9BDAF")]
for i, (nm, hx) in enumerate(sw):
    x = 0.6 + i * 0.92
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(2.05), Inches(0.72), Inches(0.72))
    c.fill.solid(); c.fill.fore_color.rgb = rgb(hx); c.line.color.rgb = rgb("CFC6BA"); c.line.width = Pt(0.75)
    c.shadow.inherit = False
    text(s, x - 0.1, 2.85, 0.92, 0.3, nm, 12, INK, bold=True, align=PP_ALIGN.CENTER)
    text(s, x - 0.1, 3.1, 0.92, 0.3, "#" + hx, 10, MUTED, align=PP_ALIGN.CENTER)
box(s, 0.6, 3.6, 4.5, 1.15, SURFACE, LINE, 0.18)
text(s, 0.85, 3.72, 1.2, 0.9, "Aa", 40, INK, HEAD, True)
text(s, 2.1, 3.8, 2.9, 0.9, [[("Figtree", {"bold": True, "size": 15})], "for all text: regular, medium, semibold, bold",
                             [("Instrument Serif", {"bold": True, "size": 13})]], 12, MUTED, spacing=1.05)
feats = ["Real room photos and a full price with GST", "Pill buttons, segmented tabs, status pills",
         "A sidebar dashboard for the front desk", "Works on phone, tablet and desktop"]
for i, f in enumerate(feats):
    y = 5.0 + i * 0.44
    icon(s, "check", 0.6, y + 0.02, 0.3, "light")
    text(s, 1.05, y, 4.2, 0.35, f, 14, INK)
picture(s, SHOTS + "04-room.jpg", 5.55, 2.0, 7.18, 4.49, radius=0.18, border=LINE, shade=True, focus=0.0)
picture(s, SHOTS + "15-mobile-room.jpg", 11.15, 3.35, 1.85, 3.5, radius=0.2, border="BFB6AA", shade=True, focus=0.25)

# ---------------------------------------------------------------- 9. database (Manan)
s = slide_base(9, "Three tables, linked by keys", "MySQL database hotel_booking: users, rooms and bookings")
diagram(s, DIAG + "02-er.png", 0.6, 2.0, 8.4, 4.54)
cons = [("PRIMARY KEY", "user_id, room_number, booking_id"), ("FOREIGN KEY", "bookings -> users, bookings -> rooms"),
        ("UNIQUE", "one account per email"), ("CHECK", "check_out > check_in, guests >= 1"),
        ("ENUM", "status, role and room category"), ("AUTO_INCREMENT", "booking IDs start at 1001")]
for i, (k, v) in enumerate(cons):
    y = 2.05 + i * 0.75
    text(s, 9.35, y, 3.4, 0.3, k, 13, SAGE7, MONO, True)
    text(s, 9.35, y + 0.3, 3.4, 0.35, v, 13.5, INK)

# ---------------------------------------------------------------- 10. JDBC (Manan)
s = slide_base(10, "JDBC: five steps and the full CRUD set", "Every DAO method follows the same pattern, always with PreparedStatement")
diagram(s, DIAG + "07-jdbc.png", 0.6, 2.0, 7.55, 2.66)
code(s, 0.6, 4.85, 7.55, 1.95, [
    "String sql = \"SELECT * FROM rooms WHERE room_number = ?\";",
    "try (Connection con = DBConnection.getConnection();",
    "     PreparedStatement ps = con.prepareStatement(sql)) {",
    "    ps.setInt(1, number);",
    "    try (ResultSet rs = ps.executeQuery()) {",
    "        return rs.next() ? mapRoom(rs) : null;",
    "    } }"], size=11.5)
rows = [("CRUD", "SQL", "Where in Sagewood"), ("Create", "INSERT", "booking, new account, new room"),
        ("Read", "SELECT + JOIN", "rooms, search, bills, history"), ("Update", "UPDATE", "check-in/out, new dates, room price"),
        ("Delete", "DELETE", "a room that was never booked")]
tbl = s.shapes.add_table(len(rows), 3, Inches(8.5), Inches(2.0), Inches(4.23), Inches(3.1)).table
tbl.columns[0].width, tbl.columns[1].width, tbl.columns[2].width = Inches(0.95), Inches(1.2), Inches(2.08)
for r, row in enumerate(rows):
    for c, val in enumerate(row):
        cell = tbl.cell(r, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb(SAGE6 if r == 0 else (WHITE if r % 2 else SURFACE))
        cell.margin_left = cell.margin_right = Inches(0.1)
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = val
        run.font.name = MONO if (c == 1 and r) else BODY
        run.font.size = Pt(12 if c == 2 else 12.5)
        run.font.bold = r == 0 or c == 0
        run.font.color.rgb = rgb(WHITE if r == 0 else INK)
text(s, 8.5, 5.35, 4.23, 1.4, ["Each query closes itself with try-with-resources.",
                               "Booking and changing dates use a transaction: setAutoCommit(false), commit(), rollback()."],
     13, MUTED, spacing=1.12, after=6)

# ---------------------------------------------------------------- 11. double bookings (Manan)
s = slide_base(11, "One rule stops double bookings", "Two stays clash when each one starts before the other one ends")
box(s, 0.6, 2.0, 7.4, 3.0, SURFACE, LINE, 0.2)
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
x0, dw = 1.95, 0.98
for i, d in enumerate(days):
    text(s, x0 + i * dw, 2.2, dw, 0.3, d, 12, MUTED, align=PP_ALIGN.CENTER)
bars = [("Booked", 0, 2, SAGE6, WHITE, "Mon to Wed"), ("New stay", 1, 3, CLAY, WHITE, "Tue to Thu: clash"),
        ("New stay", 2, 4, MOSS, INK, "Wed to Fri: allowed")]
for j, (lab, a, b, fc, tc, note) in enumerate(bars):
    y = 2.7 + j * 0.72
    text(s, 0.85, y + 0.08, 1.1, 0.3, lab, 12.5, INK, bold=True)
    bb = box(s, x0 + a * dw + dw / 2, y, (b - a) * dw, 0.48, fc, radius=0.24)
    text(s, x0 + a * dw + dw / 2 + 0.15, y + 0.1, 2.6, 0.3, note, 12, tc, bold=True)
code(s, 0.6, 5.2, 7.4, 1.6, [
    "public boolean overlaps(LocalDate in, LocalDate out) {",
    "    return status.holdsRoom()",
    "        && in.isBefore(checkOut) && checkIn.isBefore(out);",
    "}"], size=12)
box(s, 8.35, 2.0, 4.38, 4.8, SAGE9, radius=0.22)
text(s, 8.7, 2.3, 3.8, 1.3, "8 to 1", 60, IVORY, HEAD, True)
text(s, 8.7, 3.65, 3.7, 1.4, "8 people pressed Book for room 204 at the same moment. 1 booking was saved; the other 7 were told the room is taken.",
     15, "DCE4DC", spacing=1.15)
text(s, 8.7, 5.35, 3.7, 1.2, ["Why: a transaction plus", [("SELECT ... FOR UPDATE", {"font": MONO, "bold": True, "color": "C9D8C9"})],
                              "locks the room's row while one booking is checked and saved."], 13, "B5C2B7", spacing=1.1)

# ---------------------------------------------------------------- 12. bill and safety (Manan)
s = slide_base(12, "A correct bill, and data kept safe", "Charges are worked out in Java; the database only stores the result")
box(s, 0.6, 2.0, 5.6, 4.8, WHITE, LINE, 0.22, shade=True)
icon(s, "bed", 0.95, 2.3, 0.6, "dark")
text(s, 1.75, 2.3, 4.2, 0.35, "Suite 401, 2 nights", 18, INK, bold=True)
text(s, 1.75, 2.68, 4.2, 0.3, "Booking 1007, Atharv Bains", 12.5, MUTED)
lines = [("Room rent, ₹9,000 × 2 nights", "₹18,000.00"), ("GST 18% (room above ₹7,500)", "₹3,240.00")]
for i, (a, b) in enumerate(lines):
    y = 3.45 + i * 0.6
    text(s, 0.95, y, 3.6, 0.35, a, 15, MUTED)
    text(s, 4.2, y, 1.7, 0.35, b, 15, INK, align=PP_ALIGN.RIGHT)
ln = s.shapes.add_connector(1, Inches(0.95), Inches(4.75), Inches(5.9), Inches(4.75))
ln.line.color.rgb = rgb(INK); ln.line.width = Pt(1.25)
text(s, 0.95, 4.95, 2.5, 0.5, "Total", 20, INK, bold=True)
text(s, 3.2, 4.92, 2.7, 0.5, "₹21,240.00", 24, INK, bold=True, align=PP_ALIGN.RIGHT)
text(s, 0.95, 5.7, 5.0, 0.9, "nights = ChronoUnit.DAYS.between(checkIn, checkOut). GST is 5% up to ₹7,500 a night, 18% above.",
     12.5, MUTED, spacing=1.1)
safe = [("key", "Passwords", "Salted PBKDF2 hashes (PasswordUtil), never the password itself"),
        ("search", "SQL injection", "Every query uses a PreparedStatement with ? placeholders"),
        ("globe", "Page safety", "Names and search text are escaped with c:out and fn:escapeXml"),
        ("login", "Who sees what", "AuthFilter: log in first; front desk pages need ADMIN (else 403)"),
        ("door", "Secrets", "The MySQL password is in db.properties, which git ignores")]
for i, (ic, head, body) in enumerate(safe):
    y = 2.05 + i * 0.95
    icon(s, ic, 6.6, y, 0.55, "light")
    text(s, 7.35, y - 0.02, 5.4, 0.35, head, 15.5, INK, bold=True)
    text(s, 7.35, y + 0.32, 5.4, 0.4, body, 13, MUTED)

# ---------------------------------------------------------------- 13. testing and demo (Manan)
s = slide_base(13, "Tested end to end, ready to demo", "Real HTTP requests against the real MySQL database, checked row by row")
stats = [("55 / 55", "end-to-end tests pass", "booking, clashes, cancel, check-in/out, room CRUD, both logins, security"),
         ("23 / 23", "JUnit tests pass", "bill, GST, overlap rule, dates, validation, hashing"),
         ("0", "broken links", "206 pages and files crawled as visitor, guest and front desk")]
for i, (big, label, sub) in enumerate(stats):
    y = 2.0 + i * 1.62
    box(s, 0.6, y, 5.4, 1.45, SURFACE, LINE, 0.2, shade=True)
    text(s, 0.9, y + 0.2, 2.2, 1.0, big, 34, SAGE7, HEAD, True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.05, y + 0.25, 2.8, 0.35, label, 15.5, INK, bold=True)
    text(s, 3.05, y + 0.62, 2.8, 0.75, sub, 12, MUTED, spacing=1.08)
text(s, 6.6, 2.0, 6, 0.4, "Live demo, in this order", 18, SAGE7, bold=True)
demo = [("Start", "mvnw package cargo:run, open localhost:8081/hotel"),
        ("Book", "Suite 401 for 2 nights as a guest: ₹21,240"),
        ("Clash", "Try the same nights again: refused"),
        ("Workbench", "Run query 4: the new row is in bookings"),
        ("Front desk", "Check Arshpreet in, check Riya out"),
        ("Workbench", "Run it again: statuses and times changed")]
for i, (head, body) in enumerate(demo):
    y = 2.6 + i * 0.7
    box(s, 6.6, y, 0.46, 0.46, SAGE6, radius=0.23)
    text(s, 6.6, y + 0.07, 0.46, 0.35, str(i + 1), 14, WHITE, bold=True, align=PP_ALIGN.CENTER)
    text(s, 7.25, y + 0.05, 1.5, 0.35, head, 15, INK, bold=True)
    text(s, 8.75, y + 0.06, 4.0, 0.4, body, 13.5, MUTED)

# ---------------------------------------------------------------- 14. thank you (Manan)
s = slide_base(14, None, dark=True)
icon(s, "leaf", 0.7, 0.72, 0.56, "light")
text(s, 1.42, 0.78, 4, 0.5, "Sagewood", 24, WHITE, HEAD, True)
text(s, 0.7, 1.75, 7, 1.1, "Thank you", 54, IVORY, HEAD, True)
text(s, 0.7, 2.85, 7, 0.5, "Questions, or the live demo?", 20, "C9D1CA")
text(s, 0.7, 3.75, 7, 0.4, "Course topics this project uses", 14, "9AA79D", bold=True)
topics = ["Classes and objects", "Encapsulation", "Inheritance", "Interfaces", "Enums", "Custom exceptions",
          "Collections", "Streams and lambdas", "Generics", "JDBC and transactions", "Servlets and JSP",
          "Multithreading", "JUnit", "File I/O"]
x, y = 0.7, 4.2
for t in topics:
    wdt = len(t) * 12 * 0.0078 + 0.42
    if x + wdt > 7.75:
        x, y = 0.7, y + 0.5
    pill(s, x, y, t, "34413A", "DCE4DC", 12, w=wdt, h=0.38)
    x += wdt + 0.1
picture(s, "../../../src/main/webapp/images/view.jpg", 8.1, 0.55, 4.65, 6.4, radius=0.32, focus=0.5)
text(s, 0.7, 6.6, 7, 0.4, "   ".join(TEAM), 15, WHITE, bold=True)

prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
