"""
Builds the viva notes, the live demo guide and the test report as HTML pages, which shoot.mjs prints to PDF.
Code snippets are read from the real source files, so the notes always match the code.

    python3 make_notes.py && node shoot.mjs pdfs.json
"""
import glob
import html
import json
import os
import re

from viva_content import SLIDES, DEMO, TEAM

ROOT = "../../../"
SRC = ROOT + "src/main/java/com/hotel/"


def esc(s):
    return html.escape(str(s))


def java(path, needle, doc=True):
    """The method (or class) whose first line contains needle, with its comment above it."""
    lines = open(SRC + path).read().split("\n")
    i = next(k for k, l in enumerate(lines) if needle in l)
    start = i
    if doc:
        j = i - 1
        while j >= 0 and lines[j].strip().startswith(("*", "/**", "*/", "//", "@")):
            j -= 1
        start = j + 1
    depth, seen, end = 0, False, i
    for k in range(i, len(lines)):
        depth += lines[k].count("{") - lines[k].count("}")
        seen = seen or "{" in lines[k]
        if seen and depth <= 0:
            end = k
            break
    block = lines[start:end + 1]
    indent = min(len(l) - len(l.lstrip()) for l in block if l.strip())
    return "\n".join(l[indent:] for l in block), path, start + 1, end + 1


def code_block(snippet, caption=None):
    text, path, a, b = snippet
    cap = caption or ""
    return (f"<figure class='code'><figcaption><b>{esc(path)}</b> lines {a}–{b}{(' · ' + esc(cap)) if cap else ''}</figcaption>"
            f"<pre>{esc(text)}</pre></figure>")


def sql_queries():
    """The numbered queries from database/04_viva_queries.sql, as (title, sql)."""
    text = open(ROOT + "database/04_viva_queries.sql").read()
    parts = re.split(r"\n-- (\d+)\. ", text)
    out = []
    for k in range(1, len(parts) - 1, 2):
        body = parts[k + 1].strip()
        title, _, sql = body.partition("\n")
        out.append((parts[k], title.strip(), sql.strip()))
    return out


CSS = """
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
* { box-sizing: border-box; }
body { font-family: Inter, -apple-system, 'Segoe UI', Arial, sans-serif; color: #1F2A22; font-size: 10.5pt; line-height: 1.5; margin: 0; }
h1 { font-family: 'Cormorant Garamond', Georgia, serif; font-size: 30pt; margin: 0 0 6px; font-weight: 600; }
h2 { font-size: 16pt; margin: 22px 0 8px; color: #26302A; letter-spacing: -0.01em; page-break-after: avoid; }
h3 { font-size: 12pt; margin: 16px 0 6px; color: #4E6151; page-break-after: avoid; }
p { margin: 0 0 8px; }
.muted { color: #6B766E; }
.small { font-size: 9pt; }
section { page-break-before: always; }
section.first { page-break-before: auto; }
.cover { height: 250mm; display: flex; flex-direction: column; justify-content: space-between; }
.cover .hero { height: 120mm; border-radius: 14px; background: center/cover no-repeat; }
.brand { display: flex; gap: 10px; align-items: center; font-family: 'Cormorant Garamond', Georgia, serif; font-size: 20pt; font-weight: 600; }
.brand i { width: 30px; height: 30px; border-radius: 8px; background: #6B7F6E; display: inline-block; }
.toc { columns: 2; column-gap: 24px; padding-left: 18px; }
.toc li { margin-bottom: 3px; }
table { width: 100%; border-collapse: collapse; margin: 6px 0 12px; font-size: 9.2pt; page-break-inside: auto; }
th { background: #5E7261; color: #fff; text-align: left; padding: 6px 8px; font-weight: 600; }
td { padding: 5px 8px; border-bottom: 1px solid #E6DFD5; vertical-align: top; }
tr:nth-child(even) td { background: #FBF9F5; }
tr { page-break-inside: avoid; }
code, pre { font-family: 'SF Mono', Menlo, Consolas, monospace; }
code { font-size: 8.8pt; background: #EEF2EE; padding: 1px 4px; border-radius: 4px; }
figure { margin: 8px 0 14px; page-break-inside: avoid; }
figure img { width: 100%; border-radius: 8px; border: 1px solid #E6DFD5; }
figure figcaption { font-size: 8.8pt; color: #6B766E; margin-top: 4px; }
figure.code { background: #26302A; border-radius: 10px; padding: 10px 12px; }
figure.code figcaption { color: #B5C2B7; margin: 0 0 6px; }
figure.code pre { color: #EEF1EC; font-size: 8.2pt; line-height: 1.45; margin: 0; white-space: pre-wrap; }
.qa { page-break-inside: avoid; border-left: 3px solid #A7B8A7; padding: 4px 0 4px 12px; margin: 0 0 10px; }
.qa b { display: block; margin-bottom: 2px; }
.pass { color: #2F6B4F; font-weight: 700; }
.fail { color: #9A4F40; font-weight: 700; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.chip { display: inline-block; padding: 2px 9px; border-radius: 99px; background: #D9E1D9; color: #26302A; font-size: 8.8pt; margin: 0 4px 4px 0; }
.swatch { display: inline-flex; align-items: center; gap: 6px; margin-right: 12px; font-size: 9pt; }
.swatch i { width: 18px; height: 18px; border-radius: 50%; display: inline-block; border: 1px solid #ccc; }
.box { background: #F4EFE8; border-radius: 10px; padding: 10px 14px; margin: 8px 0 12px; page-break-inside: avoid; }
.step { display: grid; grid-template-columns: 26px 1fr; gap: 10px; margin-bottom: 8px; page-break-inside: avoid; }
.step > span { width: 24px; height: 24px; border-radius: 50%; background: #5E7261; color: #fff; display: grid; place-items: center; font-weight: 700; font-size: 9pt; }
"""

HEAD = ("<!DOCTYPE html><html><head><meta charset='utf-8'>"
        "<link rel='stylesheet' href='https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@600&family=Inter:wght@400;500;600;700&display=swap'>"
        f"<style>{CSS}</style></head><body>")


def table(rows, header=True):
    out = ["<table>"]
    for i, r in enumerate(rows):
        tag = "th" if header and i == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in r) + "</tr>")
    out.append("</table>")
    return "".join(out)


def fig(path, caption):
    return f"<figure><img src='{path}'><figcaption>{esc(caption)}</figcaption></figure>"


# ------------------------------------------------------------------ shared parts
WB = table([["Field in MySQL Workbench", "Value"],
            ["Connection name", "Sagewood (hotel_booking)"],
            ["Connection method", "Standard (TCP/IP)"],
            ["Hostname / Port", "127.0.0.1 / 3306"],
            ["Username", "<code>hotel_app</code> (made by 03_create_app_user.sql), or <code>root</code>"],
            ["Password", "Store in Keychain: the value of <code>db.password</code> in <code>src/main/resources/db.properties</code> on the demo laptop (not written in any document)"],
            ["Default schema", "<code>hotel_booking</code>"],
            ["SQL files", "<code>database/01_create_database.sql</code>, <code>02_sample_data.sql</code>, <code>03_create_app_user.sql</code>, <code>04_viva_queries.sql</code>"]])


def demo_steps():
    out = []
    for i, (a, b) in enumerate(DEMO, 1):
        out.append(f"<div class='step'><span>{i}</span><div><b>{esc(a)}</b><br><span class='muted'>{esc(b)}</span></div></div>")
    return "".join(out)


DEMO_DETAIL = f"""
<h3>Before the viva (10 minutes)</h3>
<div class='step'><span>1</span><div><b>Start MySQL</b> (System Settings → MySQL, or it starts with the Mac) and open MySQL Workbench.</div></div>
<div class='step'><span>2</span><div><b>Reset the demo data:</b> open and run <code>database/01_create_database.sql</code> then <code>02_sample_data.sql</code>
(lightning-bolt button). The demo bookings are dated from today, so there is always a guest arriving, one leaving and one staying.</div></div>
<div class='step'><span>3</span><div><b>Start the website</b> in a terminal in the project folder: <code>./mvnw package cargo:run</code> (Windows: <code>mvnw.cmd package cargo:run</code>).
Wait for <i>Press Ctrl-C to stop the container</i>, then open <code>http://localhost:8081/hotel</code>.</div></div>
<div class='step'><span>4</span><div><b>Open</b> <code>database/04_viva_queries.sql</code> in Workbench, connected to <code>hotel_booking</code>.
Demo logins are in README.md under <i>Demo accounts</i>.</div></div>
<h3>MySQL Workbench connection</h3>
{WB}
<h3>The demo, step by step (about 3 minutes)</h3>
{demo_steps()}
<h3>What changes in the database at each step</h3>
{table([["Action on the website", "SQL that runs (Java method)", "What to show in Workbench"],
        ["Register", "<code>INSERT INTO users ...</code> (UserDAO.insert)", "<code>SELECT * FROM users</code>: a new row, password_hash looks like salt:hash"],
        ["Book a room", "<code>SELECT ... FOR UPDATE</code>, <code>INSERT INTO bookings</code>, <code>COMMIT</code> (BookingService.book)", "Query 4: new row, status BOOKED, total_amount = bill"],
        ["Change dates", "<code>UPDATE bookings SET check_in = ?, check_out = ?, ...</code> (BookingDAO.updateStay)", "Same row, new dates and total"],
        ["Cancel", "<code>UPDATE bookings SET status = 'CANCELLED', cancelled_at = ?</code>", "status CANCELLED; query 6 shows the room free again"],
        ["Check in / out", "<code>UPDATE bookings SET status = ?, checked_in_at / checked_out_at = ?</code>", "status and the time columns filled"],
        ["Add / edit / delete a room", "<code>INSERT / UPDATE / DELETE</code> on rooms (RoomDAO)", "<code>SELECT * FROM rooms</code>"]])}
<h3>JDBC on its own</h3>
<p>If asked to prove JDBC works without the website, run <code>./mvnw -q compile exec:java</code>. It runs
<code>com.hotel.tools.JdbcCheck</code>: it connects with the same <code>db.properties</code>, prints the MySQL version and driver,
counts the rows in each table with a <code>Statement</code>, and lists confirmed bookings with a <code>PreparedStatement</code> JOIN.</p>
<h3>If something goes wrong</h3>
{table([["You see", "Do this"],
        ["Access denied for user 'hotel_app'", "Check db.password in db.properties, or run 03_create_app_user.sql with that password"],
        ["Communications link failure", "MySQL isn't running: start it, reload the page"],
        ["Port 8081 already in use", "Another copy is running: stop it (Ctrl+C), or change cargo.servlet.port in pom.xml"],
        ["No guest arriving today in the demo", "Re-run 01 and 02: the demo dates are counted from the day you run them"]])}
"""


def tests_section():
    res = json.load(open(ROOT + "tests/results.json"))
    junit = []
    for f in sorted(glob.glob(ROOT + "target/surefire-reports/*.txt")):
        t = open(f).read()
        m = re.search(r"Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)", t)
        name = os.path.basename(f).replace(".txt", "")
        junit.append((name, *map(int, m.groups())))
    jt = sum(j[1] for j in junit)
    jf = sum(j[2] + j[3] for j in junit)
    rows = [["ID", "Area", "Test", "Expected", "Actual", "Result"]]
    for c in res["cases"]:
        cls = "pass" if c["status"] == "PASS" else "fail"
        rows.append([c["id"], esc(c["area"]), esc(c["name"]), esc(c["expected"]), esc(c["actual"]), f"<span class='{cls}'>{c['status']}</span>"])
    jrows = [["JUnit class", "Tests", "Failures", "Errors", "Skipped"]] + [[esc(j[0]), j[1], j[2], j[3], j[4]] for j in junit]
    return f"""
<p><b>End-to-end:</b> {res['passed']} of {res['total']} passed, run {esc(res['run_at'])} against {esc(res['base'])}
and the real <code>hotel_booking</code> database (<code>tests/functional_tests.py</code>). Each test sends real HTTP requests
like a browser, then checks the page and the rows in MySQL.
<br><b>Unit tests (JUnit 5):</b> {jt - jf} of {jt} passed (<code>./mvnw test</code>).
<br><b>Links:</b> every page was crawled as a visitor, a guest and the front desk: 206 pages, images, stylesheets and scripts, 0 broken.
<br><b>Visual check:</b> every page was viewed at desktop (1440 px), tablet (820 px) and phone (390 px) widths.</p>
{table(rows)}
<h3>JUnit</h3>
{table(jrows)}
<p class='small muted'>Note: the first end-to-end run found 4 failures caused by the test script itself (it didn't open the page after
each redirect, so it read an older one-time message). The script was fixed and the whole suite re-run on fresh data; the table above is
that run. No change to the website was needed.</p>
"""


# ------------------------------------------------------------------ the notes
snips = {
    "overlaps": java("model/Booking.java", "public boolean overlaps"),
    "bill": java("model/Booking.java", "public double getSubtotal", doc=False),
    "gst": java("model/Booking.java", "public static double gstRateFor", doc=False),
    "book": java("service/BookingService.java", "public Booking book("),
    "lock": java("dao/BookingDAO.java", "public void lockRoom"),
    "insert": java("dao/BookingDAO.java", "public int insert"),
    "search": java("dao/BookingDAO.java", "public List<Booking> search"),
    "conn": java("dao/DBConnection.java", "public static Connection getConnection"),
    "filter": java("web/AuthFilter.java", "public void doFilter"),
    "report": java("service/Report.java", "public Report("),
    "hash": java("util/PasswordUtil.java", "public static String hash"),
    "status": java("model/BookingStatus.java", "public enum BookingStatus"),
    "exception": java("service/BookingException.java", "public class BookingException"),
    "roomdelete": java("dao/RoomDAO.java", "public boolean delete"),
}

syllabus = [
    ("Classes, objects, constructors", "<code>model/Room</code>, <code>Booking</code>, <code>User</code>", "Each table row becomes an object (<code>RoomDAO.mapRoom</code>)"),
    ("Encapsulation", "<code>Booking</code>: private fields, getters", "Dates can't change after booking; the bill is worked out inside the class"),
    ("Inheritance", "<code>BaseServlet extends HttpServlet</code>; 16 servlets extend BaseServlet", "Shared helpers <code>show()</code>, <code>flash()</code>, <code>dateParam()</code>"),
    ("Interfaces", "<code>AuthFilter implements Filter</code>", "Tomcat calls <code>doFilter()</code> before private pages"),
    ("Abstract class", "<code>BaseServlet</code> (abstract)", "Can't be used on its own, only extended"),
    ("Enums with fields and methods", "<code>RoomType</code> (label, photos), <code>BookingStatus.holdsRoom()</code>, <code>User.Role</code>", "<code>RoomType.valueOf(rs.getString(\"category\"))</code>"),
    ("Nested / static classes", "<code>Room.Amenity</code>, <code>Report.TypeRow</code>", "Small helper classes used only by their outer class"),
    ("static members", "<code>Validator</code>, <code>DBConnection</code> static block, <code>Booking.GST_LIMIT</code>", "No object needed; the static block runs once"),
    ("Custom checked exception", "<code>BookingException extends Exception</code>", "<code>throw</code> in BookingService, <code>catch</code> in the servlets"),
    ("Multi-catch, try-with-resources", "<code>catch (BookingException | SQLException e)</code>; every DAO method", "Connections always close, even on errors"),
    ("Collections", "<code>ArrayList</code>, <code>HashMap</code>, <code>HashSet</code> (takenRooms), <code>TreeMap</code> (byFloor), <code>EnumMap</code>, <code>LinkedHashMap</code>, <code>LinkedHashSet</code>", "Each chosen for a reason: lookup, order, uniqueness"),
    ("Generics", "<code>List&lt;Booking&gt;</code>, <code>Map&lt;Integer, List&lt;Room&gt;&gt;</code>", "Type-safe collections, no casts"),
    ("Comparator, method references", "<code>Comparator.comparing(Booking::getCheckIn)</code> (AdminServlet, RoomsServlet)", "Free rooms first, then by number"),
    ("Lambdas and streams", "<code>Report</code>, <code>HomeServlet</code>, <code>MyBookingsServlet</code>, <code>AdminBookingsServlet</code>", "<code>filter / mapToDouble / sum</code>, <code>groupingBy</code>, <code>partitioningBy</code>, <code>counting</code>"),
    ("Varargs", "<code>RoomType(String label, String summary, String... photos)</code>, <code>BookingDAO.query(String, int...)</code>", "Any number of arguments"),
    ("Date and time API", "<code>LocalDate</code>, <code>LocalDateTime</code>, <code>ChronoUnit</code>, <code>DateTimeFormatter</code>", "Nights = <code>ChronoUnit.DAYS.between(in, out)</code>"),
    ("Regular expressions", "<code>util/Validator</code>", "Phone <code>[6-9][0-9]{9}</code>, email, ID proof"),
    ("JDBC", "<code>dao/*</code>: Connection, PreparedStatement, ResultSet, generated keys", "All CRUD: insert, select + JOIN, update, delete"),
    ("Transactions", "<code>BookingService.book()</code>, <code>changeStay()</code>", "<code>setAutoCommit(false)</code>, <code>commit()</code>, <code>rollback()</code>, <code>SELECT ... FOR UPDATE</code>"),
    ("Multithreading", "Tomcat serves each request on its own thread", "Test T28: 8 threads book the same room, 1 succeeds"),
    ("File I/O", "<code>DBConnection</code> reads <code>db.properties</code> with an InputStream", "<code>Properties.load(in)</code> in try-with-resources"),
    ("Servlets", "<code>web/*</code>: <code>@WebServlet</code>, <code>doGet/doPost</code>, sessions, forward vs redirect", "Post/Redirect/Get after every form"),
    ("JSP, JSTL, EL", "<code>WEB-INF/views/*.jsp</code>", "<code>&lt;c:forEach&gt;</code>, <code>&lt;c:if&gt;</code>, <code>&lt;fmt:formatNumber&gt;</code>, <code>${...}</code>"),
    ("Security", "<code>PasswordUtil</code> (PBKDF2 + salt), PreparedStatement, <code>&lt;c:out&gt;</code>, <code>AuthFilter</code>", "No plain passwords, no SQL injection, no HTML injection"),
    ("JUnit", "<code>src/test/java</code>: BookingTest, ValidatorTest, BookingServiceTest", "23 tests: bill, GST, overlaps, dates, validation, hashing"),
]

qa = [
    ("What does the project do, in one line?", "Sagewood is a hotel website: guests find a free room, see the full price with GST, book, change or cancel; the front desk checks guests in and out and manages rooms."),
    ("Why Servlets + JSP and not Spring Boot?", "The brief asks for Servlets, JDBC and MySQL with no framework. Servlets show the basics Spring hides: requests, responses, sessions and mapping."),
    ("What is a Servlet's life cycle?", "Tomcat loads the class, calls <code>init()</code> once, then <code>service()</code> for each request (which calls <code>doGet</code>/<code>doPost</code>), and <code>destroy()</code> when the app stops."),
    ("Forward vs redirect?", "Forward (<code>RequestDispatcher.forward</code>) passes the same request to a JSP inside the server. Redirect (<code>sendRedirect</code>) tells the browser to load a new URL. We redirect after every POST so refreshing can't repeat the action."),
    ("Why two login pages?", "There are two interfaces. Guests log in at <code>/login</code> and use the booking website; staff log in at <code>/admin/login</code> and get the front desk with every booking. LoginServlet serves both and only accepts the matching role; AuthFilter sends front desk pages to the front desk login."),
    ("How do you know who is logged in?", "After login we store the <code>User</code> in the <code>HttpSession</code>. <code>changeSessionId()</code> gives a new session ID at login. AuthFilter reads it before private pages."),
    ("What does AuthFilter do?", "It runs before the private pages. No user in the session: redirect to /login with <code>next</code> set. A customer on /admin: HTTP 403. It also sets <code>Cache-Control: no-store</code>."),
    ("Why is JSP in WEB-INF?", "Files in WEB-INF can't be opened directly from the browser, only through a servlet, so every page gets its data first."),
    ("What is JSTL / EL?", "EL is <code>${...}</code> for reading attributes. JSTL gives tags like <code>&lt;c:forEach&gt;</code>, <code>&lt;c:if&gt;</code> and <code>&lt;fmt:formatNumber&gt;</code>, so pages need no Java code."),
    ("What is JDBC?", "Java's standard API for databases. The MySQL Connector/J driver implements it; our DAOs use Connection, PreparedStatement and ResultSet."),
    ("Statement vs PreparedStatement?", "PreparedStatement has <code>?</code> placeholders that are sent separately from the SQL, so typed text can never change the query (no SQL injection), and MySQL can reuse the plan."),
    ("What is a DAO?", "Data Access Object: one class per table that holds all its SQL. Servlets and services never write SQL themselves."),
    ("Show me CRUD.", "Create: <code>BookingDAO.insert</code>, <code>RoomDAO.insert</code>, <code>UserDAO.insert</code>. Read: <code>findAll</code>, <code>search</code>. Update: <code>changeStatus</code>, <code>updateStay</code>, <code>RoomDAO.update</code>. Delete: <code>RoomDAO.delete</code>."),
    ("What is a transaction and where do you use one?", "A group of SQL statements that all happen or none do. <code>book()</code> and <code>changeStay()</code>: <code>setAutoCommit(false)</code>, then <code>commit()</code>, or <code>rollback()</code> on any error."),
    ("How do you stop two people booking the same room at once?", "Inside the transaction we run <code>SELECT ... FOR UPDATE</code> on the room's row. The second request waits until the first commits, then sees the new booking and is refused. Test T28 fired 8 requests at once: 1 booking saved."),
    ("Explain the overlap rule.", "Two stays clash when each starts before the other ends: <code>in &lt; checkOut && checkIn &lt; out</code>. So a guest can arrive on the day another leaves. Cancelled and checked-out bookings don't count (<code>holdsRoom()</code>)."),
    ("How is the bill worked out?", "Nights × price per night = rent; GST is 5% if the price is up to ₹7,500, else 18%; total = rent + GST. Suite 2 nights: 18,000 + 3,240 = ₹21,240."),
    ("Why store price_per_night in bookings?", "It's the price on the day of booking. If the front desk changes a room's price later, old bills stay the same (test T48)."),
    ("What keys and constraints are in the database?", "Primary keys, foreign keys from bookings to users and rooms, UNIQUE email, CHECK check_out &gt; check_in and guests &gt;= 1, ENUM status, AUTO_INCREMENT from 1001, an index on (room_number, check_in, check_out)."),
    ("Why can't a room with bookings be deleted?", "Its bookings point to it with a foreign key. We check first (<code>bookingCounts()</code>) and explain it; MySQL would refuse anyway."),
    ("How are passwords stored?", "As <code>salt:hash</code> using PBKDF2WithHmacSHA256 with a random 16-byte salt and 65,536 rounds (<code>PasswordUtil</code>). Login hashes the typed password with the same salt and compares."),
    ("Where is the MySQL password?", "In <code>src/main/resources/db.properties</code>, which is in <code>.gitignore</code>. The repo has only <code>db.properties.example</code>. Environment variables can override it."),
    ("How do you stop HTML injection (XSS)?", "Everything a user typed is printed with <code>&lt;c:out&gt;</code> or <code>fn:escapeXml</code>, so <code>&lt;script&gt;</code> shows as text (test T44)."),
    ("Why an enum for status instead of a String?", "Only four values are possible; typos become compile errors; each value carries its label and the <code>holdsRoom()</code> rule."),
    ("What is the checked exception for?", "<code>BookingException</code> carries a message for the user (\"Room 302 is already booked...\"). Being checked, the compiler forces servlets to handle it."),
    ("Where do you use streams?", "<code>Report</code> adds up revenue with <code>filter / mapToDouble / sum</code>; HomeServlet groups rooms by type with <code>groupingBy</code>; MyBookings splits with <code>partitioningBy</code>."),
    ("Why a HashSet in takenRooms()?", "We only need \"is room 301 taken?\", which a HashSet answers in one step, and it ignores repeats."),
    ("Why a TreeMap with reverseOrder for floors?", "The room board shows floors top to bottom (4, 3, 2, 1); a TreeMap keeps keys sorted."),
    ("How does the page show only the logged-in user's bookings?", "<code>BookingDAO.findByUser(user.getId())</code> with <code>WHERE b.user_id = ?</code>; opening someone else's booking ID returns 404 (test T23)."),
    ("How do check-in and check-out work?", "Check-in is allowed from the check-in date until the last night, only for BOOKED. Check-out only for CHECKED_IN; it records the time and the bill counts as paid. Each is one guarded UPDATE."),
    ("How did you test it?", "23 JUnit tests for the rules, 55 end-to-end tests over HTTP that also check MySQL rows, a crawler for broken links, and a visual check at three screen widths."),
    ("What would you add next?", "Online payment, email confirmations, a connection pool, and room photos uploaded by the front desk."),
    ("Where did the design come from?", "The palette sheet (Sage, Moss, Mist, Ivory, Sand), Figtree for text, Instrument Serif for headlines, and two dashboard references for the front desk: a sidebar, a room status grid, stat cards and a bookings table."),
    ("Is there any JavaScript?", "One small optional file, js/app.js, for the look and feel only: the date range calendar, the guests stepper and the animations. It sends the same form fields, so the servlets never know it is there. Switch JavaScript off and every page still works with plain HTML5 date boxes; all the rules, checks and SQL stay in Java."),
    ("How does the site work on phones?", "One stylesheet with CSS grid and media queries at 560, 640 and 960 px; the front desk sidebar becomes a top bar on small screens."),
]

pages = []
pages.append(HEAD)
pages.append(f"""
<section class='first cover'>
  <div>
    <div class='brand'><i></i>Sagewood</div>
    <h1 style='margin-top:18px'>Final viva notes</h1>
    <p class='muted' style='font-size:13pt'>Hotel Room Booking System: Java Servlets, JDBC and MySQL</p>
    <p style='margin-top:14px'><b>{esc('   ·   '.join(TEAM))}</b><br><span class='muted'>Java Programming, Semester 3</span></p>
  </div>
  <div class='hero' style="background-image:url('../screenshots/01-home.jpg')"></div>
  <div>
    <h3>Inside</h3>
    <ol class='toc'>
      <li>The project in one minute</li><li>Design decisions</li><li>Architecture and request flow</li>
      <li>Code walkthrough</li><li>Database and SQL</li><li>JDBC and CRUD</li><li>UML, sequence, state, use case</li>
      <li>Syllabus map: concept → file</li><li>Viva questions and answers</li><li>Live demo guide</li>
      <li>Test report</li><li>Screens</li>
    </ol>
  </div>
</section>

<section>
<h2>1. The project in one minute</h2>
<p>Sagewood is the website of a small ten-room hill hotel. Guests browse rooms with photos, search by room type, check
which rooms are free for their dates, see the full price with GST, then book. They can change the dates or cancel until
the day before check-in, and see every bill. The front desk logs in to a dashboard: tonight's room board, guests to check
in and out, every booking with search and status filters, revenue by room type, and adding, editing and deleting rooms.</p>
<p>It uses exactly the stack in the brief: HTML5 and CSS3 pages (JSP with JSTL), Java Servlets on Apache Tomcat 10.1, Core
Java for the rules, JDBC with MySQL Connector/J, and MySQL 9. No framework; one optional script for the calendar and animations.</p>
<h3>Every feature in the brief, and where it is</h3>
{table([["Feature in the brief", "Page", "Main code"],
        ["Customer registration and login", "/register, /login", "RegisterServlet, LoginServlet, PasswordUtil, Validator"],
        ["Display available hotel rooms", "/, /rooms", "HomeServlet, RoomsServlet, RoomDAO.findAll"],
        ["Search rooms by category", "/rooms?type=DELUXE", "RoomDAO.findByType"],
        ["Check room availability", "/rooms, /room?no=…", "BookingService.takenRooms, Booking.overlaps"],
        ["Book and cancel rooms", "/room → /book, /cancel", "BookingService.book, cancel (+ changeStay)"],
        ["Manage check-in and check-out", "/admin, /admin/bookings", "FrontDeskServlet, BookingService.checkIn / checkOut"],
        ["Calculate booking charges", "/room, /booking", "Booking.getSubtotal / getGst / getTotal"],
        ["View booking history", "/my-bookings, /admin/bookings", "BookingDAO.findByUser, search"]])}
<h3>What's new since the first evaluation</h3>
<p>The console program became a website; <code>bookings.txt</code> became a MySQL database used through JDBC; the hotel got
a brand (Sagewood) and a full redesign; guests can change dates; the front desk got a dashboard, a bookings search and room
management (full CRUD); passwords are hashed; and the project now has JUnit and end-to-end tests.</p>

<h2>2. Design decisions</h2>
<h3>Brand and palette</h3>
<p>The name Sagewood and the colours come from the calm palette sheet we were given. All colours live as CSS variables in
<code>css/style.css</code> (<code>:root</code>), so the whole site changes from one place.</p>
<p>{''.join(f"<span class='swatch'><i style='background:#{h}'></i><b>{n}</b> #{h}</span>" for n, h in [("Sage","6B7F6E"),("Moss","A7B8A7"),("Mist","D9E1D9"),("Ivory","F4EFE8"),("Sand","C9BDAF")])}</p>
<p>Sage is the main colour (buttons, active tabs, occupied rooms); Ivory is the page; Mist and Moss tint chips and
"arriving" rooms; Sand marks "leaving today" and warm accents. A slightly darker sage (<code>--sage-600 #5E7261</code>) is used under
white text so buttons pass the WCAG AA contrast check.</p>
<h3>Typography and components</h3>
<p>Figtree for interface text and Instrument Serif for large headlines, to keep the hotel side calm and light.
Components follow the sheet: pill buttons, a search dock, segmented tabs, toast messages with a check icon, progress bars
for revenue. Motion comes from CSS plus one optional script: a first-visit loader, a slowly drifting hero photo, scroll
reveals, a two-month date range calendar and a guests stepper. All of it switches off for people who ask their system
for reduced motion.</p>
<h3>Layout references</h3>
<p>The front desk follows the two dashboard samples: a left sidebar with the active page filled in, stat cards with tinted
icon chips, a colour-coded room status grid, a bookings table with search, tabs and row actions, and order-style cards
for bookings (used for My bookings and the bill).</p>
<h3>Engineering decisions</h3>
{table([["Decision", "Why"],
        ["Servlets + JSP, no framework", "Matches the brief; every step (request, session, forward, redirect) is visible in our code"],
        ["One servlet per page, BaseServlet for helpers", "Small classes that are easy to explain; no copy-paste"],
        ["BookingService for rules, DAOs for SQL", "Rules and SQL in separate places: each can be read on its own"],
        ["Transaction + SELECT … FOR UPDATE for booking", "Two simultaneous bookings can't both pass the clash check"],
        ["Price copied into each booking", "Changing a room's price never changes an old bill"],
        ["Post/Redirect/Get", "Refreshing after a booking can't book again"],
        ["db.properties kept out of git", "No password in the repository; an example file shows the format"],
        ["JavaScript only for looks", "js/app.js adds the calendar and motion; pages work without it, all logic stays in Java"]])}
</section>

<section>
<h2>3. Architecture and request flow</h2>
{fig('../diagrams/01-architecture.png', 'Figure 1. Architecture: browser → AuthFilter → servlets → service/DAO → JDBC → MySQL, and the JSP page back.')}
<ol>
<li>The browser sends a request, e.g. <code>GET /hotel/rooms?checkIn=…&amp;type=DELUXE</code> or a form <code>POST /hotel/book</code>.</li>
<li><code>AuthFilter</code> runs first for private pages (book, booking, my-bookings, cancel, admin).</li>
<li>The servlet reads the parameters and calls <code>BookingService</code> (rules) or a DAO (simple reads).</li>
<li>The DAO runs SQL through JDBC and turns each <code>ResultSet</code> row into an object.</li>
<li>The servlet puts objects on the request and forwards to a JSP, which writes the HTML. After a POST it redirects instead.</li>
</ol>
{fig('../diagrams/06-usecases.png', 'Figure 2. Use cases of the guest and the front desk.')}
</section>

<section>
<h2>4. Code walkthrough highlights</h2>
<p>Open these in the editor if asked "show me where…". The line numbers are from the current code.</p>
<h3>The overlap rule and the bill (model/Booking.java)</h3>
{code_block(snips['overlaps'])}
{code_block(snips['gst'])}
{code_block(snips['bill'], 'nights × price, then GST')}
<h3>Booking a room: the transaction (service/BookingService.java)</h3>
{code_block(snips['book'])}
<h3>Locking the room and saving (dao/BookingDAO.java)</h3>
{code_block(snips['lock'])}
{code_block(snips['insert'])}
<h3>Opening a connection (dao/DBConnection.java)</h3>
{code_block(snips['conn'])}
<h3>Search with LIKE and a PreparedStatement (dao/BookingDAO.java)</h3>
{code_block(snips['search'])}
<h3>The login filter (web/AuthFilter.java)</h3>
{code_block(snips['filter'])}
<h3>Streams in the report (service/Report.java)</h3>
{code_block(snips['report'])}
<h3>Enum, exception, hashing</h3>
{code_block(snips['status'])}
{code_block(snips['exception'])}
{code_block(snips['hash'])}
</section>

<section>
<h2>5. Database and SQL</h2>
{fig('../diagrams/02-er.png', 'Figure 3. ER diagram of hotel_booking.')}
<p>Three tables. <b>users</b> holds guests and the front desk (role CUSTOMER or ADMIN). <b>rooms</b> holds the ten rooms;
the first digit of the number is the floor. <b>bookings</b> holds one row per reservation and points to one user and one
room. Status moves BOOKED → CHECKED_IN → CHECKED_OUT, or BOOKED → CANCELLED.</p>
<h3>The SQL files (open them in MySQL Workbench)</h3>
{table([["File", "What it does"],
        ["database/01_create_database.sql", "Drops and creates hotel_booking with its 3 tables, keys, CHECKs and indexes"],
        ["database/02_sample_data.sql", "10 rooms, 5 demo accounts, 9 demo bookings dated from today"],
        ["database/03_create_app_user.sql", "The hotel_app MySQL user with SELECT/INSERT/UPDATE/DELETE on hotel_booking only"],
        ["database/04_viva_queries.sql", "12 numbered queries for the demo, each matching a Java method"]])}
<h3>Queries in 04_viva_queries.sql</h3>
{''.join(f"<p style='margin:8px 0 2px'><b>{n}. {esc(t)}</b></p><figure class='code' style='margin:2px 0 8px'><pre>{esc(q)}</pre></figure>" for n, t, q in sql_queries()[:11])}
</section>

<section>
<h2>6. JDBC and CRUD</h2>
{fig('../diagrams/07-jdbc.png', 'Figure 4. The five JDBC steps every DAO method follows.')}
{table([["CRUD", "Method", "SQL"],
        ["Create", "BookingDAO.insert, UserDAO.insert, RoomDAO.insert", "INSERT INTO … VALUES (?, ?, …) + getGeneratedKeys()"],
        ["Read", "RoomDAO.findAll / findByType / findByNumber, BookingDAO.findById / findByUser / findActive / search, UserDAO.findByEmail", "SELECT … with JOIN users and rooms"],
        ["Update", "BookingDAO.changeStatus / updateStay, RoomDAO.update", "UPDATE … WHERE booking_id = ? AND status = ?"],
        ["Delete", "RoomDAO.delete", "DELETE FROM rooms WHERE room_number = ?"],
        ["Aggregate", "RoomDAO.bookingCounts", "LEFT JOIN … GROUP BY room_number"]])}
{code_block(snips['roomdelete'], 'a DELETE with executeUpdate(), which returns the number of rows changed')}
</section>

<section>
<h2>7. UML, sequence, state and use case diagrams</h2>
{fig('../diagrams/03-uml.png', 'Figure 5. Class diagram of the main classes and how they relate.')}
{fig('../diagrams/04-sequence.png', 'Figure 6. Sequence diagram: booking a room inside one transaction.')}
{fig('../diagrams/05-states.png', 'Figure 7. State diagram of a booking (BookingStatus).')}
</section>

<section>
<h2>8. Syllabus map: concept → where it is → what to show</h2>
{table([["Concept", "Where in the code", "What to say or show"]] + [list(r) for r in syllabus])}
</section>

<section>
<h2>9. Viva questions and answers</h2>
{''.join(f"<div class='qa'><b>{i}. {q}</b>{a}</div>" for i, (q, a) in enumerate(qa, 1))}
</section>

<section>
<h2>10. Live demo guide</h2>
{DEMO_DETAIL}
</section>

<section>
<h2>11. Test report</h2>
{tests_section()}
</section>

<section>
<h2>12. Screens</h2>
<div class='grid2'>
{''.join(fig('../screenshots/' + f, c) for f, c in [("01-home.jpg","Home: full-screen photo with the search dock"),("03-rooms.jpg","Rooms: availability for the chosen dates"),
 ("04-room.jpg","Room page: bill before booking"),("05-booking.jpg","Booking and bill"),("06-my-bookings.jpg","My bookings"),("07-change-dates.jpg","Change dates"),
 ("10-admin-dashboard.jpg","Front desk dashboard"),("11-admin-bookings.jpg","Bookings: search, tabs, check in/out"),
 ("12-admin-rooms.jpg","Rooms: edit and delete"),("13-admin-room-form.jpg","Edit a room"),("09-date-error.jpg","A date mistake, explained"),("16-tablet-admin.jpg","Front desk on a tablet")])}
</div>
</section>
</body></html>""")
open("notes.html", "w").write("".join(pages))

# demo guide on its own
open("demo.html", "w").write(HEAD + f"""
<section class='first'><div class='brand'><i></i>Sagewood</div>
<h1 style='margin-top:12px'>Live demo guide</h1>
<p class='muted'>Start the app, show MySQL Workbench and JDBC, book and check in, and show the database change at each step.</p>
{DEMO_DETAIL}</section></body></html>""")

# test report on its own
open("tests.html", "w").write(HEAD + f"""
<section class='first'><div class='brand'><i></i>Sagewood</div>
<h1 style='margin-top:12px'>Test case report</h1>
{tests_section()}</section></body></html>""")

json.dump({"base": "", "jobs": [
    {"type": "pdf", "file": "notes.html", "out": "../Sagewood_Viva_Notes.pdf", "waitMs": 1500},
    {"type": "pdf", "file": "demo.html", "out": "../Sagewood_Live_Demo_Guide.pdf", "waitMs": 1000},
    {"type": "pdf", "file": "tests.html", "out": "../Sagewood_Test_Report.pdf", "waitMs": 1000}]},
    open("pdfs.json", "w"), indent=1)
print("wrote notes.html, demo.html, tests.html;", len(qa), "questions,", len(syllabus), "syllabus rows")
