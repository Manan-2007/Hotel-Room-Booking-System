"""
End-to-end tests for the Sagewood website, run against the real server and the real MySQL database.

    python3 tests/functional_tests.py

Before running: reset the demo data (database/01 + 02), start the site (./mvnw package cargo:run).
Each test sends real HTTP requests like a browser would, then checks the page AND the rows in MySQL.
Results go to tests/results.json and tests/TEST_REPORT.md (expected, actual, pass/fail for every case).

Environment variables (optional):
  HOTEL_URL          default http://localhost:8081/hotel
  MYSQL_LOGIN_PATH   a mysql_config_editor login path for reading the database (default: cer_local)
"""
import datetime as dt
import http.cookiejar
import json
import os
import re
import subprocess
import threading
import urllib.error
import urllib.parse
import urllib.request

BASE = os.environ.get("HOTEL_URL", "http://localhost:8081/hotel")
LOGIN_PATH = os.environ.get("MYSQL_LOGIN_PATH", "cer_local")
MYSQL = "/usr/local/mysql/bin/mysql" if os.path.exists("/usr/local/mysql/bin/mysql") else "mysql"
TODAY = dt.date.today()
ADMIN = ("frontdesk@sagewood.test", "Sagewood@123")   # demo accounts from database/02_sample_data.sql
GUEST = "Guest@123"

results = []


def day(n):
    return (TODAY + dt.timedelta(days=n)).isoformat()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class Browser:
    """Keeps cookies like a browser, but does not follow redirects so we can check where they point."""

    def __init__(self):
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar), NoRedirect)

    def request(self, path, data=None):
        body = urllib.parse.urlencode(data).encode() if data is not None else None
        try:
            r = self.opener.open(urllib.request.Request(BASE + path, data=body))
            return r.status, r.read().decode(), r.headers.get("Location", "")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode(errors="ignore"), e.headers.get("Location", "")

    def get(self, path):
        return self.request(path)

    @staticmethod
    def local(loc):
        """http://localhost:8081/hotel/booking?id=5 -> /booking?id=5"""
        return loc.split(urllib.parse.urlparse(BASE).path, 1)[-1] or "/"

    def post(self, path, data):
        """POST a form. Like a browser, it then opens the page it is redirected to, which also
        shows (and so uses up) any one-time message. Returns the POST's own status and Location."""
        status, html, loc = self.request(path, data)
        if status in (301, 302, 303) and loc:
            self.get(self.local(loc))
        return status, html, loc

    def follow(self, path, data=None):
        """POST (or GET), then return the page the redirect points to, with its one-time message."""
        status, html, loc = self.request(path, data)
        if status in (301, 302, 303) and loc:
            return self.get(self.local(loc))
        return status, html, loc

    def login(self, email, password, path="/login"):
        return self.post(path, {"email": email, "password": password})


def sql(query):
    """Runs a query with the mysql command-line client and returns the rows as lists of strings."""
    out = subprocess.run([MYSQL, f"--login-path={LOGIN_PATH}", "-N", "-B", "hotel_booking", "-e", query],
                         capture_output=True, text=True, check=True).stdout
    return [line.split("\t") for line in out.strip().splitlines() if line]


def notice(html):
    """The one-time message at the top of a page, or ''."""
    m = (re.search(r'class="notice notice-error"[^>]*>.*?<strong>[^<]*</strong><span>(.*?)</span>', html, re.S)
         or re.search(r'class="notice"[^>]*>.*?<strong>[^<]*</strong><span>(.*?)</span>', html, re.S))
    return re.sub(r"\s+", " ", m.group(1)).strip().replace("&#039;", "'") if m else ""


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).replace("&#039;", "'")


def case(cid, area, name, expected, fn):
    try:
        actual, ok = fn()
    except Exception as e:  # a crash is a failure, with the reason
        actual, ok = f"error: {e}", False
    results.append({"id": cid, "area": area, "name": name, "expected": expected,
                    "actual": actual, "status": "PASS" if ok else "FAIL"})
    print(f"{'PASS' if ok else 'FAIL'}  {cid}  {name}  ->  {actual}")


# ---------------------------------------------------------------------------------------------
# Rooms, search and availability (no login)
# ---------------------------------------------------------------------------------------------
anon = Browser()


def t_home():
    s, html, _ = anon.get("/")
    m = re.search(r"(\d+) of (\d+) rooms free tonight", html)
    return f"HTTP {s}, '{m.group(0) if m else 'no count'}'", s == 200 and m and m.group(2) == "10"


case("T01", "Rooms", "Home page loads and counts tonight's free rooms",
     "HTTP 200 and 'x of 10 rooms free tonight'", t_home)


def t_rooms_all():
    s, html, _ = anon.get(f"/rooms?checkIn={day(30)}&checkOut={day(32)}")
    n = html.count('class="room-card')
    return f"HTTP {s}, {n} room cards", s == 200 and n == 10


case("T02", "Rooms", "Rooms page lists every room for free future dates", "10 room cards", t_rooms_all)


def t_by_type():
    s, html, _ = anon.get(f"/rooms?checkIn={day(30)}&checkOut={day(32)}&type=DELUXE")
    titles = re.findall(r"<h3>(\w+) room", html)
    return f"{len(titles)} cards: {sorted(set(titles))}", titles == ["Deluxe", "Deluxe"]


case("T03", "Rooms", "Search by category (Deluxe)", "2 cards, both Deluxe", t_by_type)


def t_availability_tonight():
    s, html, _ = anon.get(f"/rooms?checkIn={day(0)}&checkOut={day(1)}")
    cards = re.findall(r'<article class="room-card ([^"]*)">.*?Room (\d{3})</span>', html, re.S)
    taken = sorted(no for cls, no in cards if "is-taken" in cls)
    return f"taken tonight: {taken}", taken == ["102", "301"]


case("T04", "Rooms", "Availability for tonight marks booked rooms as taken",
     "rooms 102 (arriving) and 301 (staying) taken", t_availability_tonight)


def t_bad_dates(ci, co, msg):
    def run():
        s, html, _ = anon.get(f"/rooms?checkIn={ci}&checkOut={co}")
        found = msg in text(html)
        return (f"message shown: '{msg}'" if found else "message missing"), found
    return run


case("T05", "Validation", "Check-out before check-in is refused",
     "'Check-out must be at least one day after check-in.'",
     t_bad_dates(day(5), day(3), "Check-out must be at least one day after check-in."))
case("T06", "Validation", "Check-in in the past is refused", "'Check-in can't be in the past.'",
     t_bad_dates(day(-2), day(1), "Check-in can't be in the past."))
case("T07", "Validation", "A stay longer than 30 nights is refused", "'One booking can be at most 30 nights.'",
     t_bad_dates(day(2), day(40), "One booking can be at most 30 nights."))


def t_room_page():
    s, html, _ = anon.get("/room?no=302")
    ok = s == 200 and "₹4,000" in html and "Mini bar" in html and "Deluxe room 302" in html
    return f"HTTP {s}, price and amenities {'shown' if ok else 'missing'}", ok


case("T08", "Rooms", "Room details page", "Deluxe room 302, ₹4,000 and its amenities", t_room_page)


def t_404():
    s, _, _ = anon.get("/room?no=999")
    return f"HTTP {s}", s == 404


case("T09", "Rooms", "A room that doesn't exist", "HTTP 404 page", t_404)


def t_bill(no, total):
    def run():
        s, html, _ = anon.get(f"/room?no={no}&checkIn={day(60)}&checkOut={day(62)}")
        m = re.search(r'<tr class="total"><td>Total</td>\s*<td>₹([\d,\.]+)</td>', html)
        got = m.group(1) if m else "none"
        return f"total ₹{got}", got == total
    return run


case("T10", "Billing", "Bill preview, Suite 401 for 2 nights (18% GST)", "₹21,240.00 (18,000 + 3,240)",
     t_bill(401, "21,240.00"))
case("T11", "Billing", "Bill preview, Deluxe 301 for 2 nights (5% GST)", "₹8,400.00 (8,000 + 400)",
     t_bill(301, "8,400.00"))

# ---------------------------------------------------------------------------------------------
# Registration and login
# ---------------------------------------------------------------------------------------------
new = Browser()
NEW_EMAIL = f"test.guest.{TODAY.strftime('%m%d')}@example.com"
form = {"name": "Test Guest", "email": NEW_EMAIL, "phone": "9811122233", "idProof": "TEST123456",
        "password": "testpass1", "confirm": "testpass1"}


def t_reg_phone():
    s, html, _ = new.post("/register", dict(form, phone="12345"))
    ok = "Enter a 10-digit mobile number" in html
    return ("phone error shown" if ok else "no error"), ok


case("T12", "Accounts", "Register with a wrong phone number", "error under the phone box", t_reg_phone)


def t_reg_mismatch():
    s, html, _ = new.post("/register", dict(form, confirm="different1"))
    ok = "The two passwords are different." in html
    return ("password error shown" if ok else "no error"), ok


case("T13", "Accounts", "Register with two different passwords", "'The two passwords are different.'",
     t_reg_mismatch)


def t_reg_ok():
    s, _, loc = new.post("/register", form)
    rows = sql(f"SELECT full_name, role FROM users WHERE email = '{NEW_EMAIL}'")
    ok = s == 302 and rows == [["Test Guest", "CUSTOMER"]]
    return f"HTTP {s} -> {loc.split('/hotel')[-1]}, DB row {rows}", ok


case("T14", "Accounts", "Register a new customer", "redirect, and a CUSTOMER row in the users table", t_reg_ok)


def t_reg_dup():
    s, html, _ = Browser().post("/register", form)
    ok = "There is already an account with this email" in html
    return ("duplicate refused" if ok else "not refused"), ok


case("T15", "Accounts", "Register the same email twice", "'There is already an account with this email'",
     t_reg_dup)


def t_hash():
    h = sql(f"SELECT password_hash FROM users WHERE email = '{NEW_EMAIL}'")[0][0]
    ok = "testpass1" not in h and len(h.split(":")) == 2
    return f"stored as salt:hash ({len(h)} chars)", ok


case("T16", "Security", "The password is not stored as typed", "a salt:hash value, never 'testpass1'", t_hash)


def t_login_bad():
    s, html, _ = Browser().login("atharv@example.com", "wrong-password")
    ok = "That email and password don't match an account." in text(html)
    return ("refused with message" if ok else "not refused"), ok


case("T17", "Accounts", "Log in with a wrong password", "'That email and password don't match an account.'",
     t_login_bad)

atharv = Browser()


def t_login_ok():
    s, _, loc = atharv.login("atharv@example.com", GUEST)
    return f"HTTP {s} -> {loc.split('/hotel')[-1] or '/'}", s == 302 and loc.endswith("/hotel/")


case("T18", "Accounts", "Log in as a customer", "redirect to the home page", t_login_ok)


def t_needs_login():
    s, _, loc = Browser().get("/my-bookings")
    return f"HTTP {s} -> {loc.split('/hotel')[-1]}", s == 302 and "/login?next=%2Fmy-bookings" in loc


case("T19", "Security", "A private page without logging in", "redirect to /login?next=/my-bookings",
     t_needs_login)


def t_next():
    b = Browser()
    s, _, loc = b.post("/login", {"email": "riya@example.com", "password": GUEST, "next": "/my-bookings"})
    return f"redirect -> {loc.split('/hotel')[-1]}", loc.endswith("/hotel/my-bookings")


case("T20", "Accounts", "After logging in, the guest goes back to the page they wanted", "redirect to /my-bookings",
     t_next)


def t_open_redirect():
    b = Browser()
    s, _, loc = b.post("/login", {"email": "riya@example.com", "password": GUEST, "next": "//evil.example"})
    return f"redirect -> {loc}", "evil" not in loc


case("T21", "Security", "Login refuses to redirect to another website", "stays on the site", t_open_redirect)


def t_customer_admin():
    s, _, _ = atharv.get("/admin")
    return f"HTTP {s}", s == 403


case("T22", "Security", "A customer opens the front desk", "HTTP 403", t_customer_admin)


def t_others_booking():
    s, _, _ = atharv.get("/booking?id=1003")   # 1003 belongs to Manan
    return f"HTTP {s}", s == 404


case("T23", "Security", "A customer opens someone else's booking", "HTTP 404 (not shown)", t_others_booking)

# ---------------------------------------------------------------------------------------------
# Booking, changing and cancelling
# ---------------------------------------------------------------------------------------------
state = {}


def t_book():
    s, _, loc = atharv.post("/book", {"room": "203", "checkIn": day(30), "checkOut": day(33), "guests": "2"})
    m = re.search(r"booking\?id=(\d+)", loc)
    if not m:
        return f"HTTP {s} -> {loc}", False
    bid = m.group(1)
    state["id"] = bid
    row = sql(f"SELECT room_number, check_in, check_out, guests, status, total_amount FROM bookings WHERE booking_id = {bid}")
    ok = row == [["203", day(30), day(33), "2", "BOOKED", "7875.00"]]
    return f"booking {bid}; DB {row[0] if row else None}", ok


case("T24", "Booking", "Book room 203 for 3 nights", "new BOOKED row, total ₹7,875.00 (7,500 + 5% GST)", t_book)


def t_double():
    before = sql("SELECT COUNT(*) FROM bookings")[0][0]
    s, html, loc = atharv.follow("/book", {"room": "203", "checkIn": day(31), "checkOut": day(34), "guests": "1"})
    after = sql("SELECT COUNT(*) FROM bookings")[0][0]
    msg = notice(html)
    ok = before == after and "already booked on some of those nights" in msg
    return f"'{msg}', rows {before} -> {after}", ok


case("T25", "Booking", "Book the same room for overlapping nights", "refused, no new row", t_double)


def t_back_to_back():
    s, _, loc = atharv.post("/book", {"room": "203", "checkIn": day(33), "checkOut": day(35), "guests": "1"})
    m = re.search(r"booking\?id=(\d+)", loc)
    if m:
        state["b2b"] = m.group(1)
    return f"-> {loc.split('/hotel')[-1]}", bool(m)


case("T26", "Booking", "Arrive on the day the last guest leaves", "allowed (stays touch but don't overlap)",
     t_back_to_back)


def t_capacity():
    s, html, _ = atharv.follow("/book", {"room": "101", "checkIn": day(30), "checkOut": day(31), "guests": "3"})
    msg = notice(html)
    return f"'{msg}'", "is for 1 guest at most" in msg


case("T27", "Booking", "More guests than the room sleeps", "'Room 101 is for 1 guest at most.'", t_capacity)


def t_race():
    before = int(sql(f"SELECT COUNT(*) FROM bookings WHERE room_number = 204 AND check_in = '{day(50)}'")[0][0])
    codes = []

    def worker():
        b = Browser()
        b.login("riya@example.com", GUEST)
        s, _, loc = b.post("/book", {"room": "204", "checkIn": day(50), "checkOut": day(52), "guests": "1"})
        codes.append("booked" if "booking?id=" in loc else "refused")

    threads = [threading.Thread(target=worker) for _ in range(8)]
    for t in threads: t.start()
    for t in threads: t.join()
    after = int(sql(f"SELECT COUNT(*) FROM bookings WHERE room_number = 204 AND check_in = '{day(50)}' AND status = 'BOOKED'")[0][0])
    return f"{codes.count('booked')} booked, {codes.count('refused')} refused; DB rows {before} -> {after}", \
        codes.count("booked") == 1 and after == 1


case("T28", "Booking", "8 people book the same room at the same moment (threads)",
     "exactly 1 booking saved, 7 refused", t_race)


def t_my_bookings():
    s, html, _ = atharv.get("/my-bookings")
    ok = s == 200 and f"Booking #{state.get('id')}" in html
    return f"HTTP {s}, booking {state.get('id')} {'listed' if ok else 'missing'}", ok


case("T29", "Booking", "The new booking appears in My bookings", "listed with its status", t_my_bookings)


def t_change():
    bid = state["id"]
    s, html, _ = atharv.follow("/booking/edit", {"id": bid, "checkIn": day(40), "checkOut": day(42), "guests": "2"})
    row = sql(f"SELECT check_in, check_out, total_amount FROM bookings WHERE booking_id = {bid}")[0]
    return f"DB {row}", row == [day(40), day(42), "5250.00"]


case("T30", "Booking", "Change the dates of a booking", "DB has the new dates and total ₹5,250.00", t_change)


def t_change_clash():
    bid = state["id"]
    # 1001..1009 demo data: room 203 is free, but our own back-to-back booking holds day 33-35
    s, html, _ = atharv.follow("/booking/edit", {"id": bid, "checkIn": day(32), "checkOut": day(34), "guests": "2"})
    msg = notice(html)
    row = sql(f"SELECT check_in FROM bookings WHERE booking_id = {bid}")[0][0]
    return f"'{msg}', check-in still {row}", "already booked" in msg and row == day(40)


case("T31", "Booking", "Change the dates onto nights that are taken", "refused, dates unchanged", t_change_clash)


def t_cancel():
    bid = state["id"]
    s, html, _ = atharv.follow("/cancel", {"id": bid})
    row = sql(f"SELECT status, cancelled_at IS NOT NULL FROM bookings WHERE booking_id = {bid}")[0]
    return f"'{notice(html)}', DB {row}", row == ["CANCELLED", "1"]


case("T32", "Booking", "Cancel a booking", "status CANCELLED and cancelled_at set", t_cancel)


def t_cancel_again():
    s, html, _ = atharv.follow("/cancel", {"id": state["id"]})
    msg = notice(html)
    return f"'{msg}'", "is already cancelled" in msg


case("T33", "Booking", "Cancel the same booking again", "'Booking ... is already cancelled.'", t_cancel_again)


def t_freed():
    s, html, _ = anon.get(f"/rooms?checkIn={day(40)}&checkOut={day(42)}&type=DOUBLE")
    m = re.search(r'<article class="room-card ([^"]*)">.*?Room 203</span>', html, re.S)
    free = m and "is-taken" not in m.group(1)
    return f"room 203 {'free' if free else 'taken'}", bool(free)


case("T34", "Booking", "A cancelled booking frees the room", "room 203 shows as free for those dates", t_freed)


def t_cancel_today():
    b = Browser()
    b.login("arshpreet@example.com", GUEST)
    s, html, _ = b.follow("/cancel", {"id": "1005"})   # 1005 starts today
    msg = notice(html)
    return f"'{msg}'", "until the day before check-in" in msg


case("T35", "Booking", "Cancel on the day of check-in", "refused: only until the day before", t_cancel_today)

# ---------------------------------------------------------------------------------------------
# Front desk
# ---------------------------------------------------------------------------------------------
desk = Browser()


def t_admin_login():
    s, _, loc = desk.login(*ADMIN, path="/admin/login")
    s2, html, _ = desk.get("/admin")
    ok = loc.endswith("/hotel/admin") and s2 == 200 and "Room status tonight" in html
    return f"redirect -> /admin, dashboard HTTP {s2}", ok


case("T36", "Front desk", "Log in on the front desk login page", "dashboard with the room board", t_admin_login)


def t_desk_needs_desk_login():
    s, _, loc = Browser().get("/admin/bookings")
    return f"HTTP {s} -> {loc.split('/hotel')[-1]}", s == 302 and "/admin/login?next=%2Fadmin%2Fbookings" in loc


case("T52", "Two interfaces", "Front desk page without logging in", "sent to the front desk login, not the guest one",
     t_desk_needs_desk_login)


def t_admin_on_guest_login():
    s, html, _ = Browser().login(*ADMIN)
    ok = s == 200 and "Front desk accounts use the front desk login." in text(html)
    return ("refused, link to front desk login" if ok else f"HTTP {s}"), ok


case("T53", "Two interfaces", "Front desk account on the guest login", "refused with a link to the front desk login",
     t_admin_on_guest_login)


def t_guest_on_desk_login():
    s, html, _ = Browser().login("atharv@example.com", GUEST, path="/admin/login")
    ok = s == 200 and "This login is for front desk staff." in text(html)
    return ("refused, link to guest login" if ok else f"HTTP {s}"), ok


case("T54", "Two interfaces", "Guest account on the front desk login", "refused: staff only", t_guest_on_desk_login)


def t_checkin():
    s, html, _ = desk.follow("/admin/check-in", {"id": "1005"})
    row = sql("SELECT status, checked_in_at IS NOT NULL FROM bookings WHERE booking_id = 1005")[0]
    return f"'{notice(html)}', DB {row}", row == ["CHECKED_IN", "1"]


case("T37", "Front desk", "Check in a guest arriving today (1005)", "CHECKED_IN with a time", t_checkin)


def t_checkin_future():
    s, html, _ = desk.follow("/admin/check-in", {"id": "1007"})
    msg = notice(html)
    return f"'{msg}'", "The guest can check in from that day." in msg


case("T38", "Front desk", "Check in a booking that starts in 10 days", "refused with the start date", t_checkin_future)


def t_checkout():
    s, html, _ = desk.follow("/admin/check-out", {"id": "1004"})
    row = sql("SELECT status, checked_out_at IS NOT NULL FROM bookings WHERE booking_id = 1004")[0]
    msg = notice(html)
    return f"'{msg}', DB {row}", row == ["CHECKED_OUT", "1"] and "₹5,250.00" in msg


case("T39", "Front desk", "Check out a guest leaving today (1004)", "CHECKED_OUT, bill ₹5,250.00 shown", t_checkout)


def t_checkout_again():
    s, html, _ = desk.follow("/admin/check-out", {"id": "1004"})
    msg = notice(html)
    return f"'{msg}'", "has already checked out" in msg


case("T40", "Front desk", "Check out the same guest again", "refused", t_checkout_again)


def t_search():
    s, html, _ = desk.get("/admin/bookings?q=riya")
    names = set(re.findall(r'<td class="guest"><b>([^<]+)</b>', html))
    return f"guests found: {sorted(names)}", names == {"Riya Sharma"}


case("T41", "Front desk", "Search bookings for 'riya'", "only Riya Sharma's bookings", t_search)


def t_filter():
    s, html, _ = desk.get("/admin/bookings?status=CANCELLED")
    statuses = set(re.findall(r'class="status status-([a-z_]+)"', html))
    return f"statuses shown: {sorted(statuses)}", statuses == {"cancelled"}


case("T42", "Front desk", "Filter bookings by status (Cancelled)", "only cancelled bookings", t_filter)


def t_injection():
    s, html, _ = desk.get("/admin/bookings?q=" + urllib.parse.quote("' OR '1'='1"))
    n = html.count('<td class="guest">')
    return f"HTTP {s}, {n} rows", s == 200 and n == 0


case("T43", "Security", "SQL injection in the search box", "no rows and no error (PreparedStatement)", t_injection)


def t_xss():
    s, html, _ = desk.get("/admin/bookings?q=" + urllib.parse.quote("<script>alert(1)</script>"))
    ok = "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html
    return ("escaped" if ok else "NOT escaped"), ok


case("T44", "Security", "HTML typed into the search box", "shown as text, not run", t_xss)

room_form = {"number": "205", "type": "DOUBLE", "price": "2600", "capacity": "2", "bedType": "Queen bed",
             "size": "250", "view": "Garden", "amenities": "Wi-Fi, Air conditioning, Smart TV",
             "description": "A test room added during the functional tests.", "photo": "double-1"}


def t_add_room():
    s, _, loc = desk.post("/admin/rooms/new", room_form)
    row = sql("SELECT category, price_per_night FROM rooms WHERE room_number = 205")
    return f"-> {loc.split('/hotel')[-1]}, DB {row}", row == [["DOUBLE", "2600.00"]]


case("T45", "Front desk", "Add room 205", "new row in rooms (INSERT)", t_add_room)


def t_add_dup():
    s, html, _ = desk.post("/admin/rooms/new", room_form)
    return ("duplicate refused" if "Room 205 already exists." in html else "not refused"), "Room 205 already exists." in html


case("T46", "Front desk", "Add room 205 again", "'Room 205 already exists.'", t_add_dup)


def t_add_bad():
    s, html, _ = desk.post("/admin/rooms/new", dict(room_form, number="206", price="50"))
    ok = "Between ₹500 and ₹1,00,000 a night." in html and not sql("SELECT 1 FROM rooms WHERE room_number = 206")
    return ("price error shown, nothing saved" if ok else "saved or no error"), ok


case("T47", "Front desk", "Add a room with a price of ₹50", "price error, no row saved", t_add_bad)


def t_edit_room():
    s, _, _ = desk.post("/admin/rooms/edit", dict(room_form, price="2800"))
    price = sql("SELECT price_per_night FROM rooms WHERE room_number = 205")[0][0]
    old = sql("SELECT price_per_night FROM bookings WHERE booking_id = 1001")[0][0]
    return f"room 205 now {price}; old booking 1001 still {old}", price == "2800.00" and old == "2500.00"


case("T48", "Front desk", "Change room 205's price", "UPDATE saved; old bookings keep their price", t_edit_room)


def t_delete_booked():
    s, html, _ = desk.follow("/admin/rooms", {"number": "301"})
    msg = notice(html)
    still = sql("SELECT COUNT(*) FROM rooms WHERE room_number = 301")[0][0]
    return f"'{msg}', room still there: {still == '1'}", "can't be deleted" in msg and still == "1"


case("T49", "Front desk", "Delete a room that has bookings (301)", "refused", t_delete_booked)


def t_delete_room():
    s, html, _ = desk.follow("/admin/rooms", {"number": "205"})
    gone = sql("SELECT COUNT(*) FROM rooms WHERE room_number = 205")[0][0] == "0"
    return f"'{notice(html)}', row gone: {gone}", gone


case("T50", "Front desk", "Delete room 205 (never booked)", "row removed (DELETE)", t_delete_room)


def t_logout():
    atharv.post("/logout", {})
    s, _, loc = atharv.get("/my-bookings")
    return f"/my-bookings -> HTTP {s}", s == 302 and "/login" in loc


case("T51", "Accounts", "Log out", "private pages ask for a login again", t_logout)


def t_desk_logout():
    s, _, loc = desk.post("/logout", {})
    return f"-> {loc.split('/hotel')[-1]}", loc.endswith("/hotel/admin/login")


case("T55", "Two interfaces", "Front desk logs out", "back to the front desk login page", t_desk_logout)

# ---------------------------------------------------------------------------------------------
passed = sum(r["status"] == "PASS" for r in results)
here = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(here, "results.json"), "w") as f:
    json.dump({"run_at": dt.datetime.now().strftime("%d %b %Y, %H:%M"), "base": BASE,
               "passed": passed, "total": len(results), "cases": results}, f, indent=2, ensure_ascii=False)

lines = ["# Sagewood: functional test report", "",
         f"Run on {dt.datetime.now().strftime('%d %b %Y, %H:%M')} against {BASE} and the hotel_booking MySQL database.",
         "", f"**{passed} of {len(results)} passed.**", "",
         "| ID | Area | Test | Expected | Actual | Result |", "|---|---|---|---|---|---|"]
for r in results:
    cells = [r["id"], r["area"], r["name"], r["expected"], r["actual"], r["status"]]
    lines.append("| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |")
with open(os.path.join(here, "TEST_REPORT.md"), "w") as f:
    f.write("\n".join(lines) + "\n")
print(f"\n{passed} of {len(results)} passed")
