#!/usr/bin/env python3
# Hotel Room Booking System - Java project presentation (Synora-style)
import re, sys
from deckkit import *
from pptx.enum.text import PP_ALIGN as AL, MSO_ANCHOR as AN

OUT = sys.argv[1] if len(sys.argv) > 1 else "Hotel_Room_Booking_System_Presentation.pptx"
d = Deck()
ML, MR = 0.7, 0.7
CW = d.W - ML - MR
NAMES = "Manan Kochhar    ·    Atharv Bains    ·    Arshpreet Kaur"

TEAL, TEAL_DK, TEAL_SOFT, TEAL_LT = SAGE, SAGE_DK, SAGE_SOFT, SAGE_LT
BRASS, BRASS_LT = TAUPE, TAUPE_LT
BRASS_SOFT = "F3EBDD"
RED = "B5574C"; RED_SOFT = "F6E4E1"; RED_BAND = "382825"; RED_LINE = "6B4A43"

# terminal colours
T_BORD = "C9A86E"; T_DEF = "E7EAEE"; T_OK = "8FB98A"; T_FAIL = "E0897F"
T_INFO = "8FB8B2"; T_STEP = "D4B98A"; T_IN = "FFFFFF"; T_MUTE = "7C8590"


def head(s, kicker, title, kcolor=BRASS, ty=0.6):
    eyebrow(s, ML, ty, kicker, color=kcolor)
    text(s, ML, ty + 0.30, CW, 0.9, title, size=29, color=TEXT, bold=True, font=HEAD)


def notes(s, t):
    s.notes_slide.notes_text_frame.text = t


# ---------- terminal + java colouring ----------
def tline(l):
    """Colour one line of program output."""
    if not l:
        return [(" ", T_DEF)]
    if set(l) == {"#"}:
        return [(l, T_BORD)]
    if l.startswith("#") and l.endswith("#") and len(l) > 2:
        inner = l[1:-1]
        if set(inner) == {"-"}:
            return [(l, T_BORD)]
        return [("#", T_BORD), (inner, T_DEF), ("#", T_BORD)]
    if set(l) == {"-"}:
        return [(l, T_MUTE)]
    for tag, col in (("[  OK  ]", T_OK), ("[ FAIL ]", T_FAIL)):
        if tag in l:
            a, b = l.split(tag, 1)
            return [(a, T_DEF), (tag, col), (b, T_DEF)]
    if l.lstrip().startswith(">>"):
        return [(l, T_INFO)]
    if l.startswith("[STEP"):
        return [(l, T_STEP)]
    if "|" in l and l.count(":") == 0 and l[0] != "$":
        pass
    m = re.match(r"^(.*?: )(\S.*)?$", l)   # prompt + typed input
    if m and m.group(2) is not None and not l.startswith("#"):
        return [(m.group(1), T_DEF), (m.group(2), T_IN)]
    if l.startswith("$ "):
        return [("$ ", T_OK), (l[2:], T_IN)]
    return [(l, T_DEF)]


def terminal(s, x, y, w, lines, size=9, title="Terminal — java Main", lh=1.18):
    return code_panel(s, x, y, w, [tline(l) for l in lines], size=size, title=title, lh=lh)


KW = set("""public private protected static final class enum extends implements new return if else for while
try catch throw throws void int long double boolean this super null true false switch case break default
import""".split())
TYPES = set("String LocalDate ArrayList HashMap Booking Room Customer RoomType Hotel Exception BookingException "
            "BufferedWriter FileWriter IOException Comparator ChronoUnit Display FileManager Thread".split())


def jline(l):
    runs = []
    if "//" in l:
        code, com = l.split("//", 1)
        com = "//" + com
    else:
        code, com = l, ""
    for tok in re.findall(r'"[^"]*"|\w+|\s+|[^\w\s]', code):
        if tok.startswith('"'):
            c = C_STR
        elif tok in KW:
            c = C_KEY
        elif tok in TYPES:
            c = C_FN
        elif tok.isdigit():
            c = C_NUM
        else:
            c = C_DEF
        if runs and runs[-1][1] == c:
            runs[-1] = (runs[-1][0] + tok, c)
        else:
            runs.append((tok, c))
    if com:
        runs.append((com, C_COM))
    return runs or [(" ", C_DEF)]


def java(s, x, y, w, src, title, size=11.5, lh=1.22):
    return code_panel(s, x, y, w, [jline(l) for l in src.strip("\n").split("\n")], size=size, title=title, lh=lh)


def card(s, x, y, w, h, fill=SURFACE, line=MIST):
    return rect(s, x, y, w, h, fill=fill, line=line, lw=0.75, radius=0.06, shadow_=True, shalpha=10)


def arrow(s, x1, y1, x2, y2, color=SLATE, w=1.6):
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color); ln.line.width = Pt(w); ln.shadow.inherit = False
    ln.line._get_or_add_ln().append(parse_xml(
        '<a:tailEnd xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" type="triangle" w="med" len="med"/>'))
    return ln


def chips_dark(s, labels, x, y, h=0.4):
    for lbl in labels:
        x = chip(s, x, y, lbl, fill=INK_PANEL, tc=CREAM, line=TEAL_LT, size=12, h=h, padx=0.17) + 0.14
    return x


BANNER = [
    "#" * 66,
    "#" + " " * 64 + "#",
    "#       H O T E L   R O O M   B O O K I N G   S Y S T E M        #",
    "#        Java Project  |  Manan  -  Atharv  -  Arshpreet         #",
    "#" + " " * 64 + "#",
    "#" * 66,
]
MENU = [
    "#" * 66,
    "#  MAIN MENU                                today: 2026-11-29    #",
    "#" * 66,
    "#  [1]  View all rooms                                           #",
    "#  [2]  Check room availability                                  #",
    "#  [3]  Book a room                                              #",
    "#  [4]  Cancel a booking                                         #",
    "#  [5]  View a bill                                              #",
    "#  [6]  List all bookings                                        #",
    "#  [7]  Reports                                                  #",
    "#" + "-" * 64 + "#",
    "#  [0]  Exit                                                     #",
    "#" * 66,
    "Enter your choice: 3",
]
BILL = [
    "#" * 66,
    "#  BILL  -  BOOKING #1003  [UPCOMING]                            #",
    "#" * 66,
    "#  Customer  : Atharv Bains                                      #",
    "#  Phone     : 9123456789                                        #",
    "#  ID proof  : XXXX4567                                          #",
    "#" + "-" * 64 + "#",
    "#  Room      : 401 (Suite)                                       #",
    "#  Check-in  : 2026-12-10                                        #",
    "#  Check-out : 2026-12-12   (2 night(s))                         #",
    "#" + "-" * 64 + "#",
    "#  Room rent  (Rs. 9,000 x 2 night(s))      Rs.    18,000.00     #",
    "#  GST 18%                                  Rs.     3,240.00     #",
    "#" + "-" * 64 + "#",
    "#  TOTAL TO PAY                             Rs.    21,240.00     #",
    "#" * 66,
]
REPORT = [
    "#" * 66,
    "#  REPORTS  -  2026-11-29                                        #",
    "#" * 66,
    "#  Total revenue      : Rs. 32,790.00  (excl. cancelled)         #",
    "#  Bookings           : 3 active/completed, 1 cancelled          #",
    "#  Rooms busy tonight : 1 of 10                                  #",
    "#" + "-" * 64 + "#",
    "#  TYPE      ROOMS   BOOKINGS      REVENUE (Rs.)                 #",
    "#" + "-" * 64 + "#",
    "#  Single        3          1           3,150.00                 #",
    "#  Double        4          0               0.00                 #",
    "#  Deluxe        2          1           8,400.00                 #",
    "#  Suite         1          1          21,240.00                 #",
    "#" * 66,
]


# =====================================================================
# 01 · THE PROJECT
# =====================================================================
def s01_title():
    s = d.slide(INK, textured=True)
    eyebrow(s, ML, 0.75, "Java Programming · Semester 3 project", color=BRASS_LT)
    para(s, ML, 1.6, 6.4, 2.6, [
        {'runs': [("Hotel Room", 46, CREAM, True, HEAD)], 'sp': 1.0},
        {'runs': [("Booking", 46, BRASS_LT, True, HEAD), (" System", 46, CREAM, True, HEAD)], 'sp': 1.0},
    ])
    text(s, ML, 3.35, 5.9, 0.9, "Book rooms, print bills and track every stay\n— straight from the terminal.",
         size=16, color=MUTED_D, spacing=1.15)
    chips_dark(s, ["Core Java", "OOP", "Collections", "File I/O", "Streams"], ML, 4.55)
    text(s, ML, 5.75, 6.2, 0.3, "SUBMITTED BY", size=10, color=BRASS_LT, bold=True, letter=180)
    text(s, ML, 6.06, 6.5, 0.4, NAMES, size=13, color=CREAM, bold=True)
    terminal(s, 6.95, 0.8, 5.75, BANNER + ["   >> Loaded 4 saved booking(s) from bookings.txt"] + MENU, size=8.8)
    notes(s, "Title. Hotel Room Booking System: a console Java program that books rooms, prints GST bills "
             "and keeps every booking in a text file. Presented by Manan Kochhar, Atharv Bains and Arshpreet Kaur.")


def s02_problem():
    s = d.slide(BG)
    head(s, "01 · The problem", "Small hotels still book rooms with a register and a calculator", kcolor=RED)
    items = [("users", "Double bookings", "Two guests are promised the same room for the same night."),
             ("percent", "Bills by hand", "Nights × rate + GST is worked out manually — and mistakes slip in."),
             ("file-text", "Records get lost", "One torn page or missing register and the history is gone."),
             ("bar-chart-2", "No overview", "No quick answer to “how much did we earn this month?”")]
    cw, gap, y = (CW - 3 * 0.3) / 4, 0.3, 2.2
    for i, (ic, t, sub) in enumerate(items):
        x = ML + i * (cw + gap)
        card(s, x, y, cw, 2.6)
        icon_chip(s, ic, x + 0.3, y + 0.35, d=0.7, fill=RED_SOFT, icol="red")
        text(s, x + 0.3, y + 1.3, cw - 0.6, 0.4, t, size=17, bold=True, font=HEAD)
        text(s, x + 0.3, y + 1.75, cw - 0.6, 0.8, sub, size=13.5, color=MUTED, spacing=1.12)
    b = rect(s, ML, 5.3, CW, 0.75, fill=RED_SOFT, radius=0.12)
    icon(s, "alert-triangle", ML + 0.3, 5.47, 0.4, "red")
    rich(s, ML + 0.9, 5.3, CW - 1.2, 0.75, [("Four everyday problems. ", 15, RED, True, BODY),
         ("Our program solves each one with a few hundred lines of plain Java.", 15, TEXT, False, BODY)],
         anchor=AN.MIDDLE)
    notes(s, "The problem we picked: small hotels and guest houses still book on paper.")


def s03_solution():
    s = d.slide(BG)
    head(s, "01 · The solution", "A complete booking desk, in one terminal window", kcolor=TEAL)
    text(s, ML, 1.65, 8.5, 0.5, "Seven menu options cover the whole life of a booking — from finding a free room "
         "to the manager's revenue report.", size=14.5, color=MUTED)
    feats = [("1", "grid", "View all rooms", "Price, GST rate, free or occupied tonight"),
             ("2", "search", "Check availability", "Free rooms between any two dates"),
             ("3", "check-square", "Book a room", "4 guided steps, then a printed bill"),
             ("4", "refresh-cw", "Cancel a booking", "Upcoming stays only; room is freed"),
             ("5", "file-text", "View a bill", "Nights × rate + GST, ID proof masked"),
             ("6", "layers", "List all bookings", "Sorted by check-in, with live status"),
             ("7", "bar-chart-2", "Reports", "Revenue, cancellations, rooms busy tonight")]
    cols, cw, ch, gx, gy, y0 = 4, (CW - 3 * 0.25) / 4, 1.95, 0.25, 0.25, 2.45
    for i, (n, ic, t, sub) in enumerate(feats):
        r, c = divmod(i, cols)
        x, y = ML + c * (cw + gx), y0 + r * (ch + gy)
        card(s, x, y, cw, ch)
        icon_chip(s, ic, x + 0.25, y + 0.25, d=0.6, fill=TEAL)
        chip(s, x + cw - 0.75, y + 0.33, "[" + n + "]", fill=BRASS_SOFT, tc=BRASS, size=11, font=MONO, h=0.32, padx=0.1)
        text(s, x + 0.25, y + 1.0, cw - 0.5, 0.35, t, size=15.5, bold=True, font=HEAD)
        text(s, x + 0.25, y + 1.37, cw - 0.5, 0.5, sub, size=12, color=MUTED, spacing=1.08)
    # 8th tile: exit / saved
    x, y = ML + 3 * (cw + gx), y0 + ch + gy
    rect(s, x, y, cw, ch, fill=INK, radius=0.06)
    icon(s, "database", x + 0.25, y + 0.3, 0.45, "brass")
    text(s, x + 0.25, y + 1.0, cw - 0.5, 0.35, "Saved automatically", size=15.5, bold=True, color=CREAM, font=HEAD)
    text(s, x + 0.25, y + 1.37, cw - 0.5, 0.5, "Every change is written to bookings.txt", size=12, color=MUTED_D)
    notes(s, "The seven options of the main menu.")


def s04_stack():
    s = d.slide(BG)
    head(s, "01 · The project", "Built with core Java — nothing else")
    rows = [("cpu", "Java 11+", "The language: classes, enum, collections, streams"),
            ("monitor", "Scanner + System.out", "Reads the keyboard, prints the # screens"),
            ("calendar", "java.time.LocalDate", "Dates, and the number of nights between them"),
            ("database", "java.io  →  bookings.txt", "Saves every booking; loads it back at start"),
            ("git-branch", "Git & GitHub", "Version control for our three-person team")]
    y = 1.85
    for ic, t, sub in rows:
        card(s, ML, y, 7.2, 0.78)
        icon_chip(s, ic, ML + 0.2, y + 0.14, d=0.5, fill=TEAL_SOFT, icol="teal")
        text(s, ML + 0.9, y, 3.0, 0.78, t, size=14.5, bold=True, font=HEAD, anchor=AN.MIDDLE)
        text(s, ML + 3.75, y, 3.3, 0.78, sub, size=12, color=MUTED, anchor=AN.MIDDLE)
        y += 0.92
    # right side
    x = 8.4
    for i, (num, lab) in enumerate([("0", "external libraries"), ("0", "database servers to set up")]):
        yy = 1.85 + i * 1.25
        card(s, x, yy, 4.23, 1.05)
        text(s, x + 0.3, yy, 1.0, 1.05, num, size=40, bold=True, color=BRASS, font=HEAD, anchor=AN.MIDDLE)
        text(s, x + 1.2, yy, 2.9, 1.05, lab, size=14, color=TEXT, anchor=AN.MIDDLE)
    text(s, x, 4.45, 4.2, 0.3, "TO RUN IT — TWO COMMANDS", size=10, color=BRASS, bold=True, letter=150)
    terminal(s, x, 4.8, 4.23, ["$ javac *.java", "$ java Main"], size=13, title="Terminal", lh=1.3)
    notes(s, "Only the JDK. No database or external jar, so the demo works on any laptop with Java.")


# =====================================================================
# 02 · DESIGN
# =====================================================================
def s05_structure():
    s = d.slide(BG)
    head(s, "02 · Architecture", "Ten files, one folder")
    text(s, ML, 1.65, 7.4, 0.5, "Core Java only — no packages, no libraries. Each file has exactly one job.", size=14.5, color=MUTED)
    card(s, ML, 2.25, 7.4, 4.55)
    render_tree(s, ML + 0.35, 2.5, "Hotel-Room-Booking-System/", [
        ("Main.java", "menu, input, booking steps"),
        ("Hotel.java", "rooms, bookings, the rules"),
        ("Booking.java", "one stay + its bill"),
        ("Customer.java", "guest details + checks"),
        ("Room.java", "number + type"),
        ("RoomType.java", "enum: 4 types + prices"),
        ("BookingException.java", "our own exception"),
        ("FileManager.java", "save / load bookings.txt"),
        ("Reports.java", "streams: totals"),
        ("Display.java", "# boxes, steps, loading bar"),
        ("bookings.txt", "created on first booking"),
    ], size=12.5, lh=1.42, w=7.0, folder_color=TEAL_DK, desc_color="8A929C")
    stats = [("10", ".java files", TEAL), ("0", "external libraries", BRASS)]
    for i, (n, lab, col) in enumerate(stats):
        y = 2.25 + i * 1.18
        card(s, 8.45, y, 4.18, 1.0)
        text(s, 8.7, y, 1.8, 1.0, n, size=34, bold=True, color=col, font=HEAD, anchor=AN.MIDDLE)
        text(s, 10.2, y, 2.3, 1.0, lab, size=14, color=TEXT, anchor=AN.MIDDLE)
    text(s, 8.45, 4.75, 4.2, 0.3, "TO RUN IT", size=10, color=BRASS, bold=True, letter=150)
    terminal(s, 8.45, 5.1, 4.18, ["$ javac *.java", "$ java Main"], size=13, title="Terminal", lh=1.3)
    notes(s, "The folder. bookings.txt is not code; the program creates it.")


def s06_classes():
    s = d.slide(BG)
    head(s, "02 · Architecture", "How the classes work together")
    bw, bh = 2.2, 0.95
    X = [ML, 4.25, 7.65, 10.43]
    Y1, Y2, Y3 = 1.95, 3.55, 5.05

    def box(x, y, name, sub, dark=False, col=TEAL):
        rect(s, x, y, bw, bh, fill=INK if dark else SURFACE, line=None if dark else MIST, lw=0.75,
             radius=0.1, shadow_=True, shalpha=12)
        text(s, x, y + 0.14, bw, 0.4, name, size=15, bold=True, color=CREAM if dark else col,
             font=MONO, align=AL.CENTER)
        text(s, x + 0.1, y + 0.52, bw - 0.2, 0.35, sub, size=11, color=MUTED_D if dark else MUTED, align=AL.CENTER)

    box(X[0], Y1, "Main", "menu + keyboard input")
    box(X[1], Y1, "Hotel", "rooms, bookings, rules", dark=True)
    box(X[2], Y1, "Booking", "one stay + its bill")
    box(X[3], Y1, "Customer", "guest details")
    box(X[0], Y2, "Reports", "totals with streams")
    box(X[1], Y2, "FileManager", "save + load")
    box(X[2], Y2, "Room", "number + type")
    box(X[3], Y2, "RoomType", "enum: price list", col=BRASS)
    # bookings.txt
    rect(s, X[1] + 0.25, Y3, bw - 0.5, 0.75, fill=BRASS_SOFT, line=BRASS_LT, radius=0.1)
    text(s, X[1] + 0.25, Y3, bw - 0.5, 0.75, "bookings.txt", size=13, bold=True, color=BRASS, font=MONO,
         align=AL.CENTER, anchor=AN.MIDDLE)
    mid = Y1 + bh / 2
    arrow(s, X[0] + bw, mid - 0.17, X[1], mid - 0.17, TEAL)
    text(s, X[0] + bw, mid - 0.45, X[1] - X[0] - bw, 0.25, "book(), cancel()", size=9, color=TEAL, font=MONO, align=AL.CENTER)
    arrow(s, X[1], mid + 0.17, X[0] + bw, mid + 0.17, RED)
    text(s, X[0] + bw, mid + 0.25, X[1] - X[0] - bw, 0.3, "throws", size=10, color=RED, font=MONO, align=AL.CENTER)
    text(s, X[0] + bw - 0.2, mid + 0.47, X[1] - X[0] - bw + 0.4, 0.3, "BookingException", size=10, color=RED, font=MONO, align=AL.CENTER)
    arrow(s, X[1] + bw, mid, X[2], mid)
    text(s, X[1] + bw, mid - 0.38, X[2] - X[1] - bw, 0.3, "HashMap", size=10, color=MUTED, font=MONO, align=AL.CENTER)
    arrow(s, X[2] + bw, mid, X[3], mid)
    arrow(s, X[2] + bw / 2, Y1 + bh, X[2] + bw / 2, Y2)
    arrow(s, X[2] + bw, Y2 + bh / 2, X[3], Y2 + bh / 2)
    arrow(s, X[1] + bw, Y1 + bh - 0.1, X[2], Y2 + 0.15)
    text(s, X[1] + bw + 0.55, Y2 - 0.62, 1.0, 0.3, "ArrayList", size=10, color=MUTED, font=MONO)
    arrow(s, X[1] + bw / 2, Y1 + bh, X[1] + bw / 2, Y2)
    arrow(s, X[1] + bw / 2, Y2 + bh, X[1] + bw / 2, Y3)
    arrow(s, X[0] + bw / 2, Y1 + bh, X[0] + bw / 2, Y2)
    # Display band
    rect(s, X[2], Y3, X[3] + bw - X[2], 0.75, fill=TEAL_SOFT, radius=0.1)
    rich(s, X[2] + 0.25, Y3, X[3] + bw - X[2] - 0.5, 0.75,
         [("Display", 13, TEAL_DK, True, MONO), ("  — every class prints through it", 12, TEXT, False, BODY)],
         anchor=AN.MIDDLE)
    text(s, ML, Y3 + 0.05, 3.2, 0.7, "Arrows point from the class that uses to the class it uses.",
         size=11.5, color=MUTED, italic=True)
    notes(s, "Main only talks to Hotel. Hotel owns the rooms (ArrayList) and bookings (HashMap) and throws "
             "BookingException when a rule is broken; Main catches it.")


def s07_flow():
    s = d.slide(BG)
    head(s, "02 · Architecture", "One booking, step by step")
    flow_line(s, [("calendar", "Dates", "checkDates()"), ("search", "Free rooms", "availableRooms()"),
                  ("user", "Guest details", "regex checks"), ("check-circle", "Confirm", "hotel.book()"),
                  ("database", "Save", "FileManager.save()"), ("file-text", "Bill", "printBill()")],
              ML + 0.2, 1.85, CW - 0.4, color=TEAL, alt=BRASS, node_d=0.72, sub_size=11)
    terminal(s, ML, 3.85, 6.6, [
        "[STEP 2/4]  Choose a room",
        "   >> Checking 10 rooms against every booking for clashes...",
        "   >> 9 room(s) free from 2026-12-02 to 2026-12-04",
        "Room number: 202",
        "   [  OK  ] Room 202 (Double) selected",
        "[STEP 3/4]  Customer details",
        "Phone (10 digit) : 98765",
        "   [ FAIL ] 10 digits, starting with 6, 7, 8 or 9. Try again.",
        "Phone (10 digit) : 9988776655",
    ], size=10, lh=1.2)
    x = 7.75
    text(s, x, 3.9, 4.9, 0.4, "The terminal shows its work", size=17, bold=True, font=HEAD)
    leg = [(">>", T_INFO, "what the program is doing right now"),
           ("[  OK  ]", "5E9257", "a step passed"),
           ("[ FAIL ]", RED, "what went wrong — then it asks again"),
           ("[STEP n/4]", BRASS, "where you are in the booking")]
    for i, (tag, col, desc) in enumerate(leg):
        y = 4.5 + i * 0.55
        text(s, x, y, 1.45, 0.4, tag, size=12.5, bold=True, color=col, font=MONO)
        text(s, x + 1.55, y, 3.4, 0.45, desc, size=13, color=MUTED)
    notes(s, "Six stages. Each one is a method you can point to in the code.")


# =====================================================================
# 03 · CORE JAVA
# =====================================================================
def s08_oop():
    s = d.slide(BG)
    head(s, "03 · Core Java", "Classes, objects and encapsulation")
    java(s, ML, 1.75, 6.5, '''
public class Customer {
    private final String name;      // hidden
    private final String phone;
    ...
    public Customer(String name, String phone, ...) {
        this.name = name;            // set once
        this.phone = phone;
    }
    public String getName() { return name; }

    public String getMaskedIdProof() {
        return "X".repeat(len - 4) + last4;
    }
    public static boolean isValidPhone(String s) {
        return s.matches("[6-9][0-9]{9}");
    }
}''', "Customer.java", size=11.5)
    pts = [("lock", "private final fields", "No other class can change a guest's details."),
           ("tool", "Constructor", "Fills every field the moment the object is made."),
           ("eye", "Getters only", "Other classes can read the data, never overwrite it."),
           ("hash", "static methods", "isValidPhone() checks input without needing an object."),
           ("shield", "Data hiding", "The bill shows XXXXXXXX5474, never the full ID.")]
    x, y = 7.65, 1.8
    for ic, t, sub in pts:
        icon_chip(s, ic, x, y, d=0.52, fill=TEAL_SOFT, icol="teal")
        text(s, x + 0.72, y - 0.02, 4.3, 0.32, t, size=14.5, bold=True, font=HEAD)
        text(s, x + 0.72, y + 0.3, 4.3, 0.5, sub, size=12, color=MUTED)
        y += 0.98
    notes(s, "Same pattern in Room and Booking: private fields, a constructor, getters.")


def s09_enum():
    s = d.slide(BG)
    head(s, "03 · Core Java", "Enum: four room types, one price list")
    java(s, ML, 1.75, 6.1, '''
public enum RoomType {
    SINGLE("Single", 1500),
    DOUBLE("Double", 2500),
    DELUXE("Deluxe", 4000),
    SUITE("Suite", 9000);

    private final String label;
    private final double pricePerNight;

    RoomType(String label, double price) {
        this.label = label;
        this.pricePerNight = price;
    }
}''', "RoomType.java", size=12)
    rooms = [("Single", "1,500", "101 – 103", "3 rooms"), ("Double", "2,500", "201 – 204", "4 rooms"),
             ("Deluxe", "4,000", "301 – 302", "2 rooms"), ("Suite", "9,000", "401", "1 room")]
    x0, cw, ch = 7.2, 2.6, 1.85
    for i, (t, p, nums, cnt) in enumerate(rooms):
        r, c = divmod(i, 2)
        x, y = x0 + c * (cw + 0.23), 1.75 + r * (ch + 0.23)
        card(s, x, y, cw, ch)
        text(s, x + 0.25, y + 0.22, cw - 0.5, 0.35, t.upper(), size=11, bold=True, color=BRASS, letter=150)
        rich(s, x + 0.25, y + 0.55, cw - 0.5, 0.6, [("Rs. ", 14, MUTED, False, BODY), (p, 26, TEXT, True, HEAD)])
        text(s, x + 0.25, y + 1.2, cw - 0.5, 0.5, nums + "  ·  " + cnt, size=12, color=MUTED)
    rect(s, x0, 5.95, 2 * cw + 0.23, 0.8, fill=TEAL_SOFT, radius=0.12)
    rich(s, x0 + 0.25, 5.95, 2 * cw - 0.27, 0.8, [("Why an enum? ", 12.5, TEAL_DK, True, BODY),
         ("A typo like RoomType.SINGEL won't compile, and each price lives in one place.", 12.5, TEXT, False, BODY)],
         anchor=AN.MIDDLE)
    notes(s, "Enum constructor is private; Java calls it once per constant.")


def s10_collections():
    s = d.slide(BG)
    head(s, "03 · Core Java", "ArrayList for rooms, HashMap for bookings")
    w = (CW - 0.4) / 2
    for i, (kind, why, src, col) in enumerate([
        ("ArrayList<Room>", "Rooms are always shown in order — a list we loop through.",
         '''
ArrayList<Room> rooms = new ArrayList<>();
rooms.add(new Room(101, RoomType.SINGLE));

for (Room r : rooms)
    if (isAvailable(r, in, out)) free.add(r);''', TEAL),
        ("HashMap<Integer, Booking>", "Find any booking straight from its ID — no loop needed.",
         '''
HashMap<Integer, Booking> bookings = new HashMap<>();
bookings.put(b.getId(), b);    // 1001 -> Booking

Booking b = bookings.get(1003);  // direct lookup''', BRASS)]):
        x = ML + i * (w + 0.4)
        text(s, x, 1.75, w, 0.4, kind, size=17, bold=True, color=col, font=MONO)
        text(s, x, 2.18, w, 0.4, why, size=13, color=MUTED)
        java(s, x, 2.7, w, src, "Hotel.java", size=12)
    # comparator strip
    rect(s, ML, 4.95, CW, 1.6, fill=SURFACE, line=MIST, lw=0.75, radius=0.08)
    text(s, ML + 0.35, 5.12, 4.5, 0.35, "Sorting with a Comparator", size=14.5, bold=True, font=HEAD)
    text(s, ML + 0.35, 5.5, CW - 0.7, 0.4, "list.sort(Comparator.comparing(Booking::getCheckIn).thenComparing(Booking::getId));",
         size=12.5, color=TEAL_DK, font=MONO)
    text(s, ML + 0.35, 5.92, CW - 0.7, 0.4, "Earliest check-in first; same day goes by booking ID. "
         "Booking::getCheckIn is a method reference — a short lambda.", size=12, color=MUTED)
    notes(s, "Why two different collections.")


def s11_overlap():
    s = d.slide(BG)
    head(s, "03 · Core Java", "The one rule that stops double bookings")
    # timeline
    x0, y0, dw = ML + 1.9, 2.15, 1.35
    days = ["1 Dec", "2 Dec", "3 Dec", "4 Dec", "5 Dec", "6 Dec", "7 Dec"]
    for i, dd in enumerate(days):
        text(s, x0 + i * dw - 0.5, y0 - 0.05, 1.0, 0.3, dd, size=11, color=MUTED, align=AL.CENTER)
        vline(s, x0 + i * dw, y0 + 0.3, 2.35, color=MIST, weight=1)
    bars = [("Booked: room 102", 0, 2, BRASS, "Existing stay  1 → 3 Dec", CREAM),
            ("New: 2 → 4 Dec", 1, 3, RED, "CLASH — the night of 2 Dec is taken", RED),
            ("New: 3 → 5 Dec", 2, 4, TEAL, "OK — check-out day is free again", TEAL)]
    for i, (lab, a, b, col, note, nc) in enumerate(bars):
        y = y0 + 0.45 + i * 0.72
        text(s, ML, y, 1.8, 0.5, lab.split(":")[0], size=12.5, bold=True, color=col, anchor=AN.MIDDLE)
        r = rect(s, x0 + a * dw, y, (b - a) * dw, 0.5, fill=col, radius=0.3)
        text(s, x0 + a * dw, y, (b - a) * dw, 0.5, lab.split(": ")[1] if ": " in lab else lab, size=11.5,
             bold=True, color="FFFFFF", align=AL.CENTER, anchor=AN.MIDDLE)
        if i:
            text(s, x0 + b * dw + 0.2, y, 4.0, 0.5, note, size=12.5, bold=True, color=nc, anchor=AN.MIDDLE)
    java(s, ML, 4.95, 7.4, '''
public boolean overlaps(LocalDate in, LocalDate out) {
    return !cancelled
        && in.isBefore(checkOut)
        && checkIn.isBefore(out);
}''', "Booking.java", size=12)
    rect(s, 8.45, 4.95, 4.18, 1.75, fill=TEAL_SOFT, radius=0.1)
    text(s, 8.7, 5.18, 3.7, 1.3, "Two stays clash when each one starts before the other one ends. "
         "Cancelled bookings never clash.", size=13, color=TEXT, spacing=1.12, anchor=AN.MIDDLE)
    notes(s, "Check-out day is not a night, so a new guest can check in the same day the last one leaves.")


def s12_bill():
    s = d.slide(BG)
    head(s, "03 · Core Java", "Bill = nights × rate + GST")
    steps = [("Nights", "ChronoUnit.DAYS.between(checkIn, checkOut)", "2"),
             ("Room rent", "nights × room.getPricePerNight()", "18,000"),
             ("GST", "5% if rate ≤ Rs. 7,500 a night, else 18%", "3,240"),
             ("Total", "subtotal + GST", "21,240")]
    y = 1.85
    for i, (t, f, v) in enumerate(steps):
        last = i == 3
        rect(s, ML, y, 5.6, 0.98, fill=INK if last else SURFACE, line=None if last else MIST, lw=0.75,
             radius=0.08, shadow_=not last, shalpha=10)
        text(s, ML + 0.3, y + 0.12, 3.6, 0.35, t, size=15, bold=True, color=CREAM if last else TEXT, font=HEAD)
        text(s, ML + 0.3, y + 0.5, 4.0, 0.35, f, size=11, color=MUTED_D if last else MUTED, font=MONO)
        text(s, ML + 3.9, y, 1.45, 0.98, v, size=20, bold=True, color=BRASS_LT if last else BRASS,
             font=HEAD, align=AL.RIGHT, anchor=AN.MIDDLE)
        y += 1.13
    text(s, ML, 6.4, 5.6, 0.3, "Example: Suite 401, 10 → 12 Dec (rates above 7,500 pay 18%).", size=11.5,
         color=MUTED, italic=True)
    terminal(s, 6.8, 1.85, 5.83, BILL, size=9.5, title="Option 5 — View a bill")
    notes(s, "GST slabs on hotel rooms: 5% up to Rs 7,500 a night, 18% above.")


# =====================================================================
# 04 · ROBUST CODE
# =====================================================================
def s13_exceptions():
    s = d.slide(BG)
    head(s, "04 · Robust code", "Our own exception: BookingException")
    java(s, ML, 1.75, 6.9, '''
public class BookingException extends Exception {
    public BookingException(String message) {
        super(message);
    }
}
// Hotel.java - a rule is broken: throw
if (!isAvailable(room, in, out))
    throw new BookingException("Room already booked");

// Main.java - catch it and show the reason
try {
    Booking b = hotel.book(customer, room, in, out);
} catch (BookingException e) {
    Display.error(e.getMessage());
}''', "BookingException.java  ·  Hotel.java  ·  Main.java", size=12)
    x = 8.0
    text(s, x, 1.8, 4.6, 0.4, "Checked exception", size=17, bold=True, font=HEAD)
    text(s, x, 2.2, 4.6, 0.8, "It extends Exception, so the compiler forces every caller of book() "
         "and cancel() to handle it.", size=12.5, color=MUTED, spacing=1.1)
    text(s, x, 3.2, 4.6, 0.3, "MESSAGES IT CARRIES", size=10, bold=True, color=BRASS, letter=150)
    terminal(s, x, 3.55, 4.63, [
        "[ FAIL ] Check-in date cannot be in",
        "         the past.",
        "[ FAIL ] Check-out must be at least",
        "         one day after check-in.",
        "[ FAIL ] Room 102 is already booked",
        "         on some of those nights.",
        "[ FAIL ] Booking 1004 is already",
        "         cancelled.",
    ], size=11.5, title="Terminal", lh=1.15)
    notes(s, "Inheritance: BookingException extends Exception. super(message) passes the text up.")


def s14_files():
    s = d.slide(BG)
    head(s, "04 · Robust code", "bookings.txt keeps every booking")
    # line breakdown
    segs = [("1003", "id"), ("Atharv Bains", "name"), ("9123456789", "phone"), ("atharv@gmail.com", "email"),
            ("P1234567", "ID proof"), ("401", "room"), ("2026-12-10", "check-in"), ("2026-12-12", "check-out"),
            ("false", "cancelled")]
    cpi = 0.106  # inches per char at 12.5pt Courier
    total = sum(len(a) for a, _ in segs) + len(segs) - 1
    x = ML + (CW - total * cpi) / 2
    rect(s, ML, 1.8, CW, 1.15, fill=SURFACE, line=MIST, lw=0.75, radius=0.08)
    for i, (val, lab) in enumerate(segs):
        w = len(val) * cpi
        col = TEAL if i % 2 == 0 else BRASS
        text(s, x, 2.05, w + 0.1, 0.35, val, size=12.5, color=col, bold=True, font=MONO)
        text(s, x - 0.3, 2.55, w + 0.6, 0.5, lab, size=10, color=MUTED, align=AL.CENTER)
        x += w
        if i < len(segs) - 1:
            text(s, x, 2.05, cpi + 0.05, 0.35, "|", size=12.5, color=SLATE, font=MONO)
            x += cpi
    java(s, ML, 3.4, 6.6, '''
// try-with-resources: the file is closed for us
try (BufferedWriter writer = new BufferedWriter(
         new FileWriter("bookings.txt"))) {
    for (Booking b : bookings) {
        writer.write(b.getId() + "|" + ...);
        writer.newLine();
    }
}''', "FileManager.save()", size=12)
    pts = [("check-circle", "First run?", "No file yet — the hotel starts empty."),
           ("search", "Loading", "readLine() + split(\"\\\\|\") turns text back into objects."),
           ("shield", "One bad line", "Skipped with a warning — the rest still load.")]
    y = 3.6
    for ic, t, sub in pts:
        icon_chip(s, ic, 7.75, y, d=0.52, fill=BRASS_SOFT, icol="brass")
        text(s, 8.45, y - 0.02, 4.2, 0.32, t, size=14.5, bold=True, font=HEAD)
        text(s, 8.45, y + 0.3, 4.2, 0.6, sub, size=12, color=MUTED)
        y += 1.0
    notes(s, "File handling with java.io. Each line is parsed inside its own try.")


def s15_streams():
    s = d.slide(BG)
    head(s, "04 · Robust code", "Reports with streams and lambdas")
    java(s, ML, 1.75, 6.1, '''
double revenue = all.stream()
    .filter(b -> !b.isCancelled())  // keep these
    .mapToDouble(b -> b.getTotal()) // bill total
    .sum();                         // add up

long cancelled = all.stream()
    .filter(b -> b.isCancelled())
    .count();''', "Reports.java", size=12)
    rect(s, ML, 4.95, 6.1, 1.3, fill=TEAL_SOFT, radius=0.1)
    para(s, ML + 0.3, 5.1, 5.5, 1.4, [
        {'runs': [("Read it like English: ", 13, TEAL_DK, True, BODY),
                  ("take the bookings, keep the ones not cancelled, turn each into its total, add them up.", 13, TEXT, False, BODY)], 'sp': 1.12, 'sa': 6},
        {'runs': [("b -> b.getTotal()", 12, TEAL_DK, True, MONO), ("  is a lambda: a tiny function with no name.", 12.5, TEXT, False, BODY)], 'sp': 1.1}])
    terminal(s, 7.0, 1.75, 5.63, REPORT, size=9.2, title="Option 7 — Reports")
    notes(s, "Breakdown by room type uses a plain loop over RoomType.values().")


def s16_display():
    s = d.slide(BG)
    head(s, "04 · Robust code", "Display: one class draws every screen")
    rows = [("header(\"BOOK A ROOM\")", "a titled # box"), ("line(text)", "one padded row:  #  text   #"),
            ("step(2, 4, \"Choose a room\")", "[STEP 2/4] progress label"), ("ok(...)  /  error(...)", "[  OK  ] and [ FAIL ] lines"),
            ("info(...)", ">> what the program is doing"), ("progress(\"Saving\")", "the [#####.....] loading bar")]
    y = 1.8
    for m, what in rows:
        card(s, ML, y, 6.3, 0.66)
        text(s, ML + 0.25, y, 3.3, 0.66, m, size=11.5, bold=True, color=TEAL_DK, font=MONO, anchor=AN.MIDDLE)
        text(s, ML + 3.6, y, 2.6, 0.66, what, size=12, color=MUTED, anchor=AN.MIDDLE)
        y += 0.78
    java(s, 7.3, 1.8, 5.33, '''
public static void progress(String text) {
    for (int i = 0; i <= 20; i++) {
        String bar = "#".repeat(i)
                   + ".".repeat(20 - i);
        System.out.print("\\r   " + text
                   + "  [" + bar + "]");
        try {
            Thread.sleep(25);   // pause 25 ms
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}''', "Display.java", size=11)
    terminal(s, 7.3, 5.6, 5.33, ["   Saving to bookings.txt  [##############......] 70%"], size=10, title="Terminal")
    notes(s, "All methods are static: Display.header(...) with no object. \\r returns the cursor to the start of the line.")


def s17_validation():
    s = d.slide(BG)
    head(s, "04 · Robust code", "Bad input never reaches the hotel")
    cols = [("FIELD", 1.7), ("RULE", 3.6), ("ACCEPTED", 3.0), ("REJECTED", 3.63)]
    rows = [("Name", "[A-Za-z ]{2,40}", "Arshpreet Kaur", "Ar5h"),
            ("Phone", "[6-9][0-9]{9}", "9876543210", "98765"),
            ("Email", "text@text.text", "arsh@gmail.com", "riya@gmail"),
            ("ID proof", "[A-Za-z0-9]{6,20}", "P1234567", "1234"),
            ("Dates", "LocalDate.parse + checkDates()", "2026-12-01", "2026-11-01 (past)"),
            ("Room", "must be in the free list", "202", "102 (taken)")]
    x = ML; y = 1.8
    for name, w in cols:
        text(s, x + 0.2, y, w - 0.2, 0.35, name, size=10.5, bold=True, color=BRASS, letter=150)
        x += w
    y = 2.2
    for i, r in enumerate(rows):
        rect(s, ML, y, CW, 0.62, fill=SURFACE if i % 2 == 0 else "F4F3F0", radius=0.15)
        x = ML
        for j, (val, (_, w)) in enumerate(zip(r, cols)):
            style = dict(size=13, color=TEXT, bold=True, font=HEAD) if j == 0 else \
                dict(size=12, color=TEAL_DK, font=MONO) if j == 1 else \
                dict(size=12.5, color="3F7A3A", font=MONO) if j == 2 else dict(size=12.5, color=RED, font=MONO)
            if j >= 2:
                icon(s, "check-circle" if j == 2 else "alert-triangle", x + 0.2, y + 0.18, 0.26, "teal" if j == 2 else "red")
                text(s, x + 0.58, y, w - 0.6, 0.62, val, anchor=AN.MIDDLE, **style)
            else:
                text(s, x + 0.2, y, w - 0.3, 0.62, val, anchor=AN.MIDDLE, **style)
            x += w
        y += 0.7
    text(s, ML, 6.5, CW, 0.4, "readValid() keeps asking until the input matches — the program never crashes on a typo.",
         size=12.5, color=MUTED, italic=True)
    notes(s, "Regex validation in Customer; dates checked by Hotel.checkDates().")


# =====================================================================
# SUMMARY
# =====================================================================
def s18_summary():
    s = d.slide(BG)
    head(s, "Summary", "Java topics, mapped to our code")
    topics = [("Classes & objects", "Room, Customer, Booking"), ("Encapsulation", "private final + getters"),
              ("Constructors", "every model class"), ("static members", "Display, Customer checks"),
              ("Enum", "RoomType"), ("Inheritance", "BookingException"),
              ("Exception handling", "throw, try / catch, checked"), ("ArrayList", "rooms, free-room lists"),
              ("HashMap", "bookings by ID"), ("Comparator", "sorting by check-in"),
              ("Streams & lambdas", "Reports totals"), ("File I/O", "FileManager.java"),
              ("Date API", "LocalDate, ChronoUnit"), ("Regex", "input validation"),
              ("switch + Scanner", "Main menu, Thread.sleep()")]
    cols, gx, gy = 3, 0.25, 0.16
    cw = (CW - 2 * gx) / 3; ch = 0.86
    for i, (t, where) in enumerate(topics):
        r, c = divmod(i, cols)
        x, y = ML + c * (cw + gx), 1.8 + r * (ch + gy)
        card(s, x, y, cw, ch)
        icon_chip(s, "check-circle", x + 0.2, y + 0.21, d=0.44, fill=TEAL if c != 1 else BRASS)
        text(s, x + 0.82, y + 0.12, cw - 1.0, 0.32, t, size=14, bold=True, font=HEAD)
        text(s, x + 0.82, y + 0.46, cw - 1.0, 0.32, where, size=11.5, color=MUTED, font=MONO)
    notes(s, "Fifteen syllabus topics, each used where it fits.")


def s19_thanks():
    s = d.slide(INK, textured=True)
    text(s, 0, 1.0, d.W, 1.0, "Thank you", size=54, bold=True, color=CREAM, font=HEAD, align=AL.CENTER)
    text(s, 0, 2.05, d.W, 0.5, "Hotel Room Booking System — book, bill and track every stay from the terminal.",
         size=15, color=MUTED_D, italic=True, align=AL.CENTER)
    text(s, 0, 2.95, d.W, 0.3, "15 JAVA TOPICS IN ONE PROJECT", size=10, color=BRASS_LT, bold=True, letter=180, align=AL.CENTER)
    rows = [["Classes & objects", "Encapsulation", "Constructors", "static", "Enum", "Inheritance", "Custom exceptions", "ArrayList"],
            ["HashMap", "Comparator", "Streams & lambdas", "File I/O", "LocalDate", "Regex", "Scanner & switch"]]
    for ri, row in enumerate(rows):
        ws = [0.115 * 12 / 11.5 * len(t) * 0.62 + 2 * 0.26 for t in row]
        x = (d.W - (sum(ws) + 0.14 * (len(row) - 1))) / 2
        for t in row:
            x = chip(s, x, 3.35 + ri * 0.55, t, fill=INK_PANEL, tc=CREAM, line=TEAL_LT, size=12, h=0.4, padx=0.26) + 0.14
    text(s, 0, 4.85, d.W, 0.3, "SUBMITTED BY", size=10, color=BRASS_LT, bold=True, letter=180, align=AL.CENTER)
    text(s, 0, 5.18, d.W, 0.4, NAMES, size=14, color=CREAM, bold=True, align=AL.CENTER)
    text(s, 0, 6.2, d.W, 0.5, "Questions?", size=20, color=BRASS_LT, bold=True, align=AL.CENTER)
    notes(s, "Close and invite questions.")


for f in [s01_title, s02_problem, s03_solution, s05_structure, s06_classes, s07_flow, s08_oop,
          s09_enum, s10_collections, s11_overlap, s12_bill, s13_exceptions, s14_files, s19_thanks]:
    f()
d.save(OUT)
print("saved", OUT, len(d.prs.slides), "slides")
