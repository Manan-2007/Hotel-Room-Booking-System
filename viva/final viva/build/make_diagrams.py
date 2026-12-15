"""
Draws the viva diagrams as SVG (one page, diagrams.html), in the Sagewood colours.
shoot.mjs then saves each one as a PNG in ../diagrams/.

    python3 make_diagrams.py && node shoot.mjs diagrams.json
"""
import html

SAGE, SAGE6, SAGE9 = "#6B7F6E", "#5E7261", "#26302A"
MOSS, MIST, IVORY, SAND = "#A7B8A7", "#D9E1D9", "#F4EFE8", "#C9BDAF"
INK, MUTED, LINE, WHITE, SURFACE = "#1F2A22", "#6B766E", "#D8D0C4", "#FFFFFF", "#FBF9F5"
CLAY = "#9A4F40"
FONT = "Inter, Helvetica, Arial, sans-serif"


def esc(s):
    return html.escape(str(s))


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h, self.title, self.parts = w, h, title, []

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=WHITE, stroke=LINE, rx=14, sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def text(self, x, y, s, size=16, weight=400, fill=INK, anchor="start", italic=False, mono=False):
        fam = "'SF Mono', Menlo, Consolas, monospace" if mono else FONT
        st = ' font-style="italic"' if italic else ""
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}"{st}>{esc(s)}</text>')

    def line(self, pts, color=INK, sw=1.6, dash=None, head="arrow", tail=None):
        d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts))
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{head})"' if head else ""
        ms = f' marker-start="url(#{tail})"' if tail else ""
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da}{me}{ms}/>')

    def label(self, x, y, s, size=13, fill=INK, bg=IVORY, anchor="middle", weight=500):
        w = len(s) * size * 0.56 + 14
        x0 = x - w / 2 if anchor == "middle" else x - 7
        self.add(f'<rect x="{x0}" y="{y - size - 3}" width="{w}" height="{size + 10}" rx="6" fill="{bg}"/>')
        self.text(x if anchor == "middle" else x, y, s, size, weight, fill, anchor)

    def box(self, x, y, w, h, title, lines=(), fill=WHITE, head=MIST, title_color=INK, mono=False, sub=None, size=15):
        self.rect(x, y, w, h, fill)
        self.add(f'<path d="M{x},{y + 14} a14,14 0 0 1 14,-14 h{w - 28} a14,14 0 0 1 14,14 v30 h{-w} Z" fill="{head}"/>')
        self.text(x + 16, y + 29, title, 16, 600, title_color)
        if sub:
            self.text(x + w - 16, y + 29, sub, 12, 500, title_color, "end")
        for i, ln in enumerate(lines):
            self.text(x + 16, y + 68 + i * (size + 7), ln, size - 1 if mono else size, 400, INK, mono=mono)

    def svg(self):
        defs = f'''<defs>
  <marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{INK}"/></marker>
  <marker id="arrowsage" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{SAGE6}"/></marker>
  <marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="11" markerHeight="11" orient="auto-start-reverse"><path d="M0,0 L11,6 L0,12" fill="none" stroke="{INK}" stroke-width="1.5"/></marker>
  <marker id="triangle" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="14" markerHeight="14" orient="auto-start-reverse"><path d="M0,0 L13,7 L0,14 z" fill="{WHITE}" stroke="{INK}" stroke-width="1.4"/></marker>
  <marker id="many" viewBox="0 0 20 20" refX="19" refY="10" markerWidth="20" markerHeight="20" orient="auto-start-reverse"><path d="M19,2 L1,10 L19,18 M1,10 L19,10 M6,3 L6,17" fill="none" stroke="{INK}" stroke-width="1.6"/></marker>
  <marker id="one" viewBox="0 0 20 20" refX="19" refY="10" markerWidth="20" markerHeight="20" orient="auto-start-reverse"><path d="M12,2 L12,18 M16,2 L16,18 M1,10 L19,10" fill="none" stroke="{INK}" stroke-width="1.6"/></marker>
</defs>'''
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">'
                f'{defs}<rect width="{self.w}" height="{self.h}" fill="{IVORY}"/>{"".join(self.parts)}</svg>')


def heading(s, title, subtitle):
    s.text(48, 64, title, 30, 600)
    s.text(48, 96, subtitle, 16, 400, MUTED)


# ------------------------------------------------------------------ 1. architecture
def architecture():
    s = Svg(1600, 920, "architecture")
    heading(s, "System architecture", "One request, from the browser to MySQL and back. Every box is code in this project, except the browser, Tomcat and MySQL.")
    # browser
    s.box(48, 190, 250, 330, "Browser", ["HTML5 pages", "CSS3 (style.css)", "Forms: GET / POST", "Links and buttons", "Optional js/app.js (looks only)"], head=SAND)
    # tomcat frame
    s.rect(350, 150, 900, 720, SURFACE, SAGE, 22, 2)
    s.text(372, 182, "Apache Tomcat 10.1  (servlet container)", 16, 600, SAGE6)
    s.box(380, 205, 840, 82, "AuthFilter  implements Filter", ["Runs first for private pages: not logged in -> /login, not ADMIN -> 403"], head=MOSS)
    s.box(380, 315, 400, 250, "Servlets  (controllers)", ["BaseServlet extends HttpServlet", "Home, Rooms, Room, Book, Booking,", "EditBooking, Cancel, MyBookings,", "Login, Register, Logout,", "Admin, AdminBookings, AdminRooms,", "RoomForm, FrontDesk"], head=MIST)
    s.box(840, 315, 380, 250, "JSP views  (WEB-INF/views)", ["home, rooms, room, booking,", "booking-edit, my-bookings,", "login, register, error,", "admin, admin-bookings,", "admin-rooms, admin-room-form", "JSTL + EL, header/footer .jspf"], head=MIST)
    s.box(380, 595, 400, 120, "service  (the rules)", ["BookingService, Report,", "BookingException"], head=SAND)
    s.box(840, 595, 380, 120, "model  (plain objects)", ["Room, Booking, User,", "RoomType, BookingStatus"], head=SAND)
    s.box(380, 745, 840, 100, "dao  (all the SQL)", ["DBConnection, UserDAO, RoomDAO, BookingDAO  ->  Connection, PreparedStatement, ResultSet"], head=MOSS)
    # mysql cylinder
    x, y, w = 1310, 560, 250
    s.add(f'<path d="M{x},{y} v220 a{w/2},30 0 0 0 {w},0 v-220" fill="{WHITE}" stroke="{SAGE}" stroke-width="2"/>')
    s.add(f'<ellipse cx="{x + w/2}" cy="{y}" rx="{w/2}" ry="30" fill="{MIST}" stroke="{SAGE}" stroke-width="2"/>')
    s.text(x + w/2, y + 70, "MySQL 9", 20, 600, INK, "middle")
    s.text(x + w/2, y + 98, "hotel_booking", 15, 500, SAGE6, "middle")
    for i, t in enumerate(["users", "rooms", "bookings"]):
        s.text(x + w/2, y + 135 + i * 26, t, 15, 400, INK, "middle")
    # arrows
    s.line([(298, 260), (380, 260)])
    s.label(330, 245, "1  HTTP request", 12)
    s.line([(580, 287), (580, 315)])
    s.label(640, 305, "2", 12)
    s.line([(780, 400), (840, 400)])
    s.label(810, 388, "5 forward", 12)
    s.line([(580, 565), (580, 595)])
    s.label(616, 586, "3 calls", 12)
    s.line([(580, 715), (580, 745)])
    s.line([(780, 655), (840, 655)], dash="5 4")
    s.label(810, 642, "uses", 12)
    s.line([(1220, 795), (1290, 795), (1290, 690), (1310, 690)], color=SAGE6, sw=2, head="arrowsage")
    s.label(1265, 735, "4 JDBC", 12)
    s.line([(380, 470), (298, 470)], color=SAGE6, sw=2, head="arrowsage")
    s.label(339, 455, "6 HTML page", 12)
    return s


# ------------------------------------------------------------------ 2. ER diagram
def er():
    s = Svg(1600, 860, "er")
    heading(s, "Database: hotel_booking", "3 tables. One user has many bookings; one room has many bookings. Each booking belongs to exactly one user and one room.")

    def table(x, y, w, name, cols, head):
        h = 50 + 34 * len(cols) + 12
        s.rect(x, y, w, h, WHITE, SAGE, 14, 1.8)
        s.add(f'<path d="M{x},{y + 14} a14,14 0 0 1 14,-14 h{w - 28} a14,14 0 0 1 14,14 v36 h{-w} Z" fill="{head}"/>')
        s.text(x + 18, y + 33, name, 19, 600, WHITE if head == SAGE6 else INK)
        for i, (key, col, typ) in enumerate(cols):
            cy = y + 82 + i * 34
            if i:
                s.add(f'<line x1="{x + 12}" y1="{cy - 22}" x2="{x + w - 12}" y2="{cy - 22}" stroke="#EEE8DF"/>')
            if key:
                s.add(f'<rect x="{x + 14}" y="{cy - 16}" width="34" height="21" rx="5" fill="{SAND if key == "FK" else MIST}"/>')
                s.text(x + 31, cy - 1, key, 11, 700, INK, "middle")
            s.text(x + 58, cy, col, 15, 600 if key == "PK" else 400, INK)
            s.text(x + w - 16, cy, typ, 13, 400, MUTED, "end")
        return h

    users = [("PK", "user_id", "INT AUTO_INCREMENT"), ("", "full_name", "VARCHAR(60)"), ("UQ", "email", "VARCHAR(100) UNIQUE"),
             ("", "phone", "CHAR(10)"), ("", "id_proof", "VARCHAR(20)"), ("", "password_hash", "VARCHAR(100)"),
             ("", "role", "ENUM(CUSTOMER, ADMIN)"), ("", "created_at", "DATETIME")]
    bookings = [("PK", "booking_id", "INT from 1001"), ("FK", "user_id", "-> users"), ("FK", "room_number", "-> rooms"),
                ("", "check_in", "DATE"), ("", "check_out", "DATE  CHECK > check_in"), ("", "guests", "INT  CHECK >= 1"),
                ("", "price_per_night", "DECIMAL(10,2)"), ("", "total_amount", "DECIMAL(10,2)"),
                ("", "status", "ENUM(BOOKED ... CANCELLED)"), ("", "booked_at", "DATETIME"),
                ("", "checked_in_at / _out_at", "DATETIME NULL"), ("", "cancelled_at", "DATETIME NULL")]
    rooms = [("PK", "room_number", "INT"), ("", "category", "ENUM(SINGLE ... SUITE)"), ("", "price_per_night", "DECIMAL(10,2)"),
             ("", "capacity", "INT  CHECK 1-6"), ("", "bed_type", "VARCHAR(40)"), ("", "size_sqft", "INT"),
             ("", "view_type", "VARCHAR(30)"), ("", "amenities", "VARCHAR(200)"), ("", "description", "VARCHAR(300)"),
             ("", "photo", "VARCHAR(40)")]
    table(48, 160, 450, "users", users, MIST)
    table(575, 160, 450, "bookings", bookings, SAGE6)
    table(1102, 160, 450, "rooms", rooms, MIST)
    # relationships: users.user_id (row 0) -> bookings.user_id (row 1); rooms.room_number (row 0) -> bookings.room_number (row 2)
    s.line([(498, 237), (536, 237), (536, 271), (575, 271)], head="many", tail="one", sw=1.8)
    s.label(536, 220, "1 to many", 12)
    s.line([(1102, 237), (1064, 237), (1064, 305), (1025, 305)], head="many", tail="one", sw=1.8)
    s.label(1064, 220, "1 to many", 12)
    notes = ["PK = primary key   FK = foreign key (fk_booking_user, fk_booking_room)   UQ = unique",
             "Index idx_room_dates (room_number, check_in, check_out) speeds up the clash check.",
             "price_per_night is copied into each booking, so changing a room's price never changes an old bill."]
    for i, n in enumerate(notes):
        s.text(48, 780 + i * 26, n, 15, 400, MUTED)
    return s


# ------------------------------------------------------------------ 3. UML class diagram
def uml():
    s = Svg(1800, 1200, "uml")
    heading(s, "Class diagram (main classes)", "Packages: model, service, dao, web, util. Hollow triangle = extends / implements. Plain arrow = uses or has.")

    def cls(x, y, w, name, stereo, attrs, ops, head=MIST):
        h = 50 + (len(attrs) * 22) + (14 if attrs else 0) + (len(ops) * 22) + 16
        s.rect(x, y, w, h, WHITE, SAGE, 10, 1.6)
        s.add(f'<path d="M{x},{y + 10} a10,10 0 0 1 10,-10 h{w - 20} a10,10 0 0 1 10,10 v{36 if not stereo else 44} h{-w} Z" fill="{head}"/>')
        ty = y + 28
        if stereo:
            s.text(x + w / 2, y + 18, stereo, 11, 500, MUTED, "middle")
            ty = y + 36
        s.text(x + w / 2, ty, name, 16, 600, INK, "middle")
        top = y + (44 if stereo else 36)
        cy = top + 20
        for a in attrs:
            s.text(x + 12, cy, a, 13, 400, INK, mono=True)
            cy += 22
        if attrs:
            s.add(f'<line x1="{x}" y1="{cy - 12}" x2="{x + w}" y2="{cy - 12}" stroke="{LINE}"/>')
            cy += 8
        for o in ops:
            s.text(x + 12, cy, o, 13, 400, SAGE9, mono=True)
            cy += 22
        return (x, y, w, h)

    # model
    s.rect(40, 140, 820, 610, SURFACE, LINE, 18, 1.2, "6 5")
    s.text(60, 168, "model", 15, 600, SAGE6)
    booking = cls(60, 190, 380, "Booking", None,
                  ["- id : int", "- guest : User", "- room : Room", "- checkIn, checkOut : LocalDate",
                   "- guests : int", "- pricePerNight : double", "- status : BookingStatus"],
                  ["+ getNights() : long", "+ getGst(), getTotal() : double", "+ overlaps(in, out) : boolean",
                   "+ canCancel(), canCheckIn() : boolean", "+ gstRateFor(price) : double  {static}"])
    room = cls(470, 190, 370, "Room", None,
               ["- number : int", "- type : RoomType", "- pricePerNight : double", "- capacity : int", "- photo : String"],
               ["+ getFloor() : int", "+ getGallery() : List<String>", "+ getAmenityItems() : List<Amenity>"])
    user = cls(60, 590, 380, "User", None,
               ["- id, name, email, phone : ...", "- role : Role  (CUSTOMER / ADMIN)"],
               ["+ isAdmin() : boolean", "+ getMaskedIdProof() : String"])
    rtype = cls(470, 500, 175, "RoomType", "«enum»", ["SINGLE, DOUBLE,", "DELUXE, SUITE"], ["+ getPhotos()"], head=SAND)
    bstat = cls(665, 500, 175, "BookingStatus", "«enum»", ["BOOKED, CHECKED_IN,", "CHECKED_OUT,", "CANCELLED"], ["+ holdsRoom()"], head=SAND)
    # service
    s.rect(900, 140, 860, 330, SURFACE, LINE, 18, 1.2, "6 5")
    s.text(920, 168, "service", 15, 600, SAGE6)
    service = cls(920, 190, 420, "BookingService", None, [],
                  ["+ checkDates(in, out)  {static}", "+ takenRooms(in, out) : Set<Integer>", "+ book(user, room, in, out, guests)",
                   "+ changeStay(id, user, in, out, guests)", "+ cancel(id, user)", "+ checkIn(id), checkOut(id)"])
    exc = cls(1370, 190, 370, "BookingException", None, [], ["+ BookingException(message)"], head=SAND)
    exception = cls(1450, 350, 210, "Exception", "java.lang", [], [], head=IVORY)
    report = cls(1370, 300, 0, "", None, [], []) if False else None
    # dao
    s.rect(900, 500, 860, 300, SURFACE, LINE, 18, 1.2, "6 5")
    s.text(920, 528, "dao", 15, 600, SAGE6)
    bdao = cls(920, 550, 300, "BookingDAO", None, [], ["+ insert(con, booking) : int", "+ findById / findByUser / search", "+ lockRoom(con, room)", "+ changeStatus(id, from, to)", "+ updateStay(con, ...)"])
    rdao = cls(1240, 550, 250, "RoomDAO", None, [], ["+ findAll / findByType", "+ insert / update / delete", "+ bookingCounts()"])
    udao = cls(1510, 550, 230, "UserDAO", None, [], ["+ findByEmail(email)", "+ insert(user) : int"])
    dbc = cls(1240, 690, 250, "DBConnection", None, [], ["+ getConnection()  {static}"], head=MOSS)
    # web
    s.rect(40, 830, 1720, 340, SURFACE, LINE, 18, 1.2, "6 5")
    s.text(60, 858, "web", 15, 600, SAGE6)
    httpservlet = cls(60, 880, 250, "HttpServlet", "jakarta.servlet.http", [], [], head=IVORY)
    base = cls(60, 1000, 360, "BaseServlet", "«abstract»", [], ["# show(req, resp, view)", "# redirect(...), flash(...)", "# dateParam(...), intParam(...)"])
    servlets = cls(520, 940, 520, "16 page servlets", "@WebServlet", [],
                   ["Home, Rooms, Room, Book, Booking, EditBooking,", "Cancel, MyBookings, Login, Register, Logout,",
                    "Admin, AdminBookings, AdminRooms, RoomForm, FrontDesk", "doGet() / doPost()"])
    filt = cls(1140, 880, 260, "Filter", "«interface»", [], [], head=IVORY)
    auth = cls(1140, 1000, 260, "AuthFilter", "@WebFilter", [], ["+ doFilter(req, resp, chain)"], head=MOSS)
    util = cls(1440, 940, 300, "util", "Validator, PasswordUtil", [], ["isValidPhone(), isValidEmail() ...", "hash(), matches()  (PBKDF2)"], head=SAND)

    # relationships (anchor points from each box's x, y, width, height)
    bx, by, bw, bh = booking; rx, ry, rw, rh = room; ux, uy, uw, uh = user
    s.line([(bx + bw, by + 90), (rx, by + 90)], head="open")                      # Booking has a Room
    s.line([(bx + 190, by + bh), (bx + 190, uy)], head="open")                    # Booking has a User (guest)
    s.line([(557, ry + rh), (557, 500)], head="open")                             # Room has a RoomType
    s.line([(bx + bw, by + bh - 20), (752, by + bh - 20), (752, 500)], head="open")  # Booking has a BookingStatus
    s.line([(1555, 260), (1555, 350)], head="triangle")                           # BookingException extends Exception
    s.line([(1340, 230), (1370, 230)], head="open", dash="5 4")                   # service throws
    s.label(1355, 215, "throws", 11)
    sx, sy, sw_, sh = service
    s.line([(1070, sy + sh), (1070, 550)], head="open", dash="5 4")              # service uses BookingDAO
    s.line([(1300, sy + sh), (1300, sy + sh + 40), (1365, sy + sh + 40), (1365, 550)], head="open", dash="5 4")
    bdx, bdy, bdw, bdh = bdao; dx, dy, dw, dh = dbc; rdx, rdy, rdw, rdh = rdao; udx, udy, udw, udh = udao
    s.line([(bdx + bdw, dy + 40), (dx, dy + 40)], head="open", dash="5 4")       # BookingDAO -> DBConnection
    s.line([(1365, rdy + rdh), (1365, dy)], head="open", dash="5 4")             # RoomDAO -> DBConnection
    s.line([(1625, udy + udh), (1625, dy + 40), (dx + dw, dy + 40)], head="open", dash="5 4")
    hx, hy, hw, hh = httpservlet; b2x, b2y, b2w, b2h = base; px, py, pw, ph = servlets
    s.line([(185, b2y), (185, hy + hh)], head="triangle")                         # BaseServlet extends HttpServlet
    s.line([(px, b2y + 50), (b2x + b2w, b2y + 50)], head="triangle")             # page servlets extend BaseServlet
    s.label((px + b2x + b2w) / 2, b2y + 35, "extends", 11)
    fx, fy, fw, fh = filt; ax, ay, aw, ah = auth
    s.line([(fx + 130, ay), (fx + 130, fy + fh)], head="triangle", dash="6 4")   # AuthFilter implements Filter
    # page servlets use BookingService: up the gap between the model and service/dao packages
    s.line([(780, py), (780, 815), (880, 815), (880, 300), (920, 300)], head="open", dash="5 4", color=SAGE6)
    s.label(780, 812, "calls BookingService and the DAOs", 11)
    return s


# ------------------------------------------------------------------ 4. sequence diagram: book a room
def sequence():
    s = Svg(1700, 1330, "sequence")
    heading(s, "Booking a room, step by step", "BookServlet -> BookingService.book(): the check and the INSERT run in one transaction, with the room's row locked.")
    lanes = [("Guest's browser", 120), ("AuthFilter", 380), ("BookServlet", 620), ("BookingService", 880), ("BookingDAO", 1160), ("MySQL", 1460)]
    for name, x in lanes:
        s.rect(x - 105, 130, 210, 50, MIST if name != "MySQL" else SAND, SAGE, 12, 1.5)
        s.text(x, 161, name, 15, 600, INK, "middle")
        s.add(f'<line x1="{x}" y1="180" x2="{x}" y2="1190" stroke="{MOSS}" stroke-width="1.5" stroke-dasharray="6 6"/>')
    X = dict(lanes)

    def msg(a, b, y, label, ret=False, code=False):
        s.line([(X[a], y), (X[b] + (-8 if X[b] > X[a] else 8), y)], dash="6 4" if ret else None, color=SAGE6 if ret else INK)
        mid = (X[a] + X[b]) / 2
        s.label(mid, y - 9, label, 12, fill=INK, weight=500)

    def self_(a, y, label):
        x = X[a]
        s.line([(x, y), (x + 60, y), (x + 60, y + 26), (x + 8, y + 26)])
        s.label(x + 70, y + 8, label, 12, anchor="start")

    y = 230
    msg("Guest's browser", "AuthFilter", y, "POST /book  room=302, dates, guests"); y += 55
    msg("AuthFilter", "BookServlet", y, "logged in: chain.doFilter()"); y += 55
    msg("BookServlet", "BookingService", y, "book(user, 302, in, out, 2)"); y += 50
    self_("BookingService", y, "checkDates(), capacity check"); y += 75
    msg("BookingService", "MySQL", y, "con.setAutoCommit(false)   (start transaction)"); y += 55
    msg("BookingService", "BookingDAO", y, "lockRoom(con, 302)"); y += 45
    msg("BookingDAO", "MySQL", y, "SELECT ... FOR UPDATE"); y += 45
    msg("MySQL", "BookingDAO", y, "row locked: other bookings of 302 wait", ret=True); y += 55
    msg("BookingService", "BookingDAO", y, "findActiveForRoom(con, 302)"); y += 45
    msg("BookingDAO", "MySQL", y, "SELECT bookings WHERE room = ? AND status IN (...)"); y += 45
    msg("BookingDAO", "BookingService", y, "List<Booking>", ret=True); y += 50
    self_("BookingService", y, "for each: other.overlaps(in, out)?"); y += 75
    msg("BookingService", "BookingDAO", y, "insert(con, booking)"); y += 45
    msg("BookingDAO", "MySQL", y, "INSERT INTO bookings ... (PreparedStatement)"); y += 45
    msg("MySQL", "BookingService", y, "new booking_id (generated key)", ret=True); y += 55
    msg("BookingService", "MySQL", y, "con.commit()   (save + release the lock)"); y += 55
    msg("BookingService", "BookServlet", y, "Booking", ret=True); y += 55
    msg("BookServlet", "Guest's browser", y, "302 redirect -> /booking?id=1010  (the bill)", ret=True); y += 45
    # alt frame
    s.rect(770, y, 860, 92, "none", CLAY, 10, 1.5, "6 4")
    s.add(f'<rect x="770" y="{y}" width="140" height="28" rx="8" fill="{CLAY}"/>')
    s.text(840, y + 19, "if a stay clashes", 13, 600, WHITE, "middle")
    s.text(930, y + 50, "con.rollback()  ->  throw new BookingException(\"Room 302 is already booked ...\")", 14, 500, CLAY)
    s.text(930, y + 76, "BookServlet catches it, shows the message and sends the guest back to the room page.", 14, 400, INK)
    return s


# ------------------------------------------------------------------ 5. booking states
def states():
    s = Svg(1600, 640, "states")
    heading(s, "The life of a booking", "BookingStatus enum. Only BOOKED and CHECKED_IN hold the room (holdsRoom()), so cancelled and finished stays free it.")

    def state(x, y, name, label, fill, color=INK):
        s.rect(x, y, 250, 96, fill, SAGE, 48, 1.8)
        s.text(x + 125, y + 44, name, 19, 600, color, "middle")
        s.text(x + 125, y + 70, label, 14, 400, color, "middle")

    s.add(f'<circle cx="90" cy="290" r="16" fill="{INK}"/>')
    state(190, 242, "BOOKED", "shown as Confirmed", MIST)
    state(640, 242, "CHECKED_IN", "guest is staying", SAGE6, WHITE)
    state(1090, 242, "CHECKED_OUT", "bill paid", SAND)
    state(640, 452, "CANCELLED", "kept in the history", "#F4E4DE")
    for cx, cy in [(1460, 290), (1010, 500)]:
        s.add(f'<circle cx="{cx}" cy="{cy}" r="17" fill="none" stroke="{INK}" stroke-width="2"/><circle cx="{cx}" cy="{cy}" r="10" fill="{INK}"/>')
    s.line([(106, 290), (190, 290)])
    s.label(148, 272, "book", 12)
    s.line([(440, 290), (640, 290)])
    s.label(540, 272, "check in (front desk)", 12)
    s.text(540, 320, "from the check-in date", 12, 400, MUTED, "middle")
    s.line([(890, 290), (1090, 290)])
    s.label(990, 272, "check out (front desk)", 12)
    s.line([(1340, 290), (1443, 290)])
    s.line([(315, 338), (315, 500), (640, 500)])
    s.label(470, 482, "cancel (guest or desk)", 12)
    s.text(470, 528, "until the day before check-in", 12, 400, MUTED, "middle")
    s.line([(890, 500), (993, 500)])
    # self loop on BOOKED
    s.add(f'<path d="M260,242 C250,170 380,170 370,242" fill="none" stroke="{INK}" stroke-width="1.6" marker-end="url(#arrow)"/>')
    s.label(315, 178, "change dates / guests", 12)
    s.text(48, 600, "Each change is one UPDATE ... SET status = ?, <time column> = ? WHERE booking_id = ? AND status = ?  (BookingDAO.changeStatus)", 15, 400, MUTED)
    return s


# ------------------------------------------------------------------ 6. use cases
def usecases():
    s = Svg(1600, 900, "usecases")
    heading(s, "Who does what", "Use cases of the two kinds of user. Guests use the website; the front desk uses the dashboard.")

    def actor(x, y, name):
        s.add(f'<circle cx="{x}" cy="{y}" r="22" fill="none" stroke="{INK}" stroke-width="2"/>')
        s.add(f'<path d="M{x},{y + 22} v70 M{x - 40},{y + 50} h80 M{x},{y + 92} l-32,52 M{x},{y + 92} l32,52" stroke="{INK}" stroke-width="2" fill="none"/>')
        s.text(x, y + 180, name, 17, 600, INK, "middle")

    s.rect(300, 140, 1000, 720, SURFACE, SAGE, 24, 2)
    s.text(320, 172, "Sagewood website", 16, 600, SAGE6)
    actor(150, 380, "Guest")
    actor(1450, 380, "Front desk")
    guest = ["Browse rooms and photos", "Search by room type", "Check availability for dates", "Register and log in",
             "Book a room (see the bill first)", "Change dates or guests", "Cancel a booking", "See bills and booking history"]
    desk = ["See the room board and revenue", "Check guests in", "Check guests out (take payment)", "Search and filter all bookings",
            "Add, edit and delete rooms", "Open any booking's bill"]
    for i, t in enumerate(guest):
        y = 215 + i * 78
        s.add(f'<ellipse cx="560" cy="{y}" rx="200" ry="30" fill="{WHITE}" stroke="{SAGE}" stroke-width="1.6"/>')
        s.text(560, y + 5, t, 15, 500, INK, "middle")
        s.add(f'<line x1="190" y1="430" x2="360" y2="{y}" stroke="{MOSS}" stroke-width="1.4"/>')
    for i, t in enumerate(desk):
        y = 250 + i * 90
        s.add(f'<ellipse cx="1040" cy="{y}" rx="210" ry="30" fill="{MIST}" stroke="{SAGE}" stroke-width="1.6"/>')
        s.text(1040, y + 5, t, 15, 500, INK, "middle")
        s.add(f'<line x1="1410" y1="430" x2="1250" y2="{y}" stroke="{MOSS}" stroke-width="1.4"/>')
    s.text(800, 840, "Log in is needed for booking and everything after it (AuthFilter). Front desk pages need the ADMIN role.", 14, 400, MUTED, "middle")
    return s


# ------------------------------------------------------------------ 7. JDBC steps
def jdbc():
    s = Svg(1600, 560, "jdbc")
    heading(s, "JDBC in five steps", "What every DAO method does. try-with-resources closes the ResultSet, the statement and the connection, even after an error.")
    steps = [("1", "Load the driver", ["Class.forName(", "  \"com.mysql.cj.jdbc.Driver\")"], "DBConnection static block"),
             ("2", "Open a connection", ["DriverManager", "  .getConnection(url,", "                user, pw)"], "settings from db.properties"),
             ("3", "Prepare the SQL", ["con.prepareStatement(", "  \"... WHERE id = ?\")", "ps.setInt(1, id)"], "the ? stops SQL injection"),
             ("4", "Run it", ["ps.executeQuery()", "ps.executeUpdate()"], "SELECT gives a ResultSet; INSERT / UPDATE / DELETE give a row count"),
             ("5", "Read the rows", ["while (rs.next())", "  list.add(mapRoom(rs));"], "each row becomes a Java object")]
    for i, (n, title, code, note) in enumerate(steps):
        x = 48 + i * 306
        s.rect(x, 150, 286, 330, WHITE, SAGE, 18, 1.6)
        s.add(f'<circle cx="{x + 40}" cy="{196}" r="22" fill="{SAGE6}"/>')
        s.text(x + 40, 203, n, 18, 700, WHITE, "middle")
        s.text(x + 22, 262, title, 19, 600)
        for j, c in enumerate(code):
            s.text(x + 22, 300 + j * 22, c, 13.5, 400, SAGE9, mono=True)
        nw, line, ys = note.split(" "), "", 420
        for w in nw:
            if len(line + " " + w) > 32:
                s.text(x + 22, ys, line.strip(), 13.5, 400, MUTED); ys += 21; line = ""
            line += " " + w
        s.text(x + 22, ys, line.strip(), 13.5, 400, MUTED)
        if i < 4:
            s.line([(x + 286, 315), (x + 306, 315)])
    return s


diagrams = [architecture(), er(), uml(), sequence(), states(), usecases(), jdbc()]
page = ["<!DOCTYPE html><html><head><meta charset='utf-8'>",
        "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap'>",
        "<style>body{margin:0;background:#ccc} figure{margin:0 0 20px;display:inline-block;line-height:0} svg{display:block}</style></head><body>"]
for d in diagrams:
    page.append(f"<figure id='{d.title}'>{d.svg()}</figure><br>")
page.append("</body></html>")
open("diagrams.html", "w").write("\n".join(page))
import json
jobs = [{"type": "png", "file": "diagrams.html", "out": f"../diagrams/{i + 1:02d}-{d.title}.png",
         "width": 1800, "height": 1200, "scale": 2, "selector": f"#{d.title}"} for i, d in enumerate(diagrams)]
json.dump({"base": "", "jobs": jobs}, open("diagrams.json", "w"), indent=1)
print("wrote diagrams.html with", len(diagrams), "diagrams")
