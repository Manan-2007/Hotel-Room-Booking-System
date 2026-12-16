"""
Builds the final viva deck (editable PowerPoint).
    python3 build_deck.py        -> ../Sagewood_Final_Viva.pptx

Same look as the evaluation 1 deck and the Synora decks (helpers in sagekit.py): dot-and-number section
labels that follow the teacher's brief, code windows with real code and file names, natively drawn
diagrams and pipelines, counts taken from the project, and a dark textured title and closing slide.
The colours, photos and screenshots are Sagewood's.

Fonts are Arial and Courier New, which every college computer has.
"""
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches

from sagekit import *  # noqa: F401,F403  (palette and drawing helpers)
from sagekit import _box, _runs
from viva_content import HANDOFFS, SLIDES, TEAM

SHOTS = "../screenshots/"
IMAGES = "../../../src/main/webapp/images/"
LEAF = "icons/light-leaf.png"
OUT = "../Sagewood_Final_Viva.pptx"

deck = Deck()
W = deck.W


def speaker_notes(slide, n):
    speaker = SLIDES[n - 1][1]
    s = f"{speaker}: {SLIDES[n - 1][3]}"
    if n in HANDOFFS:
        s += f"\n{speaker}: {HANDOFFS[n]}"
    notes(slide, s)


def page(label, title, lede=None):
    s = deck.slide()
    title_block(s, label, title, lede)
    speaker_notes(s, len(deck.prs.slides))
    return s


def card(s, x, y, w, h, fill=SURFACE, line_=None, radius=0.06, shade=True):
    return rect(s, x, y, w, h, fill=fill, line=line_, radius=min(0.5, radius), shadow_=shade, shalpha=14)


def stat_row(s, x, y, w, h, big, label, sub=None, big_col=SAND):
    card(s, x, y, w, h)
    text(s, x + 0.22, y, 1.05, h, big, 24, big_col, True, anchor=MSO_ANCHOR.MIDDLE)
    if sub:
        text(s, x + 1.3, y + h / 2 - 0.3, w - 1.45, 0.3, label, 13, TEXT, True, font=MONO)
        text(s, x + 1.3, y + h / 2 + 0.02, w - 1.45, 0.3, sub, 10.5, MUTED)
    else:
        text(s, x + 1.3, y, w - 1.45, h, label, 13, TEXT, True, anchor=MSO_ANCHOR.MIDDLE)


def icon_row(s, x, y, w, ic, head, body, fill=SAGE_SOFT, icol=SAGE_DK, d=0.55):
    icon_chip(s, ic, x, y, d, fill, icol)
    text(s, x + d + 0.22, y - 0.02, w - d - 0.22, 0.3, head, 14, TEXT, True)
    text(s, x + d + 0.22, y + 0.29, w - d - 0.22, 0.5, body, 11, MUTED, spacing=1.05)


def number(s, x, y, n, fill=SAGE, d=0.36):
    """A small numbered circle, for "1 in the browser, 2 on the server"."""
    oval(s, x, y, d, fill)
    text(s, x, y, d, d, str(n), 12, "FFFFFF", True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)


def centered_chips(s, y, labels, size=11, gap=0.12, **kw):
    ws = [chip_w(t, size) for t in labels]
    x = (W - sum(ws) - gap * (len(ws) - 1)) / 2
    for t, w in zip(labels, ws):
        chip(s, x, y, t, size=size, w=w, **kw)
        x += w + gap


# =============================================================== ATHARV: opening, the project and its architecture

# ---------------------------------------------------------------- 1. title
s = deck.slide(dark=True)
speaker_notes(s, len(deck.prs.slides))
s.shapes.add_picture(LEAF, Inches(0.7), Inches(0.62), Inches(0.46), Inches(0.46))
text(s, 1.3, 0.64, 4, 0.45, "Sagewood", 20, CREAM, True, anchor=MSO_ANCHOR.MIDDLE)
eyebrow(s, 0.72, 1.55, "Java Programming  ·  Semester 3  ·  Final evaluation", SAND_LT, 11)
tb, tf = _box(s, 0.7, 1.98, 6.0, 1.6, MSO_ANCHOR.TOP)
p = tf.paragraphs[0]
p.line_spacing = 0.95
_runs(p, [("Hotel Room", 42, CREAM, True)])
p = tf.add_paragraph()
p.line_spacing = 0.95
_runs(p, [("Booking", 42, SAND_LT, True), (" System", 42, CREAM, True)])
text(s, 0.7, 3.6, 5.6, 0.75, "A ten-room hill retreat that guests book online and the front desk runs from one dashboard.",
     15, "C9D1CA", spacing=1.15)
x = 0.7
for t in ["HTML5 + CSS3", "Core Java", "Servlets", "JDBC", "MySQL"]:
    x = chip(s, x, 4.55, t, fill=None, tc=CREAM, size=11, line="9AAA9F") + 0.12
eyebrow(s, 0.72, 5.5, "Submitted by", SAND_LT, 10)
text(s, 0.7, 5.85, 6, 0.35, "   ·   ".join(TEAM), 14, CREAM, True)
browser(s, SHOTS + "01-home.jpg", 6.85, 1.15, 5.86, 4.55, "localhost:8081/hotel/", dark=True)
text(s, 6.85, 5.85, 5.86, 0.3, "The Sagewood home page, served by Tomcat from our Java servlets", 10.5, MUTED_D,
     italic=True)

# ---------------------------------------------------------------- 2. the problem
s = page("01 · The problem", "Small hotels still run on a register and a phone",
         "What goes wrong when every booking lives on paper")
probs = [("users", "Double bookings", "Two guests are promised the same room for the same night."),
         ("percent", "Wrong bills", "Nights and GST worked out by hand, so 5% and 18% get mixed up."),
         ("search", "No view of free rooms", "Every question about availability is a phone call to the desk."),
         ("bar-chart-2", "No history, no reports", "Past stays and earnings sit in a notebook, not a database.")]
for i, (ic, head, body) in enumerate(probs):
    x, y = 0.62 + (i % 2) * 3.85, 1.95 + (i // 2) * 1.68
    card(s, x, y, 3.6, 1.48)
    icon_chip(s, ic, x + 0.25, y + 0.26, 0.6, CLAY_SOFT, CLAY)
    text(s, x + 1.05, y + 0.26, 2.4, 0.3, head, 15, TEXT, True)
    text(s, x + 1.05, y + 0.62, 2.4, 0.75, body, 11.5, MUTED, spacing=1.08)
picture(s, IMAGES + "lounge.jpg", 8.45, 1.95, 4.26, 3.16, focus_x=0.45, focus_y=0.5, radius=0.12)
rect(s, 0.62, 5.45, 12.09, 0.78, fill=CLAY_SOFT, line="EBCFC6", radius=0.12)
icon(s, "alert-triangle", 0.92, 5.62, 0.42, CLAY)
rich(s, 1.55, 5.45, 11, 0.78, [("Four everyday problems.  ", 14, CLAY, True),
                                ("Sagewood solves each one with Java Servlets, JDBC and a MySQL database.", 14, TEXT)],
     anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 3. the brief's eight features
s = page("01 · The solution", "All eight features from the brief, each on its own page",
         "The key features in the project description, and where to find them in Sagewood")
feats = [("user", "Customer registration and login", "/register  /login", "Every field checked, password hashed"),
         ("grid", "Display available hotel rooms", "/rooms", "Free rooms first, with photos and prices"),
         ("search", "Search rooms by category", "/rooms?type=SUITE", "Single, Double, Deluxe or Suite"),
         ("calendar", "Check room availability", "/room?no=401", "Any dates; taken nights are refused"),
         ("check-square", "Book and cancel rooms", "/book  /cancel", "Guests can also change their dates"),
         ("clock", "Manage check-in and check-out", "/admin/check-in", "The front desk does it in one click"),
         ("file-text", "Calculate booking charges", "/booking?id=1007", "Nights × rate, plus 5% or 18% GST"),
         ("book-open", "View booking history", "/my-bookings", "Guests see theirs; the desk searches all")]
cw = (12.09 - 3 * 0.25) / 4
for i, (ic, head, url, body) in enumerate(feats):
    x, y = 0.62 + (i % 4) * (cw + 0.25), 1.95 + (i // 4) * 2.42
    card(s, x, y, cw, 2.24)
    icon_chip(s, ic, x + 0.25, y + 0.25, 0.58, SAGE if i % 2 == 0 else SAND)
    tg = f"[{i + 1}]"
    chip(s, x + cw - 0.25 - chip_w(tg, 10.5, MONO), y + 0.3, tg, fill=SAND_SOFT, tc=SAND, size=10.5, font=MONO, h=0.28)
    text(s, x + 0.25, y + 0.98, cw - 0.45, 0.5, head, 13.5, TEXT, True, spacing=1.0)
    text(s, x + 0.25, y + 1.5, cw - 0.4, 0.25, url, 10.5, SAGE_DK, True, font=MONO)
    text(s, x + 0.25, y + 1.78, cw - 0.45, 0.42, body, 11, MUTED, spacing=1.0)

# ---------------------------------------------------------------- 4. evaluation 1 -> final
s = page("01 · Evaluation 1 → final", "From a terminal program to a website",
         "Same hotel, same rules: what we kept from the first evaluation and what we replaced")
menu = [[("$ ", C_COM), ("java Main", C_DEF)],
        [("   >> Loaded 4 saved booking(s) from bookings.txt", C_COM)],
        [("#  MAIN MENU", C_KEY)]]
for n_, t in [(1, "View all rooms"), (2, "Check room availability"), (3, "Book a room"), (4, "Cancel a booking"),
              (5, "View a bill"), (6, "List all bookings")]:
    menu.append([("#  ", C_DEF), (f"[{n_}]", C_STR), (f"  {t}", C_DEF)])
menu.append([("Enter your choice: ", C_DEF), ("3", C_STR)])
bottom = code_panel(s, 0.62, 1.95, 5.75, menu, size=10.5, title="Terminal — java Main")
browser(s, SHOTS + "01-home.jpg", 6.96, 1.95, 5.75, bottom - 1.95, "localhost:8081/hotel/")
chevron(s, 6.5, (1.95 + bottom) / 2, 0.3, SAND)
chip(s, 0.62, bottom + 0.15, "EVALUATION 1", fill=INK, tc=CREAM, size=10)
text(s, 2.05, bottom + 0.15, 4.3, 0.34, "console app · bookings.txt · 10 files", 10.5, MUTED, font=MONO,
     anchor=MSO_ANCHOR.MIDDLE)
chip(s, 6.96, bottom + 0.15, "FINAL", fill=SAGE, tc="FFFFFF", size=10)
text(s, 7.86, bottom + 0.15, 4.8, 0.34, "web app · MySQL · 33 classes · 14 pages", 10.5, MUTED, font=MONO,
     anchor=MSO_ANCHOR.MIDDLE)
y = bottom + 0.7
card(s, 0.62, y, 5.75, 6.85 - y)
text(s, 0.87, y + 0.18, 5, 0.3, "Kept: the rules", 13, TEXT, True)
x = 0.87
for t in ["RoomType", "overlaps()", "BookingException"]:
    x = chip(s, x, y + 0.58, t, size=10.5, font=MONO) + 0.12
chip(s, 0.87, y + 1.0, "nights × rate + GST", size=10.5, font=MONO)
card(s, 6.96, y, 5.75, 6.85 - y)
text(s, 7.21, y + 0.18, 5, 0.3, "Replaced: how it runs", 13, TEXT, True)
swaps = [("Scanner menu", "14 JSP pages"), ("bookings.txt", "MySQL via JDBC"), ("10 files", "33 classes"),
         ("1 user", "guests + front desk")]
for i, (a, b) in enumerate(swaps):
    xx, yy = 7.21 + (i % 2) * 2.75, y + 0.6 + (i // 2) * 0.42
    rich(s, xx, yy, 2.7, 0.3, [(a, 11, MUTED, False, MONO), ("  →  ", 11, SAND, True), (b, 11, TEXT, True)])

# ---------------------------------------------------------------- 5. tech stack
s = page("02 · Architecture · Tech stack", "The brief's stack, joined by Java Servlets",
         "HTML and CSS, Core Java, JDBC and MySQL: a simple Servlet + JDBC design with no framework")
cols = [("monitor", "Browser", SAGE, [("HTML5 + CSS3", "14 JSP pages, one stylesheet"),
                                      ("JSP + JSTL", "c:forEach loops, c:out escaping"),
                                      ("app.js (optional)", "the date calendar and animations")]),
        ("server", "Tomcat 10.1", SAND, [("Java Servlets", "16 servlets and 1 filter"),
                                         ("Core Java", "BookingService holds every rule"),
                                         ("Maven + Cargo", "./start.sh builds and runs it")]),
        ("database", "MySQL 9", SAGE_DK, [("JDBC", "MySQL Connector/J 9.7"),
                                          ("PreparedStatement", "18 of them, no SQL injection"),
                                          ("3 tables", "users, rooms, bookings")])]
cw = (12.09 - 2 * 0.5) / 3
for i, (ic, head, fill, rows) in enumerate(cols):
    x = 0.62 + i * (cw + 0.5)
    card(s, x, 1.95, cw, 3.95)
    icon_chip(s, ic, x + 0.25, 2.2, 0.62, fill, shadow_=True)
    text(s, x + 1.05, 2.2, cw - 1.2, 0.62, head, 17, TEXT, True, anchor=MSO_ANCHOR.MIDDLE)
    line(s, x + 0.25, 3.05, x + cw - 0.25, 3.05, MIST, 1)
    for j, (a, b) in enumerate(rows):
        text(s, x + 0.25, 3.25 + j * 0.86, cw - 0.5, 0.3, a, 13.5, TEXT, True)
        text(s, x + 0.25, 3.56 + j * 0.86, cw - 0.5, 0.3, b, 11, MUTED)
    if i < 2:
        chevron(s, x + cw + 0.13, 3.92, 0.24, SAND_LT)
rect(s, 0.62, 6.12, 12.09, 0.66, fill=INK, radius=0.15)
rich(s, 0.92, 6.12, 11.6, 0.66, [("One request, three layers   ", 13, CREAM, True),
                                  ("the servlet reads it, JDBC asks MySQL, a JSP page sends back the HTML", 12.5,
                                   MUTED_D)], anchor=MSO_ANCHOR.MIDDLE)

# ---------------------------------------------------------------- 6. project structure
s = page("02 · Architecture · Project structure", "33 classes in five packages, one job each",
         "Core Java on the server, split the way the brief's layers are")
card(s, 0.62, 1.95, 7.75, 4.85)
tree(s, 0.95, 2.18, "src/main/java/com/hotel/", [
    ("model/", "plain objects", True, [("Booking.java", "one stay + its bill", False),
                                        ("Room.java", "number, type, price", False),
                                        ("RoomType.java", "enum: 4 room types", False),
                                        ("BookingStatus.java", "enum: 4 statuses", False)]),
    ("dao/", "all the SQL", True, [("DBConnection.java", "opens connections", False),
                                    ("BookingDAO.java", "bookings: CRUD + search", False)]),
    ("service/", "the hotel's rules", True, [("BookingService.java", "book, cancel, check in/out", False),
                                             ("BookingException.java", "our checked exception", False)]),
    ("web/", "one servlet per page", True, [("BaseServlet.java", "parent of all 16 servlets", False),
                                            ("AuthFilter.java", "login + front desk check", False)]),
    ("util/", "helpers", True, [("Validator.java", "regex checks", False),
                                ("PasswordUtil.java", "salted PBKDF2 hashes", False)])],
     size=11, lh=1.24, w=7.3)
stat_row(s, 8.7, 1.95, 4.01, 0.82, "33", ".java files", "2,429 lines of Java")
stat_row(s, 8.7, 2.92, 4.01, 0.82, "14", "JSP pages", "+ 8 shared fragments")
stat_row(s, 8.7, 3.89, 4.01, 0.82, "0", "frameworks", "no Spring, as the brief says")
eyebrow(s, 8.72, 4.95, "To run it", SAND, 10)
code_panel(s, 8.7, 5.28, 4.01, [[("$ ", C_COM), ("./start.sh", C_DEF)],
                                [("  # Maven builds, Tomcat starts,", C_COM)],
                                [("  # the browser opens the site", C_COM)]], size=10.5, title="Terminal")

# ---------------------------------------------------------------- 7. servlets and JSP
s = page("02 · Architecture · Servlets & JSP", "From a click to a page",
         "The brief's design: a Servlet takes the browser's request, a JSP page sends back the HTML")
flow(s, [("monitor", "Browser", "GET /rooms"), ("shield", "AuthFilter", "doFilter()"),
         ("server", "RoomsServlet", "doGet()"), ("database", "RoomDAO", "findAll()"),
         ("file-text", "rooms.jsp", "<c:forEach>")], 0.9, 1.95, 11.5)
code_panel(s, 0.62, 3.6, 6.95, [
    "@WebServlet(\"/rooms\")",
    "public class RoomsServlet extends BaseServlet {",
    "  protected void doGet(HttpServletRequest req, ...) {",
    "    LocalDate in = dateParam(req, \"checkIn\", today);",
    "    List<Room> rooms = roomDAO.findAll();",
    "    req.setAttribute(\"rooms\", rooms);",
    "    show(req, resp, \"rooms\");  // forwards to rooms.jsp",
    "  }",
    "}"], size=10.5, title="web/RoomsServlet.java (trimmed)")
code_panel(s, 7.85, 3.6, 4.86, [
    "<c:forEach items=\"${rooms}\" var=\"r\">",
    "  <article>Room ${r.number}</article>",
    "</c:forEach>"], size=10.5, title="WEB-INF/views/rooms.jsp")
rect(s, 7.85, 5.25, 4.86, 1.4, fill=SAGE_SOFT, radius=0.08)
for i, (big, lab) in enumerate([("16", "servlets"), ("1", "filter"), ("14", "JSP pages"), ("22", "c:forEach")]):
    xx = 7.85 + i * 1.215
    text(s, xx, 5.42, 1.215, 0.5, big, 22, SAGE_DK, True, align=PP_ALIGN.CENTER)
    text(s, xx, 5.98, 1.215, 0.4, lab, 10.5, MUTED, font=MONO, align=PP_ALIGN.CENTER)

# =============================================================== ARSHPREET: frontend and Core Java

# ---------------------------------------------------------------- 8. frontend: HTML
s = page("03 · Frontend · HTML5", "Forms, a dashboard, tables, buttons and navigation",
         "The five frontend parts the brief names, counted in our 14 JSP pages")
browser(s, SHOTS + "10-admin-dashboard.jpg", 0.62, 1.95, 7.0, 4.15, "localhost:8081/hotel/admin")
tag(s, 6.25, 2.5, "admin.jsp")
x = chip(s, 0.62, 6.35, "required", size=10.5, font=MONO) + 0.1
x = chip(s, x, 6.35, 'type="email"', size=10.5, font=MONO) + 0.15
text(s, x, 6.35, 3.5, 0.34, "in the browser first, then again in Java", 11, MUTED, anchor=MSO_ANCHOR.MIDDLE)
html = [("20", "<form>", "login, register, booking, rooms, filters"),
        ("48", "<input>", "25 required, 9 maxlength, 8 date min"),
        ("6", "<table>", "bookings, rooms, bills, the dashboard"),
        ("26", "<button>", "primary, secondary and danger styles"),
        ("4", "<nav>", "guest header, desk sidebar, filter tabs")]
for i, (big, tg, desc) in enumerate(html):
    stat_row(s, 7.95, 1.95 + i * 0.97, 4.76, 0.84, big, tg, desc)

# ---------------------------------------------------------------- 9. frontend: CSS
s = page("03 · Frontend · CSS3", "One stylesheet, every screen",
         "css/style.css: 849 lines written by hand, with the sage palette as CSS variables")
bottom = code_panel(s, 0.62, 1.95, 5.75, [
    ":root {",
    "  --sage:  #6B7F6E;   --moss:  #A7B8A7;",
    "  --mist:  #D9E1D9;   --ivory: #F4EFE8;",
    "  --sand:  #C9BDAF;",
    "}",
    ".room-grid { display: grid;",
    "  grid-template-columns: repeat(3, 1fr); }",
    "@media (max-width: 640px) {",
    "  .room-grid { grid-template-columns: 1fr; } }"], size=10.5, title="css/style.css (trimmed)")
for i, hx in enumerate(["6B7F6E", "A7B8A7", "D9E1D9", "F4EFE8", "C9BDAF"]):
    oval(s, 4.35 + i * 0.36, 2.12, 0.26, hx, line="8E9A90")
text(s, 0.62, bottom + 0.2, 5, 0.3, "Counted in style.css", 12, TEXT, True)
bars = [("display:flex", 55), ("display:grid", 43), ("transition", 34), ("@keyframes", 25), ("var(--…)", 409),
        ("@media", 5)]
for i, (lab, n_) in enumerate(bars):
    xx, yy = 0.62 + (i % 2) * 2.95, bottom + 0.6 + (i // 2) * 0.36
    text(s, xx, yy, 1.3, 0.25, lab, 10, TEXT, font=MONO, anchor=MSO_ANCHOR.MIDDLE)
    rect(s, xx + 1.3, yy + 0.07, 1.05, 0.12, fill=SAGE_SOFT, radius=0.5)
    rect(s, xx + 1.3, yy + 0.07, max(0.06, 1.05 * min(1, n_ / 60)), 0.12, fill=SAGE if i % 2 == 0 else SAND,
         radius=0.5)
    text(s, xx + 2.42, yy, 0.5, 0.25, str(n_), 10, MUTED, anchor=MSO_ANCHOR.MIDDLE)
browser(s, SHOTS + "04-room.jpg", 6.72, 1.95, 5.99, 3.95, "localhost:8081/hotel/room?no=401")
rect(s, 11.0, 3.2, 1.7, 3.45, fill=SURFACE, radius=0.1, shadow_=True, shalpha=26)
picture(s, SHOTS + "15-mobile-room.jpg", 11.06, 3.26, 1.58, 3.33, focus_y=0.2, radius=0.1)
tag(s, 7.55, 6.27, "@media (max-width: 640px)")
text(s, 6.72, 6.65, 4.2, 0.3, "app.js is optional: the calendar and motion only", 10.5, MUTED, italic=True)

# ---------------------------------------------------------------- 10. how the classes work together
s = page("04 · Core Java · Classes", "How the classes work together",
         "One booking request, class by class: each class has one job")


def cls(x, y, w, h, name, desc, fill=SURFACE, line_=MIST, dark=False):
    rect(s, x, y, w, h, fill=fill, line=line_, radius=0.08, shadow_=True, shalpha=14)
    text(s, x, y + h / 2 - 0.3, w, 0.3, name, 13, CREAM if dark else TEXT, True, font=MONO, align=PP_ALIGN.CENTER)
    text(s, x, y + h / 2 + 0.02, w, 0.3, desc, 10, MUTED_D if dark else MUTED, align=PP_ALIGN.CENTER)


def call(x1, y1, x2, y2, label=None, lx=None, ly=None, color=SAND, w=1.4):
    line(s, x1, y1, x2, y2, color, 1.5, head=True)
    if label:
        text(s, lx, ly, w, 0.25, label, 9.5, color, font=MONO, align=PP_ALIGN.CENTER)


row_y, row_h = 3.15, 0.9
cy = row_y + row_h / 2
A, B, C, D, M = (0.62, 1.8), (3.19, 2.0), (5.96, 2.3), (9.03, 1.9), (11.7, 1.01)   # (x, width)
cls(A[0], row_y, A[1], row_h, "AuthFilter", "logged in? desk?")
cls(B[0], row_y, B[1], row_h, "BookServlet", "reads the form", INK, None, True)
cls(C[0], row_y, C[1], row_h, "BookingService", "the rules")
cls(D[0], row_y, D[1], row_h, "BookingDAO", "the SQL")
can = s.shapes.add_shape(MSO_SHAPE.CAN, Inches(M[0]), Inches(row_y - 0.1), Inches(M[1]), Inches(1.1))
can.fill.solid(); can.fill.fore_color.rgb = rgb(SAND_SOFT); can.line.color.rgb = rgb(SAND); can.shadow.inherit = False
text(s, M[0], row_y + 0.35, M[1], 0.3, "MySQL", 11, SAND, True, font=MONO, align=PP_ALIGN.CENTER)
for (x1, w1), (x2, _), lab in [(A, B, "doFilter"), (B, C, "book()"), (C, D, "insert()"), (D, M, "JDBC")]:
    call(x1 + w1, cy, x2, cy, lab, x1 + w1, cy - 0.3, w=x2 - x1 - w1)
bx = B[0] + B[1] / 2
cls(B[0], 1.95, B[1], 0.62, "BaseServlet", "extends HttpServlet", SAGE_SOFT, SAGE_LT)
line(s, bx, row_y, bx, 2.57, SAGE, 1.5, head=True)
text(s, bx + 0.1, 2.68, 1.2, 0.25, "extends", 9.5, SAGE, font=MONO)
text(s, B[0] + B[1] + 0.2, 2.03, 3.4, 0.45, "all 16 servlets extend it:\nshow(), redirect(), flash()", 10, MUTED,
     spacing=1.05)
cls(B[0], 4.62, B[1], 0.7, "Validator", "regex checks")
line(s, bx, row_y + row_h, bx, 4.62, SAND, 1.5, head=True)
text(s, 1.55, 4.2, bx - 1.65, 0.25, "isValidPhone()", 9.5, SAND, font=MONO, align=PP_ALIGN.RIGHT)
ex = C[0] + C[1] / 2
cls(C[0], 4.62, C[1], 0.7, "BookingException", "a rule was broken", CLAY_SOFT, CLAY)
call(ex, row_y + row_h, ex, 4.62, "throws", ex + 0.08, 4.2, CLAY, w=0.8)
line(s, C[0], 4.97, B[0] + B[1], row_y + row_h, CLAY, 1.5, head=True, dash="dash")
text(s, B[0] + B[1] + 0.05, 5.0, 0.72, 0.45, "caught,\nshown", 9.5, CLAY, font=MONO, spacing=1.0)
rect(s, B[0], 5.72, D[0] + D[1] - B[0], 1.08, fill=SURFACE, line=SAGE_LT, radius=0.08, dash="dash")
text(s, B[0] + 0.23, 5.84, 7.4, 0.3, "model/  plain objects passed between every layer", 11.5, SAGE_DK, True, font=MONO)
x = B[0] + 0.23
for t in ["Booking", "Room", "User", "RoomType", "BookingStatus"]:
    x = chip(s, x, 6.27, t, size=10.5, font=MONO) + 0.12
text(s, 11.15, 5.8, 1.6, 0.9, "sand: calls\nclay: errors\ngreen: extends", 10, MUTED, font=MONO, spacing=1.2)

# ---------------------------------------------------------------- 11. OOP
s = page("04 · Core Java · OOP", "The OOP ideas from class, in our code",
         "Every idea below is in a file you can open during the viva")
code_panel(s, 0.62, 1.95, 6.6, [
    "public class Booking {",
    "    private int id;",
    "    private final Room room;           // set once",
    "    private final LocalDate checkIn;",
    "    private BookingStatus status = BookingStatus.BOOKED;",
    "",
    "    public long getNights() {",
    "        return ChronoUnit.DAYS.between(checkIn, checkOut);",
    "    }",
    "}",
    "",
    "public enum BookingStatus {",
    "    BOOKED(\"Confirmed\"), CHECKED_IN(\"Checked in\"), ...;",
    "    public boolean holdsRoom() {",
    "        return this == BOOKED || this == CHECKED_IN;",
    "    }",
    "}"], size=10.5, title="model/Booking.java  ·  model/BookingStatus.java (trimmed)")
oop = [("lock", "Encapsulation", "Private fields with getters; the bill is worked out inside Booking"),
       ("layers", "Inheritance", "16 servlets extend BaseServlet, which extends HttpServlet"),
       ("git-branch", "Interface", "AuthFilter implements Filter; Tomcat calls its doFilter()"),
       ("hash", "Enums with methods", "RoomType and BookingStatus carry labels and methods"),
       ("alert-triangle", "Custom exception", "BookingException extends Exception, so callers must catch it")]
for i, (ic, head, body) in enumerate(oop):
    icon_row(s, 7.6, 2.0 + i * 0.92, 5.11, ic, head, body)

# ---------------------------------------------------------------- 12. collections: ArrayList and HashSet
s = page("04 · Core Java · Collections", "ArrayList for rooms, HashSet for taken rooms",
         "The same idea as evaluation 1, but now the lists are filled from MySQL")
text(s, 0.62, 1.95, 5.9, 0.35, "ArrayList<Room>", 17, SAGE_DK, True, font=MONO)
text(s, 0.62, 2.35, 5.9, 0.3, "Rooms come back from MySQL in order: a list we loop through.", 12, MUTED)
code_panel(s, 0.62, 2.8, 5.9, [
    "// each row of the ResultSet becomes a Room",
    "List<Room> rooms = new ArrayList<>();",
    "while (rs.next()) rooms.add(mapRoom(rs));",
    "return rooms;"], size=11, title="dao/RoomDAO.java", h=1.95)
text(s, 6.81, 1.95, 5.9, 0.35, "HashSet<Integer>", 17, SAND, True, font=MONO)
text(s, 6.81, 2.35, 5.9, 0.3, "Is room 301 taken on your dates? One lookup, no loop.", 12, MUTED)
code_panel(s, 6.81, 2.8, 5.9, [
    "Set<Integer> taken = new HashSet<>();",
    "for (Booking b : bookingDAO.findActive())",
    "    if (b.overlaps(in, out))",
    "        taken.add(b.getRoom().getNumber());"], size=11, title="service/BookingService.java", h=1.95)
card(s, 0.62, 5.0, 12.09, 1.8)
text(s, 0.9, 5.17, 6, 0.3, "Sorting with a Comparator", 14, TEXT, True)
x = 8.55
for t in ["49 List<>", "7 Set<>", "28 Map<>"]:
    x = chip(s, x, 5.14, t, fill=SAND_SOFT, tc=SAND, size=10.5, font=MONO) + 0.12
text(s, 0.9, 5.62, 11.6, 0.3,
     "rooms.sort(Comparator.comparing((Room r) -> taken.contains(r.getNumber())).thenComparing(Room::getNumber));",
     11, SAGE_DK, True, font=MONO)
text(s, 0.9, 6.05, 11.5, 0.6, "Free rooms first (false sorts before true), then by room number. "
     "Room::getNumber is a method reference: a short lambda.", 11.5, MUTED, spacing=1.08)

# ---------------------------------------------------------------- 13. maps and streams
s = page("04 · Core Java · Maps & streams", "A map for each job",
         "Key-to-value lookups, each one picked for the order it keeps")
maps = [("TreeMap<Integer, List<Room>>", SAGE_DK, "The front desk's key rack: rooms by floor, top floor first",
         "{4=[401], 3=[301, 302], …}", "web/BaseServlet.java",
         ["Map<Integer, List<Room>> floors = new TreeMap<>(Comparator.reverseOrder());",
          "for (Room r : rooms)",
          "    floors.computeIfAbsent(r.getFloor(), f -> new ArrayList<>()).add(r);"]),
        ("EnumMap<RoomType, List<Room>>", SAND, "Home page: rooms grouped by type, in the enum's order",
         "{SINGLE=[101, 102, 103], …}", "web/HomeServlet.java",
         ["Map<RoomType, List<Room>> byType = rooms.stream()",
          "    .collect(Collectors.groupingBy(Room::getType,",
          "        () -> new EnumMap<>(RoomType.class), Collectors.toList()));"]),
        ("HashMap<Integer, Integer>", SAGE_DK, "Bookings per room, from one GROUP BY query",
         "{101=2, 102=1, …}", "dao/RoomDAO.java",
         ["Map<Integer, Integer> counts = new HashMap<>();",
          "while (rs.next())",
          "    counts.put(rs.getInt(\"room_number\"), rs.getInt(\"total\"));"])]
for i, (head, col, desc, result, fname, lines) in enumerate(maps):
    y = 1.95 + i * 1.6
    text(s, 0.62, y + 0.05, 3.75, 0.3, head, 12.5, col, True, font=MONO)
    text(s, 0.62, y + 0.42, 3.55, 0.5, desc, 11.5, MUTED, spacing=1.05)
    text(s, 0.62, y + 0.98, 3.7, 0.25, result, 10, TEXT, font=MONO)
    code_panel(s, 4.5, y, 8.21, lines, size=10.5, title=fname, h=1.42)
text(s, 0.62, 6.8, 12, 0.3, "Streams elsewhere: groupingBy, partitioningBy, filter and count — 19 stream() calls in all",
     10.5, MUTED, italic=True)

# ---------------------------------------------------------------- 14. validation
s = page("04 · Core Java · Validation", "Every input is checked twice",
         "The browser checks first, for speed; Java checks again, because anyone can skip the browser")
number(s, 0.62, 1.95, 1, SAGE)
text(s, 1.12, 1.95, 5, 0.36, "In the browser: HTML5 attributes", 14, TEXT, True, anchor=MSO_ANCHOR.MIDDLE)
code_panel(s, 0.62, 2.45, 5.9, [
    "<input type=\"email\" name=\"email\"",
    "       maxlength=\"100\" required>",
    "<input type=\"tel\" name=\"phone\" maxlength=\"10\"",
    "       inputmode=\"numeric\" required>",
    "<input type=\"date\" name=\"checkIn\" min=\"${today}\" required>"], size=10.5,
    title="views/register.jsp  ·  views/room.jsp (trimmed)")
x = 0.62
for t in ["25 required", "9 maxlength", "8 date min"]:
    x = chip(s, x, 4.38, t, size=10.5, font=MONO) + 0.12
picture(s, "img/date-error-crop.jpg", 0.62, 4.9, 5.9, 1.45, radius=0.08, line=MIST)
text(s, 0.62, 6.45, 5.9, 0.4, "rooms.jsp: 19 Dec → 17 Dec gets through the browser, and Java refuses it",
     10.5, MUTED, italic=True)
number(s, 6.81, 1.95, 2, SAND)
text(s, 7.31, 1.95, 5, 0.36, "On the server: Validator + a map of errors", 14, TEXT, True, anchor=MSO_ANCHOR.MIDDLE)
bottom = code_panel(s, 6.81, 2.45, 5.9, [
    "Map<String, String> errors = new LinkedHashMap<>();",
    "if (!Validator.isValidPhone(phone))",
    "    errors.put(\"phone\", \"Enter a 10-digit mobile…\");",
    "if (!Validator.isValidEmail(email))",
    "    errors.put(\"email\", \"Enter an email like…\");",
    "if (errors.isEmpty()) { /* save the account */ }"], size=10.5, title="web/RegisterServlet.java (trimmed)")
code_panel(s, 6.81, bottom + 0.2, 5.9, [
    "public static boolean isValidPhone(String s) {",
    "    return s != null && s.matches(\"[6-9][0-9]{9}\");",
    "}   // also isValidName, isValidEmail, isValidIdProof"], size=10.5, title="util/Validator.java")
text(s, 6.81, 6.45, 5.9, 0.4, "A LinkedHashMap keeps the messages in form order, so each shows under its own box.",
     10.5, MUTED, italic=True, spacing=1.05)

# =============================================================== MANAN: database, JDBC, the rules and closing

# ---------------------------------------------------------------- 15. database
s = page("05 · MySQL", "Three tables, linked by keys",
         "Database hotel_booking: every booking points to one guest and one room")


def table(x, w, name, cols, head_fill=SAGE_DK, more=None):
    rh, top = 0.27, 1.95
    n_ = len(cols) + (1 if more else 0)
    h = 0.44 + n_ * rh + 0.12
    rect(s, x, top, w, h, fill=SURFACE, line=MIST, radius=0.05, shadow_=True, shalpha=14)
    rect(s, x, top, w, 0.44, fill=head_fill, radius=0.18)
    rect(s, x, top + 0.25, w, 0.19, fill=head_fill)
    text(s, x + 0.2, top, w - 0.4, 0.44, name, 12.5, CREAM, True, font=MONO, anchor=MSO_ANCHOR.MIDDLE)
    rows = {}
    for i, (col, typ, key) in enumerate(cols):
        yy = top + 0.5 + i * rh
        rows[col] = yy + rh / 2
        if key:
            chip(s, x + 0.15, yy + 0.04, key, fill=SAND_SOFT if key == "PK" else SAGE_SOFT,
                 tc=SAND if key == "PK" else SAGE_DK, size=8, font=MONO, h=0.2, w=0.36)
        text(s, x + 0.6, yy, w - 1.9, rh, col, 10.5, TEXT, bool(key), font=MONO, anchor=MSO_ANCHOR.MIDDLE)
        text(s, x + w - 1.4, yy, 1.25, rh, typ, 9, MUTED, font=MONO, anchor=MSO_ANCHOR.MIDDLE, align=PP_ALIGN.RIGHT)
    if more:
        text(s, x + 0.6, top + 0.5 + len(cols) * rh, w - 0.8, rh, more, 9.5, MUTED, italic=True,
             anchor=MSO_ANCHOR.MIDDLE)
    return rows


users = table(0.62, 3.45, "users", [("user_id", "INT", "PK"), ("full_name", "VARCHAR(60)", ""),
                                     ("email", "VARCHAR(100)", "UQ"), ("phone", "CHAR(10)", ""),
                                     ("id_proof", "VARCHAR(20)", ""), ("password_hash", "VARCHAR(100)", ""),
                                     ("role", "ENUM", ""), ("created_at", "DATETIME", "")])
books = table(4.62, 4.05, "bookings", [("booking_id", "INT", "PK"), ("user_id", "INT", "FK"),
                                        ("room_number", "INT", "FK"), ("check_in", "DATE", ""),
                                        ("check_out", "DATE", ""), ("guests", "INT", ""),
                                        ("price_per_night", "DECIMAL", ""), ("total_amount", "DECIMAL", ""),
                                        ("status", "ENUM", "")], INK, "+ booked_at and 3 more times")
rooms = table(9.26, 3.45, "rooms", [("room_number", "INT", "PK"), ("category", "ENUM", ""),
                                     ("price_per_night", "DECIMAL", ""), ("capacity", "INT", ""),
                                     ("bed_type", "VARCHAR(40)", ""), ("view_type", "VARCHAR(30)", ""),
                                     ("amenities", "VARCHAR(200)", "")], SAGE_DK, "+ 3 more columns")
line(s, 4.07, users["user_id"], 4.62, books["user_id"], SAND, 1.5, head=True)
text(s, 4.12, users["user_id"] + 0.02, 0.3, 0.25, "1", 10, SAND, True)
text(s, 4.4, books["user_id"] - 0.3, 0.3, 0.25, "n", 10, SAND, True)
line(s, 9.26, rooms["room_number"], 8.67, books["room_number"], SAND, 1.5, head=True)
text(s, 9.05, rooms["room_number"] + 0.02, 0.3, 0.25, "1", 10, SAND, True)
text(s, 8.72, books["room_number"] - 0.3, 0.3, 0.25, "n", 10, SAND, True)
cons = [("PRIMARY KEY", "one per table"), ("FOREIGN KEY", "bookings → users, rooms"),
        ("UNIQUE", "one account per email"), ("CHECK", "check_out > check_in"),
        ("ENUM", "status, role, category"), ("AUTO_INCREMENT", "booking IDs from 1001")]
cw = 12.09 / 6
for i, (k, v) in enumerate(cons):
    xx = 0.62 + i * cw
    chip(s, xx, 5.78, k, fill=INK, tc=CREAM, size=10, font=MONO, h=0.32)
    text(s, xx, 6.2, cw - 0.1, 0.5, v, 10.5, MUTED, spacing=1.05)

# ---------------------------------------------------------------- 16. JDBC
s = page("06 · JDBC", "Five steps and the full CRUD set",
         "Connection, PreparedStatement, ResultSet: every DAO method follows the same pattern")
flow(s, [("tool", "Load the driver", "Class.forName()"), ("zap", "Connect", "DriverManager"),
         ("edit-3", "Prepare the SQL", "prepareStatement(?)"), ("activity", "Run it", "executeQuery()"),
         ("layers", "Read the rows", "ResultSet → Room")], 0.9, 1.95, 11.5)
code_panel(s, 0.62, 3.6, 6.95, [
    "String sql = \"SELECT * FROM rooms WHERE room_number = ?\";",
    "try (Connection con = DBConnection.getConnection();",
    "     PreparedStatement ps = con.prepareStatement(sql)) {",
    "    ps.setInt(1, number);             // fills the ?",
    "    try (ResultSet rs = ps.executeQuery()) {",
    "        return rs.next() ? mapRoom(rs) : null;",
    "    }",
    "}"], size=10.5, title="dao/RoomDAO.java")
crud = [("CRUD", "SQL", "Where in Sagewood"), ("Create", "INSERT", "booking, account, room"),
        ("Read", "SELECT", "rooms, bills, history"), ("Update", "UPDATE", "check-in/out, new dates"),
        ("Delete", "DELETE", "a room never booked")]
widths = [0.95, 1.05, 2.86]
for r, row in enumerate(crud):
    yy = 3.6 + r * 0.5
    rect(s, 7.85, yy, 4.86, 0.5, fill=INK if r == 0 else (SURFACE if r % 2 else "FBF9F5"),
         line=None if r == 0 else MIST, radius=None)
    xx = 7.85
    for c, val in enumerate(row):
        text(s, xx + 0.14, yy, widths[c] - 0.1, 0.5, val, 11 if c else 11.5,
             CREAM if r == 0 else (SAGE_DK if c == 1 else TEXT), r == 0 or c == 0,
             font=MONO if (c == 1 and r) else BODY, anchor=MSO_ANCHOR.MIDDLE)
        xx += widths[c]
text(s, 7.85, 6.2, 4.86, 0.5, "18 PreparedStatements, each closed for us by try-with-resources.", 11, MUTED,
     spacing=1.05)

# ---------------------------------------------------------------- 17. one booking
s = page("07 · Business logic · Reservations", "One booking, step by step",
         "BookingService.book(): the check and the save happen in one transaction")
flow(s, [("calendar", "Check", "checkDates()"), ("lock", "Begin", "setAutoCommit(false)"),
         ("shield", "Lock the room", "FOR UPDATE"), ("search", "Find a clash", "overlaps()"),
         ("database", "Save", "insert, commit()"), ("alert-triangle", "Or undo", "rollback()", CLAY)],
     0.9, 1.95, 11.5, sub=10)
code_panel(s, 0.62, 3.6, 7.65, [
    "try (Connection con = DBConnection.getConnection()) {",
    "    con.setAutoCommit(false);           // start a transaction",
    "    try {",
    "        bookingDAO.lockRoom(con, roomNumber);  // FOR UPDATE",
    "        for (Booking other : bookingDAO.findActiveForRoom(con, roomNumber))",
    "            if (other.overlaps(in, out)) throw new BookingException(...);",
    "        booking.setId(bookingDAO.insert(con, booking));",
    "        con.commit();",
    "    } catch (BookingException | SQLException e) {",
    "        con.rollback();",
    "        throw e;",
    "    }",
    "}"], size=10, title="service/BookingService.java (trimmed)")
text(s, 8.6, 3.6, 4.1, 0.3, "What the guest sees", 13, TEXT, True)
rect(s, 8.6, 4.05, 4.11, 1.0, fill=SAGE_SOFT, line=SAGE_LT, radius=0.1)
icon(s, "check-circle", 8.8, 4.2, 0.32, SAGE_DK)
text(s, 9.25, 4.15, 3.35, 0.8, "Room 401 is booked. Your booking ID is 1010.", 11.5, SAGE_DK, True, spacing=1.05)
rect(s, 8.6, 5.2, 4.11, 1.25, fill=CLAY_SOFT, line="EBCFC6", radius=0.1)
icon(s, "alert-triangle", 8.8, 5.35, 0.32, CLAY)
text(s, 9.25, 5.3, 3.35, 1.1, "Room 401 is already booked on some of those nights. Pick another room or other dates.",
     11.5, CLAY, True, spacing=1.05)
text(s, 8.6, 6.55, 4.1, 0.3, "the message is e.getMessage()", 10, MUTED, font=MONO)

# ---------------------------------------------------------------- 18. our own exception
s = page("07 · Robust code · Exceptions", "Our own exception: BookingException",
         "A broken rule becomes a clear message for the guest, never a crash")
code_panel(s, 0.62, 1.95, 7.3, [
    "public class BookingException extends Exception {",
    "    public BookingException(String message) {",
    "        super(message);",
    "    }",
    "}",
    "// BookingService.java - a rule is broken: throw",
    "if (in.isBefore(today))",
    "    throw new BookingException(\"Check-in can't be in the past.\");",
    "",
    "// BookServlet.java - catch it and show the reason",
    "try {",
    "    Booking booking = service.book(user, roomNumber, in, out, guests);",
    "} catch (BookingException e) {",
    "    flashError(req, e.getMessage());   // a red notice",
    "}"], size=10.5, title="BookingException.java  ·  BookingService.java  ·  BookServlet.java")
text(s, 8.25, 1.98, 4.46, 0.35, "Checked exception", 16, TEXT, True)
text(s, 8.25, 2.38, 4.46, 0.8, "It extends Exception, so the compiler forces every caller of book(), cancel(), "
     "checkIn() and checkOut() to handle it.", 11.5, MUTED, spacing=1.1)
eyebrow(s, 8.27, 3.32, "Messages it carries", SAND, 10)
fails = [("Check-in can't be in the past.", None),
         ("Check-out must be at least one", "day after check-in."),
         ("Room 401 is already booked on", "some of those nights."),
         ("Bookings can be cancelled until", "the day before check-in.")]
term = []
for a, b in fails:
    term.append([("[ FAIL ] ", "E39A86"), (a, C_DEF)])
    if b:
        term.append([("         " + b, C_DEF)])
code_panel(s, 8.25, 3.65, 4.46, term, size=10, title="shown in a red notice")
x = 8.25
for t in ["25 throw", "8 throws", "8 catch"]:
    x = chip(s, x, 5.95, t, fill=SAND_SOFT, tc=SAND, size=10.5, font=MONO) + 0.12
text(s, 0.62, 5.95, 7.3, 0.35, "e.getMessage() returns the text that was passed to super(message).", 11, MUTED,
     italic=True)

# ---------------------------------------------------------------- 19. no double bookings
s = page("07 · Business logic · Availability", "One rule stops double bookings",
         "Two stays clash when each one starts before the other one ends")
card(s, 0.62, 1.95, 7.65, 2.75)
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
gx, dw = 2.05, 0.98
for i, d in enumerate(days):
    text(s, gx + i * dw, 2.1, dw, 0.25, d, 11, MUTED, align=PP_ALIGN.CENTER)
    line(s, gx + i * dw + dw / 2, 2.4, gx + i * dw + dw / 2, 4.5, "EFEBE4", 1.25)
bars = [("Booked", 0, 2, SAGE_DK, CREAM, "room 204", None, None),
        ("New", 1, 3, CLAY, "FFFFFF", "Tue → Thu", "CLASH", CLAY),
        ("New", 2, 4, SAGE_LT, TEXT, "Wed → Fri", "OK", SAGE_DK)]
for j, (lab, a, b, fc, tc, inside, status, sc) in enumerate(bars):
    yy = 2.6 + j * 0.62
    text(s, 0.85, yy, 1.1, 0.42, lab, 12, TEXT, True, anchor=MSO_ANCHOR.MIDDLE)
    bx = gx + a * dw + dw / 2
    rect(s, bx, yy, (b - a) * dw, 0.42, fill=fc, radius=0.5, shadow_=True, shalpha=14)
    text(s, bx, yy, (b - a) * dw, 0.42, inside, 11, tc, True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    if status:
        text(s, bx + (b - a) * dw + 0.12, yy, 1.1, 0.42, status, 11, sc, True, anchor=MSO_ANCHOR.MIDDLE)
code_panel(s, 0.62, 4.92, 7.65, [
    "public boolean overlaps(LocalDate in, LocalDate out) {",
    "    return status.holdsRoom()",
    "        && in.isBefore(checkOut) && checkIn.isBefore(out);",
    "}"], size=11, title="model/Booking.java")
rect(s, 8.6, 1.95, 4.11, 4.85, fill=INK, radius=0.05, shadow_=True, shalpha=26)
text(s, 8.9, 2.15, 3.6, 1.0, "8 → 1", 50, CREAM, True)
text(s, 8.9, 3.25, 3.55, 1.3, "8 threads pressed Book for room 204 at the same moment. 1 booking was saved; the "
     "other 7 were told the room is taken.", 12.5, "C9D1CA", spacing=1.12)
text(s, 8.9, 4.75, 3.5, 0.3, "Why it holds:", 11.5, SAND_LT, True)
chip(s, 8.9, 5.12, "SELECT … FOR UPDATE", fill=INK_SOFT, tc=CREAM, size=10.5, font=MONO)
text(s, 8.9, 5.55, 3.55, 0.7, "locks the room's row inside the transaction, so bookings wait their turn.", 11,
     MUTED_D, spacing=1.08)
text(s, 8.9, 6.35, 3.55, 0.3, "tests/functional_tests.py", 9.5, MUTED_D, font=MONO)

# ---------------------------------------------------------------- 20. bill and safety
s = page("07 · Business logic · Billing & security", "A correct bill, and data kept safe",
         "Charges are worked out in Java; the database only stores the result")
bill = [("Nights", "ChronoUnit.DAYS.between(in, out)", "2", False),
        ("Room rent", "nights × pricePerNight", "₹18,000", False),
        ("GST 18%", "5% up to ₹7,500 a night, else 18%", "₹3,240", False),
        ("Total", "subtotal + GST", "₹21,240", True)]
for i, (lab, formula, val, dark) in enumerate(bill):
    yy = 1.95 + i * 1.07
    card(s, 0.62, yy, 5.6, 0.94, fill=INK if dark else SURFACE)
    text(s, 0.87, yy + 0.16, 3.4, 0.3, lab, 14, CREAM if dark else TEXT, True)
    text(s, 0.87, yy + 0.52, 3.6, 0.3, formula, 10, MUTED_D if dark else MUTED, font=MONO)
    text(s, 3.9, yy, 2.1, 0.94, val, 22, SAND_LT if dark else TEXT, True, align=PP_ALIGN.RIGHT,
         anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.62, 6.32, 5.6, 0.4, "Example: Suite 401, 2 nights at ₹9,000 (above ₹7,500, so 18%)", 10.5, MUTED,
     italic=True)
safe = [("lock", "Passwords", "Salted PBKDF2 hashes from PasswordUtil, never the password itself"),
        ("shield", "SQL injection", "Every query is a PreparedStatement with ? placeholders"),
        ("code", "Page safety", "Names and search text escaped with c:out and fn:escapeXml"),
        ("user", "Who sees what", "AuthFilter: log in first; front desk pages need ADMIN, else 403"),
        ("settings", "Secrets", "The MySQL password lives in db.properties, which git ignores")]
for i, (ic, head, body) in enumerate(safe):
    icon_row(s, 6.75, 2.0 + i * 0.9, 5.96, ic, head, body)

# ---------------------------------------------------------------- 21. the whole brief, covered
s = page("Summary", "Every part of the brief, in Sagewood",
         "The brief's common project architecture, ticked off, and what we built on top of it")
layers = [("monitor", "Frontend", SAGE, "HTML & CSS · slides 8–9", ["Forms", "Dashboard", "Tables", "Buttons",
                                                                     "Navigation"]),
          ("cpu", "Backend", SAND, "Core Java · 10–14, 17–20", ["OOP", "Classes and objects", "Business logic",
                                                                  "DSA", "Validation"]),
          ("zap", "Connectivity", SAGE_DK, "JDBC · slide 16", ["Connection", "PreparedStatement", "ResultSet",
                                                              "CRUD"]),
          ("database", "Database", INK, "MySQL · slide 15", ["Tables", "Relationships", "SQL queries",
                                                             "Data storage"])]
cw = (12.09 - 3 * 0.25) / 4
for i, (ic, head, fill, sub, items) in enumerate(layers):
    x = 0.62 + i * (cw + 0.25)
    card(s, x, 1.95, cw, 3.45)
    rect(s, x, 1.95, cw, 0.62, fill=fill, radius=0.12)
    rect(s, x, 2.3, cw, 0.27, fill=fill)
    icon(s, ic, x + 0.22, 2.1, 0.32, "FFFFFF")
    text(s, x + 0.68, 1.95, cw - 0.8, 0.62, head, 14, "FFFFFF", True, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.22, 2.7, cw - 0.3, 0.25, sub, 9.5, MUTED, font=MONO)
    for j, it in enumerate(items):
        icon(s, "check-circle", x + 0.22, 3.1 + j * 0.42, 0.24, SAGE)
        text(s, x + 0.56, 3.08 + j * 0.42, cw - 0.7, 0.3, it, 12.5, TEXT)
rect(s, 0.62, 5.65, 12.09, 1.15, fill=INK, radius=0.1)
text(s, 0.9, 5.8, 2.4, 0.35, "Beyond the brief", 15, CREAM, True)
text(s, 0.9, 6.18, 2.4, 0.5, "built on top, all working today", 10.5, MUTED_D)
for r, row in enumerate([["Front desk login", "Change dates", "Row locking", "Password hashing"],
                         ["Room management", "Date calendar", "Phone layouts", "78 automated tests"]]):
    x = 3.45
    for t in row:
        x = chip(s, x, 5.83 + r * 0.46, t, fill=INK_SOFT, tc=CREAM, size=11) + 0.12

# ---------------------------------------------------------------- 22. thank you
s = deck.slide(dark=True)
speaker_notes(s, len(deck.prs.slides))
s.shapes.add_picture(LEAF, Inches(W / 2 - 0.3), Inches(0.75), Inches(0.6), Inches(0.6))
text(s, 0, 1.55, W, 0.9, "Thank you", 50, CREAM, True, align=PP_ALIGN.CENTER)
text(s, 0, 2.5, W, 0.4, "Sagewood: book, bill and run every stay from the browser. Questions, or the live demo?", 15,
     MUTED_D, italic=True, align=PP_ALIGN.CENTER)
text(s, 0, 3.35, W, 0.3, "14 JAVA TOPICS IN ONE PROJECT", 11, SAND_LT, True, align=PP_ALIGN.CENTER, spc=180)
topics = ["Classes & objects", "Encapsulation", "Inheritance", "Interfaces", "Enums", "Custom exceptions",
          "Collections", "Streams & lambdas", "Generics", "Regex", "Date & time API", "Servlets & JSP",
          "JDBC & transactions", "JUnit"]
centered_chips(s, 3.8, topics[:7], fill=None, tc=CREAM, line="9AAA9F")
centered_chips(s, 4.27, topics[7:], fill=None, tc=CREAM, line="9AAA9F")
text(s, 0, 5.2, W, 0.3, "SUBMITTED BY", 10, SAND_LT, True, align=PP_ALIGN.CENTER, spc=180)
text(s, 0, 5.52, W, 0.4, "   ·   ".join(TEAM), 15, CREAM, True, align=PP_ALIGN.CENTER)

assert len(deck.prs.slides) == len(SLIDES), "every slide needs its line in viva_content.SLIDES"
deck.save(OUT)
print("saved", OUT, len(deck.prs.slides), "slides")
