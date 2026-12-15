"""
Builds the final viva deck (editable PowerPoint) from the real screenshots and diagrams.
    python3 build_deck.py        -> ../Sagewood_Final_Viva.pptx

Built like the Synora decks and the evaluation 1 deck: every content slide has a "NN · TOPIC" label
naming the part of the teacher's brief it covers, real code with its file name, and counts taken
from the project itself.

Fonts are Cambria (titles) and Calibri (text): both come with Microsoft Office on Windows and Mac,
so the deck looks the same on any college computer.
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

from viva_content import SLIDES, HANDOFFS, TEAM

SHOTS, DIAG, ICONS = "../screenshots/", "../diagrams/", "icons/"
IMAGES = "../../../src/main/webapp/images/"
OUT = "../Sagewood_Final_Viva.pptx"

SAGE, SAGE6, SAGE7, SAGE9 = "6B7F6E", "5E7261", "4E6151", "26302A"
MOSS, MIST, IVORY, SAND = "A7B8A7", "D9E1D9", "F4EFE8", "C9BDAF"
INK, MUTED, LINE, WHITE, SURFACE = "1F2A22", "5F6B63", "E2DACE", "FFFFFF", "FBF9F5"
CLAY, CLAYBG, OKBG = "9A4F40", "F4E4DE", "E4EBE4"
TERM = "1C221E"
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
    """A soft drop shadow. A shape may hold only ONE <a:effectLst>: python-pptx already writes an empty one
    for shadow.inherit = False, so we fill that one in. (Adding a second one made PowerPoint offer a repair.)"""
    spPr = shape._element.spPr
    eff = spPr.find(qn("a:effectLst"))
    if eff is None:
        eff = etree.SubElement(spPr, qn("a:effectLst"))
    for child in list(eff):
        eff.remove(child)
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
         anchor=MSO_ANCHOR.TOP, spacing=1.1, after=0, italic=False, name=None, spc=None):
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
            if o.get("spc", spc):
                r._r.get_or_add_rPr().set("spc", str(o.get("spc", spc)))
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


def pill(slide, x, y, label, fill=MIST, color=SAGE7, size=13, w=None, line=None, h=0.42, font=BODY):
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
    r.font.name, r.font.size, r.font.color.rgb, r.font.bold = font, Pt(size), rgb(color), True
    return w


def code(slide, x, y, w, h, lines, size=12.5, fill=SAGE9):
    box(slide, x, y, w, h, fill, radius=0.16)
    paras = []
    for ln in lines:
        col = "9FB29F" if ln.strip().startswith(("//", "/**", "*", "<%--")) else "EEF1EC"
        paras.append([(ln if ln else " ", {"color": col})])
    text(slide, x + 0.3, y + 0.25, w - 0.6, h - 0.4, paras, size=size, font=MONO, spacing=1.12)


def number(slide, x, y, n, fill=SAGE6, size=0.5):
    box(slide, x, y, size, size, fill, radius=size / 2)
    text(slide, x, y + size * 0.14, size, size * 0.7, str(n), 15 if size >= 0.5 else 13, WHITE, bold=True,
         align=PP_ALIGN.CENTER)


def check_row(slide, x, y, w, label, size=14, color=INK, style="light", ic="check"):
    icon(slide, ic, x, y + 0.02, 0.28, style)
    text(slide, x + 0.4, y, w - 0.4, 0.35, label, size, color)


def slide_base(n, eyebrow, title, lede=None, dark=False):
    """A slide with its syllabus label ("02 · FRONTEND · HTML & CSS"), title, one-line lede,
    a small footer with the speaker's name and the slide number, and the speaker notes."""
    s = prs.slides.add_slide(BLANK)
    background(s, SAGE9 if dark else IVORY)
    if eyebrow:
        text(s, 0.6, 0.4, W - 1.2, 0.3, eyebrow, 12, SAGE7, bold=True, spc=120, name="Section")
    if title:
        text(s, 0.6, 0.7, W - 1.2, 0.7, title, 32, WHITE if dark else INK, HEAD, True, name="Title")
    if lede:
        text(s, 0.6, 1.36, W - 1.2, 0.45, lede, 15.5, "C9D1CA" if dark else MUTED, name="Lede")
    speaker = SLIDES[n - 1][1]
    if not dark:
        text(s, 0.6, 7.05, 6, 0.3, f"Sagewood   {speaker}", 10, "8A948C")
        text(s, W - 3.6, 7.05, 3.0, 0.3, f"{n} / {len(SLIDES)}", 10, "8A948C", align=PP_ALIGN.RIGHT)
    notes = f"{speaker}: {SLIDES[n - 1][3]}"
    if n in HANDOFFS:
        notes += f"\n{speaker}: {HANDOFFS[n]}"
    s.notes_slide.notes_text_frame.text = notes
    return s


# =============================================================== ATHARV: opening and the project

# ---------------------------------------------------------------- 1. title
s = slide_base(1, None, None, dark=True)
picture(s, IMAGES + "hero.jpg", 6.85, 0.55, 5.9, 6.4, radius=0.32, focus=0.55)
icon(s, "leaf", 0.7, 0.72, 0.56, "light")
text(s, 1.42, 0.78, 4, 0.5, "Sagewood", 24, WHITE, HEAD, True)
text(s, 0.7, 1.75, 5.9, 0.3, "JAVA PROGRAMMING  ·  SEMESTER 3  ·  FINAL EVALUATION", 11.5, "9AA79D", bold=True, spc=100)
text(s, 0.7, 2.2, 5.9, 1.9, "Hotel Room Booking System", 44, IVORY, HEAD, True, spacing=0.95)
text(s, 0.7, 3.95, 5.7, 0.9, "A ten-room hill retreat that guests book online and the front desk runs from one dashboard.",
     18, "C9D1CA", spacing=1.15)
cx = 0.7
for label in ["HTML5 + CSS3", "Core Java", "JDBC", "MySQL"]:
    cx += pill(s, cx, 5.0, label, "34413A", "DCE4DC", 12.5) + 0.12
text(s, 0.7, 5.95, 6, 0.3, "SUBMITTED BY", 11, "9AA79D", bold=True, spc=100)
text(s, 0.7, 6.28, 6, 0.4, "   ·   ".join(TEAM), 17, WHITE, bold=True)

# ---------------------------------------------------------------- 2. the problem
s = slide_base(2, "01  ·  THE PROBLEM", "Small hotels still run on a register and a phone",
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
picture(s, IMAGES + "lounge.jpg", 8.3, 2.05, 4.43, 4.7, radius=0.28, focus=0.45)

# ---------------------------------------------------------------- 3. the brief's eight features
s = slide_base(3, "01  ·  THE SOLUTION", "All eight features from the brief, each on its own page",
               "The key features in the project description, and where to find them in Sagewood")
feats = [("login", "Customer registration and login", "/register  /login", "Every field checked, password hashed"),
         ("bed", "Display available hotel rooms", "/rooms", "Free rooms first, with photos and prices"),
         ("search", "Search rooms by category", "/rooms?type=SUITE", "Single, Double, Deluxe or Suite"),
         ("calendar", "Check room availability", "/room?no=401", "Pick any dates; taken nights are refused"),
         ("check", "Book and cancel rooms", "/book  /cancel", "Guests can also change their dates"),
         ("door", "Manage check-in and check-out", "/admin/check-in", "The front desk does it in one click"),
         ("rupee", "Calculate booking charges", "/booking?id=1007", "Nights × rate, plus 5% or 18% GST"),
         ("list", "View booking history", "/my-bookings", "Guests see theirs; the desk searches all")]
cw, chh = (12.13 - 3 * 0.25) / 4, 2.32
for i, (ic, head, url, body) in enumerate(feats):
    x, y = 0.6 + (i % 4) * (cw + 0.25), 2.0 + (i // 4) * (chh + 0.18)
    box(s, x, y, cw, chh, SURFACE, LINE, 0.2, shade=True)
    icon(s, ic, x + 0.28, y + 0.26, 0.5, "dark")
    text(s, x + cw - 0.75, y + 0.3, 0.5, 0.35, str(i + 1), 14, "A39E95", HEAD, True, align=PP_ALIGN.RIGHT)
    text(s, x + 0.28, y + 0.86, cw - 0.5, 0.62, head, 15, INK, bold=True, spacing=1.0)
    text(s, x + 0.28, y + 1.43, cw - 0.4, 0.3, url, 11.5, SAGE7, MONO, True)
    text(s, x + 0.28, y + 1.71, cw - 0.45, 0.5, body, 12, MUTED, spacing=1.0)

# ---------------------------------------------------------------- 4. from evaluation 1 to final
s = slide_base(4, "01  ·  EVALUATION 1  →  FINAL", "From a terminal program to a website",
               "Same hotel, same rules: what we kept from the first evaluation and what we replaced")
box(s, 0.6, 2.0, 5.9, 3.3, TERM, radius=0.18, shade=True)
for k, col in enumerate(["C8735F", "D6A955", "7FA27A"]):
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.85 + k * 0.22), Inches(2.2), Inches(0.13), Inches(0.13))
    dot.fill.solid(); dot.fill.fore_color.rgb = rgb(col); dot.line.fill.background(); dot.shadow.inherit = False
text(s, 1.65, 2.15, 4.6, 0.25, "Terminal  —  java Main", 10.5, "8E9A90")
term = ["$ java Main",
        "   >> Loaded 4 saved booking(s) from bookings.txt",
        "#  MAIN MENU",
        "#  [1]  View all rooms",
        "#  [2]  Check room availability",
        "#  [3]  Book a room",
        "#  [4]  Cancel a booking",
        "#  [5]  View a bill",
        "#  [6]  List all bookings     [7]  Reports",
        "Enter your choice: 3"]
text(s, 0.9, 2.55, 5.4, 2.7, [[(t, {"color": "9FB29F" if t.startswith(("$", "   >>")) else "E6EBE5"})] for t in term],
     11, font=MONO, spacing=1.08)
picture(s, SHOTS + "01-home.jpg", 6.83, 2.0, 5.9, 3.3, radius=0.18, border=LINE, shade=True, focus=0.0)
text(s, 0.6, 5.38, 5.9, 0.3, [[("Evaluation 1:  ", {"bold": True, "color": INK}),
                                ("a terminal menu, saved to bookings.txt", {})]], 12.5, MUTED)
text(s, 6.83, 5.38, 5.9, 0.3, [[("Final:  ", {"bold": True, "color": INK}),
                                 ("a website on Tomcat, saved in MySQL", {})]], 12.5, MUTED)
box(s, 0.6, 5.82, 12.13, 1.05, SURFACE, LINE, 0.18)
text(s, 0.85, 5.9, 5.5, 0.3, "Kept: the rules", 13, SAGE7, bold=True)
text(s, 6.95, 5.9, 5.5, 0.3, "Changed: how it runs", 13, SAGE7, bold=True)
kept = [("RoomType enum", 0.85, 0), ("Booking.overlaps()", 3.55, 0), ("BookingException", 0.85, 1),
        ("Bill: nights × rate + GST", 3.55, 1)]
for label, x, r in kept:
    check_row(s, x, 6.22 + r * 0.29, 2.75, label, 12.5)
changed = [("Scanner menu → 14 web pages", 6.95, 0), ("bookings.txt → MySQL", 9.85, 0),
           ("10 files → 33 classes", 6.95, 1), ("1 user → guests + front desk", 9.85, 1)]
for label, x, r in changed:
    check_row(s, x, 6.22 + r * 0.29, 2.9, label, 12.5, ic="arrow")

# ---------------------------------------------------------------- 5. tech stack
s = slide_base(5, "01  ·  TECH STACK", "The brief's four layers, joined by Servlets",
               "No Spring or other framework, as the brief suggests: a simple Servlet + JDBC + MySQL design")
stack = [("globe", "Frontend: HTML5 + CSS3", "14 JSP pages, one stylesheet"),
         ("leaf", "Backend: Core Java", "33 classes in 5 packages"),
         ("grid", "Servlets on Tomcat 10.1", "16 servlets and 1 filter, @WebServlet"),
         ("key", "Connectivity: JDBC", "MySQL Connector/J, PreparedStatement"),
         ("list", "Database: MySQL 9", "3 tables, 2 foreign keys, CHECK rules")]
for i, (ic, head, body) in enumerate(stack):
    y = 2.05 + i * 0.93
    icon(s, ic, 0.6, y, 0.55, "dark")
    text(s, 1.35, y - 0.02, 3.7, 0.35, head, 15.5, INK, bold=True)
    text(s, 1.35, y + 0.33, 3.7, 0.35, body, 13, MUTED)
diagram(s, DIAG + "01-architecture.png", 5.25, 2.0, 7.48, 4.82)

# =============================================================== ARSHPREET: frontend, servlets and Core Java

# ---------------------------------------------------------------- 6. frontend: the brief's five parts
s = slide_base(6, "02  ·  FRONTEND  ·  HTML & CSS", "Forms, a dashboard, tables, buttons and navigation",
               "The five frontend parts the brief names, in plain HTML5 and one stylesheet")
parts = [("edit", "Forms", "20 forms, 48 inputs, checked with required and pattern"),
         ("grid", "Dashboard", "The front desk's room board, stats and revenue"),
         ("list", "Tables", "All bookings, all rooms, and every bill"),
         ("check", "Buttons", "Primary, secondary and danger, one style each"),
         ("arrow", "Navigation", "A header for guests, a sidebar for the front desk")]
for i, (ic, head, body) in enumerate(parts):
    y = 2.05 + i * 0.84
    icon(s, ic, 0.6, y, 0.5, "dark")
    text(s, 1.3, y - 0.03, 3.9, 0.35, head, 15.5, INK, bold=True)
    text(s, 1.3, y + 0.3, 3.95, 0.4, body, 12.5, MUTED)
text(s, 0.6, 6.32, 4.7, 0.5, "style.css: 55 Flexbox and 43 Grid rules, 5 media queries, 37 colour variables",
     12, SAGE7, bold=True, spacing=1.05)
shots = [(SHOTS + "10-admin-dashboard.jpg", 5.55, 2.0, 7.18, 2.9, "Dashboard"),
         (SHOTS + "08-login.jpg", 5.55, 5.08, 3.49, 1.72, "Form"),
         (SHOTS + "11-admin-bookings.jpg", 9.24, 5.08, 3.49, 1.72, "Table")]
for path, x, y, w, h, label in shots:
    picture(s, path, x, y, w, h, radius=0.16, border=LINE, shade=True, focus=0.0)
    pill(s, x + 0.15, y + 0.15, label, SAGE9, WHITE, 10.5, h=0.3)

# ---------------------------------------------------------------- 7. design on every screen
s = slide_base(7, "02  ·  FRONTEND  ·  RESPONSIVE DESIGN", "A calm hotel website, on every screen",
               "The palette, type and components behind the redesign")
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
text(s, 2.1, 3.8, 2.9, 0.9, [[("Figtree", {"bold": True, "size": 15})], "for all text",
                             [("Instrument Serif", {"bold": True, "size": 15})], "for headings"], 12, MUTED, spacing=1.0)
feats = ["Real room photos and the full price with GST", "A two-month date calendar (optional script)",
         "A sidebar dashboard for the front desk", "Phone, tablet and desktop: 5 media queries"]
for i, f in enumerate(feats):
    check_row(s, 0.6, 5.0 + i * 0.44, 4.7, f, 14)
picture(s, SHOTS + "04-room.jpg", 5.55, 2.0, 7.18, 4.49, radius=0.18, border=LINE, shade=True, focus=0.0)
picture(s, SHOTS + "15-mobile-room.jpg", 11.15, 3.35, 1.85, 3.5, radius=0.2, border="BFB6AA", shade=True, focus=0.25)

# ---------------------------------------------------------------- 8. servlets and JSP
s = slide_base(8, "03  ·  SERVLETS & JSP", "From a click to a page",
               "The brief's suggested design: a Servlet takes the browser's request, a JSP page sends back HTML")
code(s, 0.6, 2.0, 7.0, 2.85, [
    "// web/RoomsServlet.java (trimmed)",
    "@WebServlet(\"/rooms\")",
    "public class RoomsServlet extends BaseServlet {",
    "  protected void doGet(HttpServletRequest req, ...) {",
    "    LocalDate in = dateParam(req, \"checkIn\", today);",
    "    List<Room> rooms = roomDAO.findAll();",
    "    req.setAttribute(\"rooms\", rooms);",
    "    show(req, resp, \"rooms\");   // forward to rooms.jsp",
    "  }"], size=11.5)
code(s, 0.6, 5.02, 7.0, 1.8, [
    "<%-- WEB-INF/views/rooms.jsp (trimmed) --%>",
    "<c:forEach items=\"${rooms}\" var=\"r\">",
    "  <article class=\"room-card\">Room ${r.number}</article>",
    "</c:forEach>"], size=11.5)
flow = [("Browser", "GET /hotel/rooms?checkIn=…"),
        ("AuthFilter", "logged in? front desk? (private pages)"),
        ("RoomsServlet", "reads the request, calls the DAO"),
        ("RoomDAO and MySQL", "JDBC hands back a List<Room>"),
        ("rooms.jsp", "a JSTL loop writes the HTML")]
for i, (head, body) in enumerate(flow):
    y = 2.05 + i * 0.8
    number(s, 7.95, y, i + 1)
    text(s, 8.65, y - 0.02, 4.1, 0.35, head, 15.5, INK, bold=True)
    text(s, 8.65, y + 0.31, 4.1, 0.35, body, 13, MUTED)
box(s, 7.95, 6.12, 4.78, 0.7, MIST, radius=0.16)
text(s, 8.15, 6.12, 4.4, 0.7, "16 servlets, 1 filter, 14 JSP pages, 22 c:forEach loops", 13, SAGE7, bold=True,
     anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 9. classes and packages
s = slide_base(9, "04  ·  CORE JAVA  ·  CLASSES & OBJECTS", "33 classes in five packages, one job each",
               "How the classes work together")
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

# ---------------------------------------------------------------- 10. OOP
s = slide_base(10, "04  ·  CORE JAVA  ·  OOP", "The OOP ideas from class, in our code",
               "Every idea below is in a file you can open during the viva")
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
    "// model/BookingStatus.java",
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
    "class BookingException extends Exception"], size=11.5)

# ---------------------------------------------------------------- 11. DSA and validation
s = slide_base(11, "05  ·  CORE JAVA  ·  DSA & VALIDATION", "Collections, streams and regex checks",
               "The brief's DSA and validation, done with the Java Collections Framework")
ds = [("List<Room>", "Rooms and bookings in order, sorted with a Comparator"),
      ("Set<Integer>", "The rooms taken on your dates: contains() is instant"),
      ("EnumMap<RoomType, …>", "Rooms grouped by type, in the enum's order")]
for i, (name, desc) in enumerate(ds):
    y = 2.0 + i * 1.08
    box(s, 0.6, y, 5.0, 0.93, SURFACE, LINE, 0.16)
    text(s, 0.85, y + 0.14, 4.6, 0.32, name, 14.5, SAGE7, MONO, True)
    text(s, 0.85, y + 0.5, 4.6, 0.35, desc, 12.5, INK)
box(s, 0.6, 5.3, 5.0, 1.5, SAGE9, radius=0.18)
counts = [("49", "List types"), ("28", "Map types"), ("19", "streams"), ("12", "Comparators")]
for i, (big, lab) in enumerate(counts):
    x = 0.6 + i * 1.25
    text(s, x, 5.45, 1.25, 0.65, big, 30, IVORY, HEAD, True, align=PP_ALIGN.CENTER)
    text(s, x, 6.15, 1.25, 0.5, lab, 11.5, "B5C2B7", align=PP_ALIGN.CENTER)
code(s, 5.95, 2.0, 6.78, 3.0, [
    "// web/RoomsServlet.java: free rooms first",
    "rooms.sort(Comparator",
    "    .comparing((Room r) -> taken.contains(r.getNumber()))",
    "    .thenComparing(Room::getNumber));",
    "",
    "// web/HomeServlet.java: rooms grouped by type",
    "Map<RoomType, List<Room>> byType = rooms.stream()",
    "    .collect(Collectors.groupingBy(Room::getType,",
    "        () -> new EnumMap<>(RoomType.class),",
    "        Collectors.toList()));"], size=11)
box(s, 5.95, 5.2, 6.78, 1.6, WHITE, LINE, 0.18)
text(s, 6.2, 5.3, 6.3, 0.3, "util/Validator.java: the server checks every field again", 13, INK, bold=True)
regex = [("phone", "[6-9][0-9]{9}"), ("email", "[^@\\s]+@[^@\\s]+\\.[^@\\s]+"), ("ID proof", "[A-Za-z0-9]{6,20}")]
for i, (k, v) in enumerate(regex):
    y = 5.7 + i * 0.33
    text(s, 6.2, y, 1.3, 0.3, k, 12, MUTED)
    text(s, 7.5, y, 5.0, 0.3, v, 12, SAGE7, MONO, True)

# =============================================================== MANAN: database, JDBC, the rules and closing

# ---------------------------------------------------------------- 12. database
s = slide_base(12, "06  ·  MYSQL", "Three tables, linked by keys",
               "MySQL database hotel_booking: users, rooms and bookings")
diagram(s, DIAG + "02-er.png", 0.6, 2.0, 8.4, 4.54)
cons = [("PRIMARY KEY", "user_id, room_number, booking_id"), ("FOREIGN KEY", "bookings -> users, bookings -> rooms"),
        ("UNIQUE", "one account per email"), ("CHECK", "check_out > check_in, guests >= 1"),
        ("ENUM", "status, role and room category"), ("AUTO_INCREMENT", "booking IDs start at 1001")]
for i, (k, v) in enumerate(cons):
    y = 2.05 + i * 0.75
    text(s, 9.35, y, 3.4, 0.3, k, 13, SAGE7, MONO, True)
    text(s, 9.35, y + 0.3, 3.4, 0.35, v, 13.5, INK)

# ---------------------------------------------------------------- 13. JDBC
s = slide_base(13, "07  ·  JDBC", "Five steps and the full CRUD set",
               "Connection, PreparedStatement and ResultSet: every DAO method follows the same pattern")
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
text(s, 8.5, 5.35, 4.23, 1.45, ["18 PreparedStatements, each closed by try-with-resources.",
                                "Booking and changing dates use a transaction: setAutoCommit(false), commit(), rollback()."],
     13, MUTED, spacing=1.12, after=6)

# ---------------------------------------------------------------- 14. one booking
s = slide_base(14, "08  ·  BUSINESS LOGIC  ·  RESERVATIONS", "One booking, step by step",
               "BookingService.book(): the check and the save happen in one transaction")
diagram(s, DIAG + "04-sequence.png", 0.6, 2.0, 6.1, 4.82)
steps = [("Check the request", "checkDates() and the room's capacity"),
         ("Start a transaction", "con.setAutoCommit(false)"),
         ("Lock the room", "SELECT ... FOR UPDATE: others wait"),
         ("Look for a clash", "Booking.overlaps() on each active booking"),
         ("Save it", "INSERT the booking, then commit()"),
         ("Or undo it", "rollback() and show the BookingException")]
for i, (head, body) in enumerate(steps):
    y = 2.05 + i * 0.79
    number(s, 7.15, y, i + 1, SAGE6 if i < 5 else CLAY)
    text(s, 7.85, y - 0.01, 4.9, 0.35, head, 15.5, INK, bold=True)
    text(s, 7.85, y + 0.32, 4.9, 0.35, body, 13.5, MUTED)

# ---------------------------------------------------------------- 15. double bookings
s = slide_base(15, "08  ·  BUSINESS LOGIC  ·  AVAILABILITY", "One rule stops double bookings",
               "Two stays clash when each one starts before the other one ends")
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
    box(s, x0 + a * dw + dw / 2, y, (b - a) * dw, 0.48, fc, radius=0.24)
    text(s, x0 + a * dw + dw / 2 + 0.15, y + 0.1, 2.6, 0.3, note, 12, tc, bold=True)
code(s, 0.6, 5.2, 7.4, 1.6, [
    "// model/Booking.java",
    "public boolean overlaps(LocalDate in, LocalDate out) {",
    "    return status.holdsRoom()",
    "        && in.isBefore(checkOut) && checkIn.isBefore(out);",
    "}"], size=11.5)
box(s, 8.35, 2.0, 4.38, 4.8, SAGE9, radius=0.22)
text(s, 8.7, 2.3, 3.8, 1.3, "8 to 1", 60, IVORY, HEAD, True)
text(s, 8.7, 3.65, 3.7, 1.4, "8 people pressed Book for room 204 at the same moment. 1 booking was saved; the other 7 were told the room is taken.",
     15, "DCE4DC", spacing=1.15)
text(s, 8.7, 5.35, 3.7, 1.2, ["Why: a transaction plus", [("SELECT ... FOR UPDATE", {"font": MONO, "bold": True, "color": "C9D8C9"})],
                              "locks the room's row while one booking is checked and saved."], 13, "B5C2B7", spacing=1.1)

# ---------------------------------------------------------------- 16. bill and safety
s = slide_base(16, "08  ·  BUSINESS LOGIC  ·  BILLING & SECURITY", "A correct bill, and data kept safe",
               "Charges are worked out in Java; the database only stores the result")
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

# ---------------------------------------------------------------- 17. testing and demo
s = slide_base(17, "09  ·  TESTING & DEMO", "Tested end to end, ready to demo",
               "Real HTTP requests against the real MySQL database, checked row by row")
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
demo = [("Start", "start.sh, or mvnw package cargo:run"),
        ("Book", "Suite 401 for 2 nights as a guest: ₹21,240"),
        ("Clash", "Try the same nights again: refused"),
        ("Workbench", "Run query 4: the new row is in bookings"),
        ("Front desk", "Check Arshpreet in, check Riya out"),
        ("Workbench", "Run it again: statuses and times changed")]
for i, (head, body) in enumerate(demo):
    y = 2.6 + i * 0.7
    number(s, 6.6, y, i + 1, size=0.46)
    text(s, 7.25, y + 0.05, 1.5, 0.35, head, 15, INK, bold=True)
    text(s, 8.75, y + 0.06, 4.0, 0.4, body, 13.5, MUTED)

# ---------------------------------------------------------------- 18. the whole brief, covered
s = slide_base(18, "SUMMARY", "Every part of the brief, in Sagewood",
               "The brief's common project architecture, ticked off, and what we built on top of it")
layers = [("Frontend", "HTML & CSS  ·  slides 6–8", ["Forms", "Dashboard", "Tables", "Buttons", "Navigation"]),
          ("Backend", "Core Java  ·  slides 9–11, 14–16", ["OOP", "Classes and objects", "Business logic", "DSA", "Validation"]),
          ("Connectivity", "JDBC  ·  slide 13", ["Connection", "PreparedStatement", "ResultSet", "CRUD"]),
          ("Database", "MySQL  ·  slide 12", ["Tables", "Relationships", "SQL queries", "Data storage"])]
cw = (12.13 - 3 * 0.25) / 4
for i, (head, sub, items) in enumerate(layers):
    x = 0.6 + i * (cw + 0.25)
    box(s, x, 2.0, cw, 3.2, SURFACE, LINE, 0.2, shade=True)
    text(s, x + 0.28, 2.18, cw - 0.4, 0.4, head, 18, INK, HEAD, True)
    text(s, x + 0.28, 2.58, cw - 0.4, 0.3, sub, 11.5, MUTED)
    for j, it in enumerate(items):
        check_row(s, x + 0.28, 3.05 + j * 0.42, cw - 0.4, it, 13.5)
box(s, 0.6, 5.45, 12.13, 1.37, SAGE9, radius=0.2)
text(s, 0.9, 5.62, 2.2, 0.4, "Beyond the brief", 16, IVORY, HEAD, True)
text(s, 0.9, 6.02, 2.2, 0.6, "built on top, all working today", 11.5, "B5C2B7", spacing=1.05)
extra = [["Front desk login", "Change dates", "Row locking", "Password hashing"],
         ["Room management", "Date calendar", "Phone layouts", "78 automated tests"]]
for r, row in enumerate(extra):
    x = 3.25
    for label in row:
        x += pill(s, x, 5.62 + r * 0.55, label, "34413A", "DCE4DC", 12, h=0.38) + 0.12

# ---------------------------------------------------------------- 19. thank you
s = slide_base(19, None, None, dark=True)
icon(s, "leaf", 0.7, 0.72, 0.56, "light")
text(s, 1.42, 0.78, 4, 0.5, "Sagewood", 24, WHITE, HEAD, True)
text(s, 0.7, 1.75, 7, 1.1, "Thank you", 54, IVORY, HEAD, True)
text(s, 0.7, 2.85, 7, 0.5, "Questions, or the live demo?", 20, "C9D1CA")
text(s, 0.7, 3.55, 7, 0.3, "14 JAVA TOPICS IN ONE PROJECT", 11.5, "9AA79D", bold=True, spc=100)
topics = ["Classes and objects", "Encapsulation", "Inheritance", "Interfaces", "Enums", "Custom exceptions",
          "Collections", "Streams and lambdas", "Generics", "Regex validation", "Date and time API",
          "Servlets and JSP", "JDBC and transactions", "JUnit"]
x, y = 0.7, 3.95
for t in topics:
    wdt = len(t) * 12 * 0.0078 + 0.42
    if x + wdt > 7.75:
        x, y = 0.7, y + 0.5
    pill(s, x, y, t, "34413A", "DCE4DC", 12, w=wdt, h=0.38)
    x += wdt + 0.1
picture(s, IMAGES + "view.jpg", 8.1, 0.55, 4.65, 6.4, radius=0.32, focus=0.5)
text(s, 0.7, 6.2, 6, 0.3, "SUBMITTED BY", 11, "9AA79D", bold=True, spc=100)
text(s, 0.7, 6.5, 7, 0.4, "   ·   ".join(TEAM), 15, WHITE, bold=True)

assert len(prs.slides) == len(SLIDES), "every slide needs its line in viva_content.SLIDES"
prs.save(OUT)
print("saved", OUT, len(prs.slides), "slides")
