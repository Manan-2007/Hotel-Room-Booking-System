#!/usr/bin/env python3
"""Builds viva/notes.html - one self-contained page (no internet needed).
Code snippets are copied straight from the real .java files, so the notes always match the code.
Run from this folder:  python3 make_notes.py"""
import html, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(HERE, "..", "notes.html")


# ---------------------------------------------------------------- helpers
def read(f):
    with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
        return fh.read().split("\n")


def grab(f, start, end=None, count=None):
    """Lines of a real file from the first line containing `start` to the line containing `end`."""
    lines = read(f)
    i = next(k for k, l in enumerate(lines) if start in l)
    if count:
        j = i + count - 1
    else:
        j = next(k for k in range(i, len(lines)) if end in lines[k])
    block = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in block if l.strip())
    return "\n".join(l[pad:] for l in block)


KW = set("""public private protected static final class enum extends implements new return if else for while
try catch throw throws void int long double boolean this super null true false switch case break default
import interface abstract continue synchronized do char""".split())
TYPES = set("""String LocalDate ArrayList HashMap Booking Room Customer RoomType Hotel Exception BookingException
BufferedWriter BufferedReader FileWriter FileReader File IOException Comparator ChronoUnit Display FileManager Thread
Scanner Math Integer Boolean System InterruptedException DateTimeParseException NumberFormatException
IllegalArgumentException List Map Runnable Object Connection PreparedStatement ResultSet DriverManager""".split())


def hl(code):
    out = []
    for line in code.split("\n"):
        m = re.search(r'//.*$', line)
        # don't treat // inside a string as a comment
        if m and line[:m.start()].count('"') % 2 == 1:
            m = None
        body, com = (line[:m.start()], m.group(0)) if m else (line, "")
        for tok in re.findall(r'"(?:[^"\\]|\\.)*"|\w+|\s+|[^\w\s]', body):
            e = html.escape(tok)
            if tok.startswith('"'):
                out.append(f'<span class="s">{e}</span>')
            elif tok in KW:
                out.append(f'<span class="k">{e}</span>')
            elif tok in TYPES:
                out.append(f'<span class="t">{e}</span>')
            elif tok.isdigit():
                out.append(f'<span class="n">{e}</span>')
            else:
                out.append(e)
        if com:
            out.append(f'<span class="c">{html.escape(com)}</span>')
        out.append("\n")
    return "".join(out).rstrip("\n")


def code(text, title, real=True):
    tag = '<span class="badge real">from our code</span>' if real else '<span class="badge ex">example</span>'
    return (f'<figure class="code"><figcaption><span>{html.escape(title)}</span>{tag}</figcaption>'
            f'<pre><code>{hl(text)}</code></pre></figure>')


def term(text, title="Terminal"):
    return (f'<figure class="code term"><figcaption><span>{html.escape(title)}</span>'
            f'<span class="badge real">real output</span></figcaption><pre><code>{html.escape(text)}</code></pre></figure>')


def qa(q, a, tag=""):
    t = f'<span class="qtag">{tag}</span>' if tag else ""
    return f'<details class="qa"><summary>{t}{q}</summary><div class="ans">{a}</div></details>'


def callout(kind, title, body):
    return f'<div class="callout {kind}"><strong>{title}</strong><div>{body}</div></div>'


def table(head, rows):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>'


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


C = lambda s: f"<code>{html.escape(s)}</code>"

SECTIONS = []  # (group, id, title, html)


def sec(group, sid, title, body):
    SECTIONS.append((group, sid, title, body))


# =================================================================== START HERE
sec("Start here", "start", "How to use these notes", f"""
<p class="lead">Everything you need for the Java viva on our <strong>Hotel Room Booking System</strong>, in one page.
It works offline — just double-click <code>notes.html</code>.</p>
<div class="grid3">
  <div class="card"><h4>1 · Understand the project</h4><p>Read <em>The project</em> and the <em>Code walkthrough</em>.
  Every code box marked <span class="badge real">from our code</span> is copied from our real files.</p></div>
  <div class="card"><h4>2 · Revise the theory</h4><p><em>Java in our code</em> explains each topic using our own lines.
  <em>Syllabus extras</em> covers topics the examiner may ask that are <strong>not</strong> in our code.</p></div>
  <div class="card"><h4>3 · Test yourself</h4><p>Open the <em>Viva questions</em> (click a question to reveal the answer),
  then do the MCQ test and flashcards.</p></div>
</div>
{callout("tip", "Use the search box", "Type any word — <code>HashMap</code>, <code>GST</code>, <code>static</code> — and only the matching sections stay visible.")}
{callout("warn", "Honesty rule for the viva", "If you don't know an answer, say what you <em>do</em> know and how you'd find out. Never claim the project does something it doesn't — the examiner can open the code.")}
""")

sec("Start here", "pitch", "The 30-second pitch", f"""
<blockquote class="pitch">“Our project is a <strong>Hotel Room Booking System</strong> written in core Java that runs in the terminal.
You can see all rooms, check which are free between two dates, book a room, cancel it, print a bill with GST,
list all bookings and see a revenue report. It never allows a double booking, it validates every input,
and it saves every booking to a text file so nothing is lost when you close it. It's ten classes in one folder,
and it uses OOP, an enum, a custom exception, ArrayList and HashMap, streams and file handling.”</blockquote>
<h3>Run it</h3>
{term('''$ javac *.java
$ java Main''')}
<p>Needs Java 11 or newer (we use <code>String.repeat()</code> and <code>isBlank()</code>, added in Java 11).
<code>bookings.txt</code> is created automatically on the first booking.</p>
""")

# =================================================================== THE PROJECT
sec("The project", "features", "What it does — the 7 menu options", table(
    ["Option", "Feature", "Method that does the work"],
    [["1", "View all rooms — price, GST rate, free/occupied tonight", "<code>Main.viewAllRooms()</code> → <code>hotel.isAvailable()</code>"],
     ["2", "Check availability between two dates", "<code>Main.checkAvailability()</code> → <code>hotel.availableRooms()</code>"],
     ["3", "Book a room in 4 steps: dates → room → guest details → confirm", "<code>Main.bookRoom()</code> → <code>hotel.book()</code>"],
     ["4", "Cancel an upcoming booking", "<code>Main.cancelBooking()</code> → <code>hotel.cancel()</code>"],
     ["5", "View the bill for a booking ID", "<code>Booking.printBill()</code>"],
     ["6", "List all bookings, earliest check-in first", "<code>hotel.getBookings()</code> (sorted with a Comparator)"],
     ["7", "Reports: revenue, cancellations, rooms busy tonight, by room type", "<code>Reports.show()</code> (streams + loops)"],
     ["0", "Exit", "<code>return</code> out of <code>main()</code>"]]) + f"""
<h3>The rooms</h3>
{table(["Rooms", "Type", "Price / night", "GST"],
       [["101, 102, 103", "Single", "Rs. 1,500", "5%"], ["201 – 204", "Double", "Rs. 2,500", "5%"],
        ["301, 302", "Deluxe", "Rs. 4,000", "5%"], ["401", "Suite", "Rs. 9,000", "18%"]])}
<p>The first digit of a room number is the floor. The rooms are created in the <code>Hotel</code> constructor.</p>
""")

sec("The project", "files", "The 10 files — one job each", table(
    ["File", "Kind", "Its one job"],
    [["<code>Main.java</code>", "class with <code>main()</code>", "Shows the menu, reads keyboard input, runs the 4-step booking. Has no booking rules itself."],
     ["<code>Hotel.java</code>", "class", "The heart: owns the 10 rooms (ArrayList) and all bookings (HashMap); checks availability; books and cancels."],
     ["<code>Booking.java</code>", "class", "One stay: customer + room + dates. Calculates nights, rent, GST, total; decides status; checks overlap; prints the bill."],
     ["<code>Customer.java</code>", "class", "Guest name, phone, email, ID proof. Static methods that validate each field. Masks the ID proof."],
     ["<code>Room.java</code>", "class", "A room number and its RoomType."],
     ["<code>RoomType.java</code>", "enum", "SINGLE, DOUBLE, DELUXE, SUITE — each with a label and a price."],
     ["<code>BookingException.java</code>", "class (extends Exception)", "Our own checked exception, thrown when a booking rule is broken."],
     ["<code>FileManager.java</code>", "class (static methods)", "Saves all bookings to <code>bookings.txt</code> and loads them back."],
     ["<code>Reports.java</code>", "class (static method)", "Manager's summary using streams and lambdas."],
     ["<code>Display.java</code>", "class (static methods)", "Prints every # box, step label, OK/FAIL line and the loading bar."]]) + """
<h3>Who uses whom</h3>
<div class="diagram">
<svg viewBox="0 0 760 330" role="img" aria-label="Class diagram: Main uses Hotel; Hotel uses Booking, Room and FileManager; Booking uses Customer and Room; Room uses RoomType; FileManager reads and writes bookings.txt; Reports reads Hotel; Display is used by everyone.">
<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--faint)"/></marker>
<marker id="ahr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--red)"/></marker></defs>
<g class="dg">
<rect x="20" y="30" width="140" height="56" rx="10"/><text x="90" y="55">Main</text><text class="sub" x="90" y="74">menu + input</text>
<rect class="core" x="230" y="30" width="150" height="56" rx="10"/><text class="coret" x="305" y="55">Hotel</text><text class="sub corets" x="305" y="74">rules + data</text>
<rect x="450" y="30" width="140" height="56" rx="10"/><text x="520" y="55">Booking</text><text class="sub" x="520" y="74">stay + bill</text>
<rect x="610" y="130" width="130" height="56" rx="10"/><text x="675" y="155">Customer</text><text class="sub" x="675" y="174">guest details</text>
<rect x="450" y="130" width="140" height="56" rx="10"/><text x="520" y="155">Room</text><text class="sub" x="520" y="174">number + type</text>
<rect x="450" y="230" width="140" height="56" rx="10"/><text x="520" y="255">RoomType</text><text class="sub" x="520" y="274">enum: prices</text>
<rect x="230" y="130" width="150" height="56" rx="10"/><text x="305" y="155">FileManager</text><text class="sub" x="305" y="174">save + load</text>
<rect class="file" x="245" y="230" width="120" height="44" rx="8"/><text x="305" y="257">bookings.txt</text>
<rect x="20" y="130" width="140" height="56" rx="10"/><text x="90" y="155">Reports</text><text class="sub" x="90" y="174">streams</text>
<rect class="soft" x="20" y="230" width="190" height="56" rx="10"/><text x="115" y="255">Display</text><text class="sub" x="115" y="274">used by every class</text>
</g>
<g class="dl">
<line x1="160" y1="50" x2="228" y2="50" marker-end="url(#ah)"/>
<line class="red" x1="230" y1="68" x2="162" y2="68" marker-end="url(#ahr)"/>
<line x1="380" y1="58" x2="448" y2="58" marker-end="url(#ah)"/>
<line x1="590" y1="70" x2="640" y2="128" marker-end="url(#ah)"/>
<line x1="520" y1="86" x2="520" y2="128" marker-end="url(#ah)"/>
<line x1="380" y1="80" x2="448" y2="140" marker-end="url(#ah)"/>
<line x1="520" y1="186" x2="520" y2="228" marker-end="url(#ah)"/>
<line x1="305" y1="86" x2="305" y2="128" marker-end="url(#ah)"/>
<line x1="305" y1="186" x2="305" y2="228" marker-end="url(#ah)"/>
<line x1="90" y1="86" x2="90" y2="128" marker-end="url(#ah)"/>
</g>
<text class="lbl" x="194" y="44">calls</text><text class="lbl red" x="196" y="84">throws</text>
<text class="lbl" x="414" y="50">HashMap</text><text class="lbl" x="386" y="122">ArrayList</text>
</svg></div>
<p class="muted small">Arrow = “uses”. The red arrow: <code>Hotel</code> throws <code>BookingException</code> back to <code>Main</code>, which catches it.</p>
""")

sec("The project", "flow", "One booking, from start to finish", f"""
<ol class="steps">
<li><strong>Dates</strong> — <code>Main.readDates()</code> reads two dates with <code>LocalDate.parse()</code>, then calls
<code>Hotel.checkDates()</code>. A wrong format throws <code>DateTimeParseException</code>; a past date throws <code>BookingException</code>.</li>
<li><strong>Free rooms</strong> — <code>hotel.availableRooms(in, out)</code> loops over the 10 rooms and keeps the ones where
<code>isAvailable()</code> is true. The user types a room number; it must be in that free list.</li>
<li><strong>Guest details</strong> — <code>readValid()</code> keeps asking until each field passes its regex check in <code>Customer</code>.
Then <code>new Customer(name, phone, email, idProof)</code>.</li>
<li><strong>Confirm</strong> — user types <code>y</code>. <code>hotel.book()</code> checks the dates and the room <em>again</em>
(the rules live in Hotel, not in the menu), creates <code>new Booking(nextId, ...)</code> and puts it in the HashMap.</li>
<li><strong>Save</strong> — loading bar, then <code>hotel.save()</code> → <code>FileManager.save()</code> rewrites <code>bookings.txt</code>.</li>
<li><strong>Bill</strong> — <code>b.printBill()</code> prints the boxed bill.</li>
</ol>
{term('''[STEP 2/4]  Choose a room
------------------------------------------------------------------
   >> Checking 10 rooms against every booking for clashes...
   >> 9 room(s) free from 2026-12-02 to 2026-12-04
Room number: 202
   [  OK  ] Room 202 (Double) selected

[STEP 3/4]  Customer details
------------------------------------------------------------------
Phone (10 digit) : 98765
   [ FAIL ] 10 digits, starting with 6, 7, 8 or 9. Try again.
Phone (10 digit) : 9988776655''')}
""")

sec("The project", "rules", "The business rules (learn these by heart)", f"""
<h3>1 · No double bookings</h3>
<p>Two stays clash when <strong>each one starts before the other one ends</strong>:</p>
{code(grab("Booking.java", "public boolean overlaps", "}"), "Booking.java")}
<p>Example — room 102 is booked 1→3 Dec:</p>
{table(["New request", "in.isBefore(checkOut)?", "checkIn.isBefore(out)?", "Result"],
       [["2→4 Dec", "2 Dec &lt; 3 Dec ✔", "1 Dec &lt; 4 Dec ✔", "<span class='bad'>CLASH</span>"],
        ["3→5 Dec", "3 Dec &lt; 3 Dec ✘", "—", "<span class='good'>OK</span> (check-out day is free)"],
        ["28 Nov→1 Dec", "✔", "1 Dec &lt; 1 Dec ✘", "<span class='good'>OK</span>"]])}
<h3>2 · Nights and the bill</h3>
{code(grab("Booking.java", "public long getNights()", "public double getTotal()"), "Booking.java")}
<p>Nights = days between check-in and check-out (the check-out day is not charged).
GST is <strong>5%</strong> if the room costs up to Rs. 7,500 a night, else <strong>18%</strong> (Indian GST slabs for hotel rooms).
Suite, 2 nights: 2 × 9,000 = 18,000 + 18% (3,240) = <strong>Rs. 21,240</strong>.</p>
<h3>3 · Dates</h3>
{code(grab("Hotel.java", "public static void checkDates", "}"), "Hotel.java")}
<p>Two more limits: check-in at most <strong>one year ahead</strong> (<code>MAX_DAYS_AHEAD = 365</code>) and at most
<strong>30 nights</strong> per booking (<code>MAX_NIGHTS = 30</code>).</p>
<h3>4 · Cancelling</h3>
<p>Only <strong>Upcoming</strong> bookings can be cancelled. A cancelled booking stays in the file (marked <code>true</code>) so
the report can count cancellations — it is not deleted.</p>
{code(grab("Hotel.java", "public void cancel(int id)", "b.cancel();") + "\n}", "Hotel.java")}
<h3>5 · Status</h3>
{code(grab("Booking.java", "public String getStatus()", 'return "Upcoming";') + "\n}", "Booking.java")}
""")

sec("The project", "file", "bookings.txt — the saved data", f"""
<p>One booking per line, 9 fields separated by <code>|</code>:</p>
{term('''1001|Manan Kochhar|9812345678|manan@gmail.com|AADH12345678|301|2026-11-29|2026-12-01|false
1002|Arshpreet Kaur|9876543210|arsh@gmail.com|788447845474|102|2026-12-01|2026-12-03|false
1004|Riya Sharma|9988776655|riya@gmail.com|DL0420110012345|202|2026-12-05|2026-12-07|true''', "bookings.txt")}
{table(["#", "Field", "Example"], [["0", "booking ID", "1001"], ["1", "name", "Manan Kochhar"], ["2", "phone", "9812345678"],
       ["3", "email", "manan@gmail.com"], ["4", "ID proof (full, only masked on screen)", "AADH12345678"], ["5", "room number", "301"],
       ["6", "check-in", "2026-11-29"], ["7", "check-out", "2026-12-01"], ["8", "cancelled?", "false"]])}
{callout("tip", "Why can't a | break the file?", "Names allow only letters and spaces, ID proof only letters and digits, and the email check rejects <code>|</code>. So no saved field can contain the separator.")}
<p><strong>The whole file is rewritten on every save</strong> (FileWriter without append). With a few hundred bookings that is instant
and it means the file always matches memory exactly.</p>
""")

# =================================================================== CODE WALKTHROUGH
sec("Code walkthrough", "w-main", "Main.java — the menu", f"""
<p>Holds the <code>main()</code> method. Two <code>static</code> fields: one <code>Scanner</code> for the keyboard and the
<code>Hotel</code>. The menu is an endless <code>while (true)</code> loop with a <code>switch</code>; option 0 <code>return</code>s out of main.</p>
{code(grab("Main.java", "public static void main", "pause();") + "\n    }\n}", "Main.java")}
<h3>Reading input safely</h3>
{code(grab("Main.java", "private static int readInt", "return -1;") + "\n    }\n}", "Main.java — readInt()")}
<p><code>Integer.parseInt("abc")</code> throws <code>NumberFormatException</code>; we catch it and return -1, which the
<code>switch</code> sends to <code>default</code> (“choose 0 to 7”). So typing letters never crashes the menu.</p>
{code(grab("Main.java", "private static String read(String prompt)", "return sc.nextLine().trim();") + "\n}", "Main.java — read()")}
<p><code>hasNextLine()</code> is false only if input has ended (Ctrl+D). Then we exit cleanly instead of crashing with
<code>NoSuchElementException</code>.</p>
{code(grab("Main.java", "private static LocalDate[] readDates", "return null;") + "\n}", "Main.java — readDates()")}
<p>Two <code>catch</code> blocks for two different problems: wrong format vs. a valid date that breaks a rule. It returns an
<strong>array</strong> of two dates, or <code>null</code> to mean “stop”.</p>
""")

sec("Code walkthrough", "w-hotel", "Hotel.java — the rules", f"""
{code(grab("Hotel.java", "private final ArrayList<Room> rooms", "private int nextId"), "Hotel.java — fields")}
{code(grab("Hotel.java", "// load saved bookings", "nextId = Math.max") + "\n}", "Hotel.java — end of the constructor")}
<p>After loading, <code>nextId</code> becomes one more than the highest saved ID, so new IDs never repeat. A duplicate ID in
the file is skipped with a warning.</p>
{code(grab("Hotel.java", "public ArrayList<Booking> getBookings()", "return list;") + "\n}", "Hotel.java — sorted list")}
{code(grab("Hotel.java", "public boolean isAvailable", "return true;") + "\n}", "Hotel.java — isAvailable()")}
{callout("tip", "Why does b.getRoom() == room work?", "<code>==</code> compares references. There is only ever <strong>one</strong> Room object per room number (created in the constructor), and FileManager looks rooms up with <code>hotel.findRoom()</code>, so every booking points to that same object.")}
{code(grab("Hotel.java", "public Booking book(", "return b;") + "\n}", "Hotel.java — book()")}
""")

sec("Code walkthrough", "w-booking", "Booking.java, Customer.java, Room.java", f"""
{code(grab("Booking.java", "public static final double GST_LIMIT", "private boolean cancelled;"), "Booking.java — constants and fields")}
<p><code>static final</code> = one shared constant for the whole class. Every field except <code>cancelled</code> is <code>final</code>:
once a booking is made, only its cancelled flag can change.</p>
{code(grab("Customer.java", "public String getMaskedIdProof", "}"), "Customer.java — masking")}
<p><code>"X".repeat(8) + "5474"</code> → <code>XXXXXXXX5474</code>. The full ID is saved in the file but never printed.</p>
{code(grab("Customer.java", "public static boolean isValidName", "public static boolean isValidIdProof") + '\n    return s.matches("[A-Za-z0-9]{6,20}");\n}', "Customer.java — validation")}
{table(["Regex", "Means"], [["<code>[A-Za-z ]{2,40}</code>", "2 to 40 letters or spaces"], ["<code>[6-9][0-9]{9}</code>", "10 digits, the first one 6–9 (Indian mobile)"],
       ["<code>[^@ |]+@[^@ |]+\\.[^@ |]+</code>", "text @ text . text — no spaces, no extra @, no |"],
       ["<code>[A-Za-z0-9]{6,20}</code>", "6 to 20 letters or digits (so masking always hides some of it)"]])}
{code(grab("Room.java", "public class Room", "public double getPricePerNight") + "\n    // ... toString()\n}", "Room.java")}
""")

sec("Code walkthrough", "w-enum", "RoomType.java — the enum", f"""
{code("\n".join(read("RoomType.java")[6:]).strip(), "RoomType.java")}
{ul(["Each constant (<code>SINGLE</code>…) is an <strong>object</strong> of type RoomType, created once when the class loads.",
     "The constructor has no <code>public</code> — enum constructors are always private.",
     "<code>toString()</code> is <strong>overridden</strong> so printing <code>RoomType.SINGLE</code> shows “Single”.",
     "<code>RoomType.values()</code> gives all four in order — used by Reports.",
     "Enums can be compared with <code>==</code> safely (only one object per constant)."])}
""")

sec("Code walkthrough", "w-exc", "BookingException.java", f"""
{code(grab("BookingException.java", "public class BookingException", "}") + "\n}", "BookingException.java")}
<p>Thrown in <code>Hotel.checkDates()</code>, <code>book()</code> and <code>cancel()</code>, caught in <code>Main</code>:</p>
{code("try {\n" + grab("Main.java", "Display.info(\"Calling hotel.book()", "Display.error(e.getMessage());") + "\n}", "Main.java — bookRoom()")}
""")

sec("Code walkthrough", "w-file", "FileManager.java — saving and loading", f"""
{code(grab("FileManager.java", "public static void save", "writer.newLine();") + "\n        }\n    }\n}", "FileManager.java — save()")}
{code(grab("FileManager.java", "try (BufferedReader reader", "catch (IOException e)") + "\n    Display.error(\"Could not read \" + FILE_NAME + \": \" + e.getMessage());\n}", "FileManager.java — load() loop")}
{code(grab("FileManager.java", "private static Booking parse", "return b;") + "\n}", "FileManager.java — parse()")}
{ul(["<strong>try-with-resources</strong>: anything opened in <code>try ( ... )</code> is closed automatically, even if an exception happens.",
     "<strong>BufferedWriter / BufferedReader</strong> wrap the file in a buffer so we write/read whole lines efficiently.",
     "<code>split(\"\\\\|\")</code>: <code>split</code> takes a regex, and <code>|</code> means OR in regex, so it is escaped.",
     "One bad line throws inside its own <code>try</code>, gets reported, and the loop continues with the next line.",
     "<code>parse()</code> checks a saved line the same way as typed input (guest details, check-out after check-in), because the file can be edited by hand. The Hotel constructor also skips a booking that would double-book a room."])}
""")

sec("Code walkthrough", "w-reports", "Reports.java — streams", f"""
{code(grab("Reports.java", "long cancelled = all.stream()", ".count();") + "\n\n" + grab("Reports.java", "double revenue = all.stream()", ".sum();"), "Reports.java")}
{ul(["<code>stream()</code> — turns the list into a pipeline.",
     "<code>filter(b -&gt; ...)</code> — keeps only items where the lambda returns true.",
     "<code>mapToDouble(b -&gt; b.getTotal())</code> — turns each Booking into a number.",
     "<code>sum()</code> / <code>count()</code> — <em>terminal</em> operations that produce the answer.",
     "The breakdown by room type uses an ordinary nested <code>for</code> loop over <code>RoomType.values()</code>."])}
{term('''##################################################################
#  REPORTS  -  2026-11-29                                        #
##################################################################
#  Total revenue      : Rs. 32,790.00  (excl. cancelled)         #
#  Bookings           : 3 active/completed, 1 cancelled          #
#  Rooms busy tonight : 1 of 10                                  #''')}
""")

sec("Code walkthrough", "w-display", "Display.java — the # screens", f"""
{code(grab("Display.java", "public static void line(String text)", "}"), "Display.java — line()")}
<p>Pads every row with spaces to the same width (66) so the right-hand <code>#</code> always lines up. Too-long text is cut with
<code>substring</code>.</p>
{code(grab("Display.java", "public static void progress", "System.out.println();") + "\n}", "Display.java — progress()")}
<p><code>\\r</code> (carriage return) moves the cursor back to the start of the line, so each print overwrites the last one and the
bar appears to fill. <code>Thread.sleep(25)</code> pauses the main thread 25 ms. <code>sleep</code> can throw the checked
<code>InterruptedException</code>, so it must be caught.</p>
""")

# =================================================================== JAVA IN OUR CODE
sec("Java in our code", "j-oop", "OOP: class, object, the 4 pillars", f"""
{table(["Term", "Meaning", "In our project"],
       [["Class", "A blueprint", "<code>Room</code>, <code>Booking</code>…"],
        ["Object", "One thing built from the blueprint (<code>new</code>)", "<code>new Room(101, RoomType.SINGLE)</code>"],
        ["Encapsulation", "Hide data, expose methods", "private final fields + getters in every model class"],
        ["Abstraction", "Show <em>what</em>, hide <em>how</em>", "Main calls <code>hotel.book()</code> without knowing how clashes are checked"],
        ["Inheritance", "A class reuses another (<code>extends</code>)", "<code>BookingException extends Exception</code>"],
        ["Polymorphism", "One name, many forms", "<code>toString()</code> overridden in Room and RoomType; <code>catch</code> picks the right exception type"]])}
<h3>Constructor and <code>this</code></h3>
{code(grab("Booking.java", "public Booking(int id", "this.checkOut = checkOut;") + "\n}", "Booking.java")}
<p>A constructor has the class's name and no return type; it runs on <code>new</code>. <code>this.id</code> is the field,
<code>id</code> is the parameter — <code>this</code> tells them apart.</p>
<h3>Access modifiers</h3>
{table(["Modifier", "Visible to"], [["<code>private</code>", "only the same class (our fields)"], ["(none)", "same package"],
       ["<code>protected</code>", "same package + subclasses"], ["<code>public</code>", "everyone (our methods)"]])}
""")

sec("Java in our code", "j-static", "static and final", f"""
{table(["Keyword", "On a field", "On a method", "Our example"],
       [["<code>static</code>", "one copy shared by the class", "call without an object", "<code>Display.header()</code>, <code>Customer.isValidPhone()</code>, <code>Hotel.checkDates()</code>"],
        ["<code>final</code>", "can't be reassigned after it is set", "can't be overridden", "<code>private final String name;</code>, <code>GST_LIMIT</code>"]])}
<p><code>main</code> is <code>public static void main(String[] args)</code>: <strong>public</strong> so the JVM can call it,
<strong>static</strong> so no object is needed, <strong>void</strong> because it returns nothing.</p>
{callout("warn", "Trap question", "“Can a static method use <code>this</code>?” — No. A static method belongs to the class, not to any object, so there is no <code>this</code>.")}
""")

sec("Java in our code", "j-exc", "Exceptions", f"""
{table(["", "Checked", "Unchecked"],
       [["Extends", "<code>Exception</code>", "<code>RuntimeException</code>"],
        ["Compiler forces handling?", "Yes — catch it or declare <code>throws</code>", "No"],
        ["Our examples", "<code>BookingException</code>, <code>IOException</code>, <code>InterruptedException</code>",
         "<code>NumberFormatException</code>, <code>DateTimeParseException</code>, <code>IllegalArgumentException</code>"]])}
{ul(["<code>throw</code> — actually throws one exception object: <code>throw new BookingException(\"...\")</code>.",
     "<code>throws</code> — in a method header, warns callers: <code>public Booking book(...) throws BookingException</code>.",
     "<code>try / catch</code> — run code; if it throws, jump to the matching catch.",
     "<code>finally</code> — always runs (we don't need it: try-with-resources closes files for us).",
     "<code>super(message)</code> — calls the parent <code>Exception</code> constructor, so <code>getMessage()</code> returns our text."])}
<p><strong>Why checked?</strong> A failed booking is an expected situation, not a bug. Making it checked means nobody can forget to
handle it.</p>
""")

sec("Java in our code", "j-coll", "Collections: ArrayList, HashMap, Comparator", f"""
{table(["", "ArrayList&lt;Room&gt;", "HashMap&lt;Integer, Booking&gt;"],
       [["Stores", "items in order, by index", "key → value pairs"],
        ["Duplicates", "allowed", "keys unique (put on same key replaces)"],
        ["Find one", "loop: O(n)", "<code>get(key)</code>: about O(1)"],
        ["Why we used it", "rooms are always shown 101→401", "find a booking straight from its ID"]])}
<p><code>&lt;Room&gt;</code> is <strong>generics</strong>: the list can only hold Rooms, so no casting and type errors are caught at
compile time. <code>&lt;&gt;</code> (diamond) lets Java infer the type on the right side.</p>
<p>HashMap stores <code>Integer</code>, not <code>int</code> — collections hold objects, so Java <strong>autoboxes</strong> 1001 to
<code>Integer.valueOf(1001)</code>.</p>
<h3>Sorting with a Comparator</h3>
{code("list.sort(Comparator.comparing(Booking::getCheckIn).thenComparing(Booking::getId));", "Hotel.java")}
<p><code>Booking::getCheckIn</code> is a <strong>method reference</strong> — short for the lambda <code>b -&gt; b.getCheckIn()</code>.
Sort by check-in; if equal, by ID. HashMap has no order, so we always sort before showing.</p>
""")

sec("Java in our code", "j-lambda", "Lambdas and streams", f"""
<p>A <strong>lambda</strong> is a short nameless function: <code>(parameters) -&gt; expression</code>. It can be used wherever Java
expects a <strong>functional interface</strong> (an interface with exactly one abstract method), e.g.
<code>Predicate</code> for <code>filter</code>, <code>Comparator</code> for sorting.</p>
{code('''// the same filter, two ways
all.stream().filter(b -> b.isCancelled()).count();   // lambda
all.stream().filter(Booking::isCancelled).count();   // method reference''', "example", real=False)}
{table(["Kind", "Examples", "Returns"], [["Intermediate (lazy)", "filter, map, mapToDouble, sorted", "another stream"],
       ["Terminal (runs it)", "count, sum, collect, forEach", "a result"]])}
<p>A stream does not change the original list, and it can be used only once.</p>
""")

sec("Java in our code", "j-io", "File handling", f"""
{table(["Class", "Job"], [["<code>File</code>", "represents a path; <code>exists()</code>"], ["<code>FileWriter</code> / <code>FileReader</code>", "write / read characters"],
       ["<code>BufferedWriter</code>", "buffers writes; <code>write()</code>, <code>newLine()</code>"],
       ["<code>BufferedReader</code>", "buffers reads; <code>readLine()</code> returns null at the end"]])}
<p><code>new FileWriter(name)</code> <strong>overwrites</strong>; <code>new FileWriter(name, true)</code> would <strong>append</strong>.
We overwrite because the whole list is saved each time.</p>
""")

sec("Java in our code", "j-misc", "Dates, Strings, Scanner, switch", f"""
{ul(["<code>LocalDate.parse(\"2026-12-01\")</code> — text to date (ISO format YYYY-MM-DD). <code>LocalDate.now()</code> — today.",
     "<code>isBefore()</code>, <code>isAfter()</code>, <code>plusDays(1)</code> — compare and move dates. LocalDate is <strong>immutable</strong>: plusDays returns a new object.",
     "<code>ChronoUnit.DAYS.between(a, b)</code> — whole days from a to b.",
     "<code>String.format(\"%-8s %,10.2f\", ...)</code> — <code>%-8s</code> left-aligned text in 8 chars, <code>%,10.2f</code> number with commas and 2 decimals in 10 chars.",
     "<code>s.matches(regex)</code> — true if the <em>whole</em> string fits the pattern.",
     "<code>Scanner.nextLine()</code> — reads a full line. We always read lines and convert, which avoids the classic <code>nextInt()</code> + <code>nextLine()</code> leftover-newline bug.",
     "<code>switch</code> with <code>case ...: break;</code> — without <code>break</code> execution <em>falls through</em> to the next case.",
     "Strings are <strong>immutable</strong>; compare text with <code>equals()</code> / <code>equalsIgnoreCase()</code>, never <code>==</code>."])}
""")

# =================================================================== SYLLABUS EXTRAS
sec("Syllabus extras", "x-poly", "Interfaces, abstract classes, polymorphism", f"""
<p class="muted">Not in our code — be ready to explain them and say where they <em>could</em> fit.</p>
{table(["", "Abstract class", "Interface"],
       [["Keyword", "<code>abstract class</code>, <code>extends</code>", "<code>interface</code>, <code>implements</code>"],
        ["Methods", "abstract + normal", "abstract + <code>default</code> / <code>static</code> (Java 8+)"],
        ["Fields", "any", "only <code>public static final</code> constants"],
        ["How many", "extend only one", "implement many"],
        ["Constructor", "yes", "no"]])}
{code('''interface Billable { double getTotal(); }      // what a class can do
class Booking implements Billable {
    public double getTotal() { ... }
}''', "example — where an interface could fit", real=False)}
{table(["", "Overloading", "Overriding"],
       [["Where", "same class", "subclass"], ["Signature", "same name, different parameters", "same name and parameters"],
        ["Decided", "compile time (static)", "run time (dynamic)"], ["Ours", "—", "<code>toString()</code> in Room, RoomType"]])}
""")

sec("Syllabus extras", "x-generics", "Generics", f"""
<p>Generics let one class work with any type safely. We <em>use</em> them (<code>ArrayList&lt;Room&gt;</code>,
<code>HashMap&lt;Integer, Booking&gt;</code>); writing our own would look like this:</p>
{code('''class Repository<T> {
    private ArrayList<T> items = new ArrayList<>();
    void add(T item) { items.add(item); }
    T get(int i)     { return items.get(i); }
}
Repository<Room> rooms = new Repository<>();''', "example", real=False)}
{ul(["Type safety at compile time, no casting.", "Works only with objects — <code>ArrayList&lt;int&gt;</code> is not allowed; use <code>Integer</code>.",
     "Bounded type: <code>&lt;T extends Number&gt;</code>. Wildcard: <code>List&lt;?&gt;</code>."])}
""")

sec("Syllabus extras", "x-threads", "Multithreading", f"""
<p>We only use <code>Thread.sleep()</code> on the main thread. Theory to know:</p>
{code('''class Saver extends Thread {               // way 1: extend Thread
    public void run() { /* work */ }
}
Runnable r = () -> System.out.println("hi"); // way 2: Runnable (preferred)
new Thread(r).start();                     // start() runs run() on a new thread''', "example", real=False)}
{ul(["Lifecycle: <strong>New → Runnable → Running → Blocked/Waiting → Terminated</strong>.",
     "<code>start()</code> creates a new thread; calling <code>run()</code> directly just runs it on the current thread.",
     "<code>synchronized</code> lets only one thread run a method/block at a time — prevents two threads booking the same room at once.",
     "<code>sleep()</code> pauses and keeps locks; <code>wait()</code> releases the lock and waits for <code>notify()</code>.",
     "<strong>Where it would fit:</strong> if two receptionists booked at the same time, <code>book()</code> would need <code>synchronized</code>. Our app has one user, so it isn't needed."])}
""")

sec("Syllabus extras", "x-jdbc", "JDBC — if we used a database", f"""
<p>We chose a text file so the demo works on any laptop with no database server. With JDBC (MySQL), saving a booking would look like:</p>
{code('''Connection con = DriverManager.getConnection(
        "jdbc:mysql://localhost:3306/hotel", "user", "password");
PreparedStatement ps = con.prepareStatement(
        "INSERT INTO bookings VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)");
ps.setInt(1, b.getId());
ps.setString(2, c.getName());
// ... one set for each ?
ps.executeUpdate();            // INSERT / UPDATE / DELETE
ResultSet rs = ps.executeQuery(); // for SELECT, then while (rs.next())''', "example", real=False)}
{ul(["Steps: load driver → get <code>Connection</code> → create <code>Statement</code>/<code>PreparedStatement</code> → execute → process <code>ResultSet</code> → close.",
     "<strong>PreparedStatement</strong> is precompiled and uses <code>?</code> placeholders — faster and stops <strong>SQL injection</strong>.",
     "<strong>Transaction</strong>: <code>con.setAutoCommit(false)</code> … <code>commit()</code> or <code>rollback()</code> — all-or-nothing.",
     "<strong>DAO</strong> pattern: put all database code in one class. Our <code>FileManager</code> is already that one place, so switching to a database would only change FileManager."])}
""")

sec("Syllabus extras", "x-basics", "JVM, packages, wrappers, Strings, testing", f"""
{table(["Term", "Meaning"],
       [["JDK", "Development kit: compiler (<code>javac</code>) + JRE + tools"], ["JRE", "Runtime: JVM + libraries, to run programs"],
        ["JVM", "Runs bytecode (<code>.class</code>); makes Java platform independent"],
        ["Bytecode", "What <code>javac</code> produces; same on every OS"],
        ["Garbage collection", "JVM frees objects nobody references any more"],
        ["Package", "A folder/namespace for classes (<code>package hotel;</code>). We use the default package to keep it simple"],
        ["Wrapper class", "<code>Integer</code>, <code>Double</code>, <code>Boolean</code>… object versions of primitives"],
        ["Autoboxing", "Automatic <code>int → Integer</code> (and unboxing back)"],
        ["String vs StringBuilder", "String is immutable; StringBuilder is mutable and faster for many appends"],
        ["<code>==</code> vs <code>equals()</code>", "same object vs same content"],
        ["JUnit", "Testing framework: <code>@Test</code> methods with <code>assertEquals(expected, actual)</code>"]])}
{code('''@Test
void suiteTwoNightsCosts21240() {
    Room suite = new Room(401, RoomType.SUITE);
    Booking b = new Booking(1, c, suite, LocalDate.of(2026,12,10), LocalDate.of(2026,12,12));
    assertEquals(21240.0, b.getTotal(), 0.01);
}''', "example — how we would test the bill", real=False)}
""")

# =================================================================== VIVA QUESTIONS
P = []
P.append(qa("Explain your project in one minute.", "Use the 30-second pitch, then offer the demo: “Shall I show a booking?”", "Project"))
P.append(qa("Why a console app and not a GUI?", "We wanted the logic to be the focus and easy to explain line by line. The terminal output shows each step (OK/FAIL, loading bar), so it's still clear for the user. The rules are all in <code>Hotel</code>, so a GUI could be added later without changing them.", "Project"))
P.append(qa("Which class is the most important and why?", "<code>Hotel</code>. It owns the rooms and bookings and enforces every rule — availability, dates, cancelling. <code>Main</code> only reads input and calls Hotel.", "Project"))
P.append(qa("How do you prevent double booking?", "<code>isAvailable()</code> checks every booking for that room with <code>overlaps()</code>: <code>in.isBefore(checkOut) &amp;&amp; checkIn.isBefore(out)</code>. It's checked when showing free rooms <em>and again</em> inside <code>book()</code>.", "Logic"))
P.append(qa("Can a guest check in on the day another checks out?", "Yes. Check-out day is not a night. For 1→3 Dec and 3→5 Dec, <code>3 Dec.isBefore(3 Dec)</code> is false, so no clash.", "Logic"))
P.append(qa("How is the bill calculated?", "nights = <code>ChronoUnit.DAYS.between(checkIn, checkOut)</code>; rent = nights × price; GST = 5% if price ≤ 7,500/night else 18%; total = rent + GST. Suite 2 nights = 21,240.", "Logic"))
P.append(qa("Why is GST 5% or 18%?", "Those are the GST slabs for hotel rooms in India: up to Rs. 7,500 a night is 5%, above that is 18%. That's why we priced the Suite at 9,000 — to show both.", "Logic"))
P.append(qa("How are booking IDs generated? Can two bookings get the same ID?", "<code>nextId</code> starts at 1001 and increases after each booking. On start-up it becomes highest saved ID + 1. The HashMap key is the ID, and a duplicate in the file is skipped, so IDs stay unique.", "Logic"))
P.append(qa("What happens if bookings.txt is deleted?", "<code>file.exists()</code> is false, so <code>load()</code> returns an empty list and the hotel starts with no bookings. The file is created again on the next save.", "What if"))
P.append(qa("What if someone edits bookings.txt and breaks a line?", "Each line is parsed inside its own try/catch. The broken line is skipped with a [ FAIL ] warning; all other lines still load.", "What if"))
P.append(qa("What if bookings.txt can't be saved (read-only or full disk)?", "<code>FileManager.save()</code> throws <code>IOException</code>; <code>Main.save()</code> catches it, prints why, and returns false. Then the program says the booking is made but <strong>not saved</strong>, instead of pretending it worked.", "What if"))
P.append(qa("What if someone edits bookings.txt so two bookings clash?", "While loading, Hotel checks each booking with <code>isAvailable()</code>. The first one is kept; the clashing one is skipped with a warning. Invalid guest details and check-out before check-in are also skipped.", "What if"))
P.append(qa("Can someone book 5 years ahead or for 6 months?", "No. <code>checkDates()</code> allows check-in up to one year ahead and at most 30 nights per booking.", "What if"))
P.append(qa("What if the user types letters in the menu?", "<code>readInt()</code> catches <code>NumberFormatException</code> and returns -1; the switch's <code>default</code> prints “choose 0 to 7”. No crash.", "What if"))
P.append(qa("What if the user enters a wrong date format?", "<code>LocalDate.parse()</code> throws <code>DateTimeParseException</code>; <code>readDates()</code> catches it and shows an example of the right format.", "What if"))
P.append(qa("Why can't you cancel an ongoing stay?", "The guest is already in the room. Hotel.cancel() throws unless check-in is after today; Main also checks that status is “Upcoming” before asking.", "What if"))
P.append(qa("How would you add a new room or a new room type?", "New room: one line in the Hotel constructor, e.g. <code>rooms.add(new Room(402, RoomType.SUITE));</code>. New type: one constant in the enum, e.g. <code>PENTHOUSE(\"Penthouse\", 15000)</code>. Nothing else changes.", "Change"))
P.append(qa("How would you move to a database?", "Only <code>FileManager</code> would change: replace the file code with JDBC (<code>PreparedStatement</code> INSERT/UPDATE, SELECT into a ResultSet). Hotel and Main wouldn't change, because all storage is in one class.", "Change"))
P.append(qa("What if two receptionists book at the same time?", "Our app has one user at a time. With threads or a server, <code>book()</code> would need <code>synchronized</code> (or a database transaction) so two bookings can't both pass the availability check.", "Change"))
P.append(qa("What are the limitations of your project?", "Single user; text file instead of a database; rooms are fixed in code; dates must be typed as YYYY-MM-DD; no login or payment. We kept it this way so it's simple and reliable for the demo.", "Honest"))
W = []
W.append(qa("Why HashMap for bookings and ArrayList for rooms?", "Rooms are few and always shown in order → list. Bookings are looked up by ID for bill/cancel → HashMap gives direct <code>get(id)</code> without looping.", "Why"))
W.append(qa("Why an enum for room type instead of a String?", "Fixed set of values; a typo is a compile error; each price lives with its type; we can loop with <code>values()</code> and compare with <code>==</code>.", "Why"))
W.append(qa("Why make BookingException checked?", "A failed booking is an expected situation. Checked means the compiler forces every caller of <code>book()</code>/<code>cancel()</code> to handle it — we can't forget.", "Why"))
W.append(qa("Why are the fields private final?", "Encapsulation: other classes can't change a booking's dates or a customer's phone by mistake. <code>final</code> means they're set once in the constructor.", "Why"))
W.append(qa("Why are Display's methods static?", "Display has no data of its own — it just prints. Static means we call <code>Display.header()</code> without creating an object.", "Why"))
W.append(qa("Why try-with-resources?", "It closes the reader/writer automatically, even if an exception happens, so the file is never left open or half-written.", "Why"))
W.append(qa("Why BufferedWriter and not just FileWriter?", "It collects text in memory and writes in bigger chunks — fewer disk operations. It also gives <code>newLine()</code>.", "Why"))
W.append(qa("Why read every input with nextLine()?", "Mixing <code>nextInt()</code> and <code>nextLine()</code> leaves a newline behind and skips the next input. Reading lines and converting avoids that bug.", "Why"))
W.append(qa("Why does Hotel.book() check the dates again if Main already did?", "The rules must live in one place — Hotel. Main is just the screen; if another screen (a GUI) called <code>book()</code>, the checks would still run.", "Why"))
W.append(qa("Why is the ID proof masked?", "Privacy: the bill may be printed or seen by others. Only the last 4 characters are shown; the full ID stays in the file.", "Why"))
D = table(["Question", "Short answer"], [
    ["ArrayList vs array", "array: fixed size, can hold primitives. ArrayList: grows, only objects, has methods."],
    ["ArrayList vs LinkedList", "ArrayList: fast index access. LinkedList: fast insert/delete in the middle."],
    ["HashMap vs HashSet", "HashMap: key → value. HashSet: unique values only (uses a HashMap inside)."],
    ["HashMap vs TreeMap", "HashMap: no order, ~O(1). TreeMap: keys sorted, O(log n)."],
    ["Comparable vs Comparator", "Comparable: <code>compareTo()</code> inside the class, one natural order. Comparator: separate object, many orders (we use this)."],
    ["throw vs throws", "throw: throws an object. throws: declares in the method header."],
    ["checked vs unchecked", "checked: compiler forces handling (Exception). unchecked: RuntimeException."],
    ["final vs finally vs finalize", "final: can't change. finally: block that always runs. finalize: old GC hook (deprecated)."],
    ["== vs equals()", "same object vs same content."],
    ["String vs StringBuilder", "immutable vs mutable."],
    ["static vs instance", "belongs to the class vs to each object."],
    ["abstract class vs interface", "see Syllabus extras."],
    ["overloading vs overriding", "same class, different parameters (compile time) vs subclass, same signature (run time)."],
    ["break vs continue", "leave the loop vs skip to the next iteration (we use continue in load())."],
    ["JDK vs JRE vs JVM", "develop vs run vs execute bytecode."]])
ONE = [
    ("Default value of an int field / object field?", "0 / null"),
    ("What does <code>matches()</code> check?", "the whole string against a regex"),
    ("Return type of <code>readLine()</code> at end of file?", "null"),
    ("What does <code>super(message)</code> do?", "calls the parent class's constructor"),
    ("Can an enum have a constructor?", "yes, always private"),
    ("Can a constructor be static?", "no"),
    ("Can we have two main methods?", "overloaded, yes; only <code>main(String[] args)</code> is the entry point"),
    ("What is <code>args</code> in main?", "command-line arguments as a String array"),
    ("Is Java pass-by-value?", "yes — for objects the reference is copied"),
    ("What does <code>%,.2f</code> print for 21240?", "21,240.00"),
    ("Is LocalDate mutable?", "no, immutable"),
    ("Which loop runs at least once?", "do-while"),
    ("Size of int / double?", "4 bytes / 8 bytes"),
    ("What is a method reference?", "<code>Class::method</code>, short form of a lambda"),
    ("Who calls the garbage collector?", "the JVM, automatically"),
]
ONEL = "<ol class='oneliner'>" + "".join(f"<li><span>{q}</span><b>{a}</b></li>" for q, a in ONE) + "</ol>"

sec("Viva questions", "q-project", "Questions about our project", "<p class='muted'>Click a question to see the answer. Say it in your own words.</p>"
    + '<div class="qtools"><button class="btn" data-open="q-project">Open all</button><button class="btn" data-close="q-project">Close all</button></div>' + "".join(P))
sec("Viva questions", "q-why", "“Why did you use this?”", "".join(W))
sec("Viva questions", "q-trace", "Read the code — predict the output", "".join([
    qa("A booking from 2026-12-01 to 2026-12-04 in room 301. What is getNights() and getTotal()?",
       "Nights = 3. Rent = 3 × 4,000 = 12,000. 4,000 ≤ 7,500 so GST 5% = 600. Total = <strong>12,600</strong>.", "Trace"),
    qa('What does Display.line("Hi") print?', "<code>#  Hi</code> followed by 58 spaces and <code>  #</code> — 66 characters in total.", "Trace"),
    qa('Customer.isValidPhone("98765 43210")?', "false — the space is not a digit, and <code>matches()</code> needs the whole string to match.", "Trace"),
    qa('new Customer("A","1","a@b.c","AB12345678").getMaskedIdProof()?', "<code>XXXXXX5678</code> — 10 characters, so 6 X's + last 4.", "Trace"),
    qa("What if we remove `!cancelled &&` from overlaps()?", "Cancelled bookings would still block the room — the room would never become free again after cancelling.", "Trace"),
    qa("In Main's switch, what if we forget a break after case 1?", "Fall-through: after viewing rooms it would also run case 2 (check availability).", "Trace"),
]))
sec("Viva questions", "q-diff", "“Difference between…”", D)
sec("Viva questions", "q-one", "Quick one-liners", ONEL)
sec("Viva questions", "q-dont", "Don't say this in the viva", table(["Don't say", "Say instead"], [
    ["“The program is 100% secure.”", "“It validates every input and masks the ID proof; a real system would also need login and encryption.”"],
    ["“HashMap keeps the bookings in order.”", "“HashMap has no order, so we sort with a Comparator before listing.”"],
    ["“We used multithreading.”", "“We only use Thread.sleep() for the loading bar; real threads would need synchronized.”"],
    ["“We used JDBC.”", "“We used file handling. JDBC would only change FileManager.”"],
    ["“static means constant.”", "“static means shared by the class; final means can't change.”"],
    ["“I don't know.” (and stop)", "“I'm not sure, but I think… — I'd check by…”"]]))

# =================================================================== PRACTICE
sec("Practice", "test", "MCQ self-test", '<p class="muted">Pick an answer — it marks right away and explains. Your score is at the bottom.</p><div id="mcq"></div><div class="score" id="mcqScore"></div><button class="btn" id="mcqReset">Restart test</button>')
sec("Practice", "flashcards", "Flashcards", '<p class="muted">Click a card (or press Space) to flip it. Arrow keys move between cards.</p><div class="flash" id="flash" tabindex="0" role="button" aria-label="Flashcard, press space to flip"><div class="face front" id="fFront"></div><div class="face back" id="fBack"></div></div><div class="fnav"><button class="btn" id="fPrev">← Prev</button><span id="fCount"></span><button class="btn" id="fNext">Next →</button><button class="btn" id="fShuffle">Shuffle</button></div>')

# =================================================================== TEAM
sec("Team", "roles", "Who answers what", table(["Member", "Slides", "Be the expert on", "Practise saying"], [
    ["<strong>Atharv</strong>", "1–4", "The problem, the 7 features, why core Java + a text file, the 10 files and their jobs, how to run it", "the pitch; “each file has one job”"],
    ["<strong>Arshpreet</strong>", "5–8", "Main ↔ Hotel, the booking flow, encapsulation, constructors, static/final, enum, how to extend it (DB, GUI)", "the class diagram; why an enum; “only FileManager would change”"],
    ["<strong>Manan</strong>", "9–14", "ArrayList vs HashMap, Comparator, the overlap rule, bill and GST, BookingException (checked, throw/throws, super), file handling, try-with-resources", "the overlap formula with an example; the bill for Suite 2 nights; how one bad line is skipped"]])
    + callout("tip", "Everyone", "Any of you may be asked anything. Each of you should be able to run the demo and explain <code>Hotel.book()</code>."))
sec("Team", "last10", "Last 10 minutes before the viva", ul([
    "Compile once: <code>javac *.java</code> — and make one test booking so <code>bookings.txt</code> has data.",
    "Know the numbers: 10 files, 10 rooms, 4 types, IDs from 1001, GST 5% / 18% at Rs. 7,500.",
    "Overlap rule: <code>in.isBefore(checkOut) &amp;&amp; checkIn.isBefore(out)</code>.",
    "Suite, 2 nights = 18,000 + 3,240 = <strong>21,240</strong>.",
    "Checked exception = extends Exception = must catch. Ours: BookingException.",
    "HashMap = find by ID; ArrayList = ordered rooms; Comparator = sort by check-in.",
    "try-with-resources closes files; <code>split(\"\\\\|\")</code> because | is a regex symbol.",
    "Not in our code (say so honestly): JDBC, interfaces, generics we wrote, real threads, packages, JUnit."]))

# =================================================================== MCQ + FLASHCARDS DATA
MCQ = [
    ("Which collection stores our bookings?", ["ArrayList<Booking>", "HashMap<Integer, Booking>", "HashSet<Booking>", "Booking[]"], 1, "Key = booking ID, value = the Booking."),
    ("BookingException is a…", ["unchecked exception", "checked exception", "error", "interface"], 1, "It extends Exception (not RuntimeException)."),
    ("Room 102 is booked 1→3 Dec. Which request is allowed?", ["2→4 Dec", "1→2 Dec", "3→5 Dec", "30 Nov→2 Dec"], 2, "Check-out day (3 Dec) is free again."),
    ("GST on a Rs. 4,000 room is…", ["0%", "5%", "12%", "18%"], 1, "Up to Rs. 7,500 a night → 5%."),
    ("What does try-with-resources do?", ["Retries on error", "Closes the resource automatically", "Ignores exceptions", "Runs in a thread"], 1, "Anything opened in try( ) is closed for you."),
    ("Enum constructors are always…", ["public", "protected", "private", "static"], 2, "Java calls them once per constant."),
    ("Why split(\"\\\\|\") and not split(\"|\")?", ["| is a regex OR symbol", "Java has no | char", "It's faster", "No reason"], 0, "split takes a regex, so | must be escaped."),
    ("Booking::getCheckIn is a…", ["constructor call", "method reference", "static import", "generic type"], 1, "Short form of b -> b.getCheckIn()."),
    ("Which is a terminal stream operation?", ["filter", "map", "sum", "sorted"], 2, "Terminal operations produce the result."),
    ("A static method can use 'this'?", ["Yes", "No", "Only in enums", "Only in main"], 1, "There's no object for a static method."),
    ("What happens when bookings.txt doesn't exist?", ["Crash", "Empty hotel, file made on next save", "Asks the user", "Loads defaults"], 1, "load() returns an empty list."),
    ("Which keyword makes a field unchangeable after it's set?", ["static", "private", "final", "const"], 2, "final = assigned once."),
    ("Integer.parseInt(\"abc\") throws…", ["IOException", "NumberFormatException", "BookingException", "Nothing"], 1, "We catch it in readInt() and return -1."),
    ("HashMap.get(id) on a missing key returns…", ["0", "an exception", "null", "an empty Booking"], 2, "That's why we check for null."),
    ("Which file would change if we moved to MySQL?", ["Main.java", "Hotel.java", "FileManager.java", "Booking.java"], 2, "All storage code is in FileManager."),
]
CARDS = [
    ("Encapsulation", "Keep fields private; give access through methods. Ours: private final fields + getters."),
    ("Constructor", "Runs on new; same name as the class; no return type; sets the fields."),
    ("this", "Refers to the current object; tells a field apart from a parameter with the same name."),
    ("static", "Belongs to the class, not objects. Display.header() needs no object."),
    ("final", "Can't be reassigned (field), overridden (method) or extended (class)."),
    ("enum", "Fixed set of constant objects. RoomType: SINGLE, DOUBLE, DELUXE, SUITE."),
    ("Inheritance", "A class extends another to reuse it. BookingException extends Exception."),
    ("Checked exception", "Compiler forces catch or throws. Extends Exception."),
    ("throw vs throws", "throw = throws an object; throws = declared in the method header."),
    ("try-with-resources", "try (Resource r = ...) { } — r is closed automatically."),
    ("ArrayList", "Resizable ordered list of objects. Our rooms."),
    ("HashMap", "Key → value with fast lookup. Our bookings by ID."),
    ("Comparator", "Object that decides order. comparing(Booking::getCheckIn)."),
    ("Lambda", "Nameless function: b -> b.getTotal()."),
    ("Stream", "Pipeline: stream().filter(...).mapToDouble(...).sum()."),
    ("Overlap rule", "in.isBefore(checkOut) && checkIn.isBefore(out) — and not cancelled."),
    ("GST rule", "≤ Rs. 7,500/night → 5%; above → 18%."),
    ("LocalDate", "Immutable date. parse(), now(), isBefore(), plusDays()."),
    ("Regex [6-9][0-9]{9}", "Ten digits starting with 6–9 — our phone check."),
    ("Generics", "Type parameter <T>: ArrayList<Room> holds only Rooms, no casting."),
    ("PreparedStatement", "Precompiled SQL with ? placeholders; prevents SQL injection."),
    ("synchronized", "Only one thread at a time in that method/block."),
    ("JVM", "Runs bytecode — why Java is platform independent."),
    ("Autoboxing", "int → Integer automatically (HashMap<Integer, ...>)."),
]

# =================================================================== PAGE
nav, groups = [], []
for g, sid, title, _ in SECTIONS:
    if g not in groups:
        groups.append(g)
        nav.append(f'<div class="navg">{html.escape(g)}</div>')
    nav.append(f'<a href="#{sid}" data-sec="{sid}">{html.escape(title)}</a>')
body = "".join(f'<section id="{sid}" class="sec" data-group="{html.escape(g)}"><div class="kicker">{html.escape(g)}</div>'
               f'<h2>{html.escape(title)}</h2>{content}</section>' for g, sid, title, content in SECTIONS)

CSS = r"""
:root{--ink:#22252B;--teal:#35605E;--teal-d:#2C504E;--brass:#A57F45;--red:#B5574C;
--bg:#FAF9F7;--surface:#FFFFFF;--sunken:#F3F1EE;--border:#E5E8EB;--text:#22252B;--muted:#5F6A70;--faint:#8A9298;
--brand:#35605E;--brand-soft:#E2ECEA;--accent:#8A6A38;--accent-soft:#F3EBDD;--good:#3F7A3A;--bad:#B5574C;
--code-bg:#1C2026;--code-text:#E7EAEE;--ck:#8FB8B2;--cs:#D4B98A;--cc:#7C8590;--ct:#D6C6B8;--cn:#B9C7CD;
--r:12px;--sh:0 1px 2px rgba(34,37,43,.05),0 4px 14px rgba(34,37,43,.06);
--font:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
--mono:ui-monospace,"SF Mono",Menlo,Consolas,"Courier New",monospace;}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1A1C21;--surface:#22252B;--sunken:#1F2228;--border:#333942;
--text:#EDEFF1;--muted:#AEB6BC;--faint:#7E868C;--brand:#8FB8B2;--brand-soft:#243331;--accent:#D4B98A;--accent-soft:#2C2723;
--good:#8FB98A;--bad:#E0897F;--red:#E0897F;--code-bg:#15181C;--sh:0 1px 2px rgba(0,0,0,.3),0 4px 14px rgba(0,0,0,.3);}}
:root[data-theme="dark"]{--bg:#1A1C21;--surface:#22252B;--sunken:#1F2228;--border:#333942;
--text:#EDEFF1;--muted:#AEB6BC;--faint:#7E868C;--brand:#8FB8B2;--brand-soft:#243331;--accent:#D4B98A;--accent-soft:#2C2723;
--good:#8FB98A;--bad:#E0897F;--red:#E0897F;--code-bg:#15181C;--sh:0 1px 2px rgba(0,0,0,.3),0 4px 14px rgba(0,0,0,.3);}
*,*::before,*::after{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:76px}
body{margin:0;font-family:var(--font);background:var(--bg);color:var(--text);line-height:1.6;font-size:16px;-webkit-font-smoothing:antialiased}
h1,h2,h3,h4{line-height:1.25;margin:0 0 .5em;letter-spacing:-.01em}
h2{font-size:clamp(1.35rem,3vw,1.75rem)}h3{font-size:1.1rem;margin-top:1.4em}h4{font-size:1rem}
p{margin:0 0 1em}a{color:var(--brand)}code{font-family:var(--mono);font-size:.86em;background:var(--sunken);padding:.1em .35em;border-radius:5px;border:1px solid var(--border)}
.topbar{position:fixed;inset:0 0 auto 0;height:60px;z-index:20;display:flex;align-items:center;gap:12px;padding:0 16px;
background:color-mix(in srgb,var(--surface) 90%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--border)}
.brand{font-weight:800;white-space:nowrap;display:flex;align-items:center;gap:8px}
.brand i{width:10px;height:10px;border-radius:50%;background:var(--brass);box-shadow:0 0 0 4px var(--accent-soft)}
.search{flex:1;max-width:420px}.search input{width:100%;height:38px;border-radius:999px;border:1px solid var(--border);background:var(--sunken);color:var(--text);padding:0 16px;font:inherit;font-size:.92rem}
.spacer{flex:1}.btn{font:inherit;font-size:.86rem;height:36px;padding:0 14px;border-radius:999px;border:1px solid var(--border);background:var(--surface);color:var(--text);cursor:pointer}
.btn:hover{border-color:var(--brand)}#menuBtn{display:none}
.side{position:fixed;top:60px;bottom:0;left:0;width:272px;overflow:auto;padding:16px 12px 40px;border-right:1px solid var(--border);background:var(--surface)}
.navg{font-size:.7rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:16px 10px 6px}
.side a{display:block;padding:6px 10px;border-radius:8px;color:var(--muted);text-decoration:none;font-size:.9rem}
.side a:hover{background:var(--sunken);color:var(--text)}.side a.on{background:var(--brand-soft);color:var(--brand);font-weight:700}
main{margin-left:272px;padding:84px clamp(16px,4vw,56px) 80px;max-width:1080px}
.hero{background:var(--ink);color:#F3F1EC;border-radius:18px;padding:28px 30px;margin-bottom:28px}
.hero h1{font-size:clamp(1.6rem,4vw,2.3rem);margin:0 0 6px}.hero p{color:#AEB6BC;margin:0}.hero b{color:#D4B98A}
.sec{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:26px clamp(16px,3vw,30px);margin-bottom:22px;box-shadow:var(--sh)}
.kicker{font-size:.7rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-bottom:4px}
.lead{font-size:1.06rem}.muted{color:var(--muted)}.small{font-size:.86rem}
.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px;margin:14px 0}
.card{border:1px solid var(--border);border-radius:var(--r);padding:16px;background:var(--bg)}.card p{margin:0;font-size:.93rem;color:var(--muted)}
.callout{border-radius:var(--r);padding:14px 16px;margin:14px 0;display:grid;gap:4px;font-size:.95rem}
.callout.tip{background:var(--brand-soft)}.callout.tip strong{color:var(--brand)}.callout.warn{background:var(--accent-soft)}.callout.warn strong{color:var(--accent)}
.pitch{margin:0;padding:18px 20px;border-radius:var(--r);background:var(--accent-soft);font-size:1.05rem}
figure.code{margin:14px 0;border-radius:var(--r);overflow:hidden;background:var(--code-bg);border:1px solid #2C313A}
figure.code figcaption{display:flex;justify-content:space-between;align-items:center;gap:8px;padding:8px 14px;font-family:var(--mono);font-size:.76rem;color:#8A929C;border-bottom:1px solid #2C313A}
figure.code pre{margin:0;padding:14px 16px;overflow:auto;font-family:var(--mono);font-size:.84rem;line-height:1.55;color:var(--code-text)}
figure.code code{background:none;border:0;padding:0;font-size:inherit;color:inherit}
.k{color:var(--ck)}.s{color:var(--cs)}.c{color:var(--cc);font-style:italic}.t{color:var(--ct)}.n{color:var(--cn)}
figure.term pre{color:#D9DEE3}
.badge{font-family:var(--font);font-size:.66rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:2px 8px;border-radius:999px}
.badge.real{background:#2D4644;color:#BFE0DA}.badge.ex{background:#4A3E2B;color:#E8D3AE}
.tablewrap{overflow-x:auto;margin:12px 0}table{border-collapse:collapse;width:100%;font-size:.92rem}
th{text-align:left;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);padding:8px 10px;border-bottom:2px solid var(--border)}
td{padding:9px 10px;border-bottom:1px solid var(--border);vertical-align:top}tr:nth-child(even) td{background:var(--bg)}
.good{color:var(--good);font-weight:700}.bad{color:var(--bad);font-weight:700}
ol.steps{padding-left:1.2em}ol.steps li{margin-bottom:.6em}
.diagram{overflow-x:auto;margin:12px 0}.diagram svg{width:100%;min-width:560px;height:auto;display:block}
.dg rect{fill:var(--surface);stroke:var(--border);stroke-width:1.5}.dg rect.core{fill:var(--ink);stroke:var(--ink)}
.dg rect.file{fill:var(--accent-soft);stroke:var(--accent)}.dg rect.soft{fill:var(--brand-soft);stroke:none}
.dg text{text-anchor:middle;font-family:var(--mono);font-weight:700;font-size:14px;fill:var(--brand)}
.dg text.sub{font-family:var(--font);font-weight:400;font-size:11px;fill:var(--muted)}.dg text.coret{fill:#F3F1EC}.dg text.corets{fill:#AEB6BC}
.dl line{stroke:var(--faint);stroke-width:1.6}.dl line.red{stroke:var(--red)}
.lbl{font-family:var(--mono);font-size:10px;fill:var(--muted);text-anchor:middle}.lbl.red{fill:var(--red)}
details.qa{border:1px solid var(--border);border-radius:var(--r);margin:8px 0;background:var(--bg)}
details.qa summary{overflow-wrap:anywhere;cursor:pointer;padding:12px 14px;font-weight:650;list-style:none;display:flex;gap:10px;align-items:baseline}
details.qa summary::-webkit-details-marker{display:none}details.qa summary::before{content:"+";color:var(--brand);font-weight:800;width:12px;flex:none}
details.qa[open] summary::before{content:"–"}details.qa .ans{overflow-wrap:anywhere;padding:0 16px 14px 36px;color:var(--text)}
.qtag{font-size:.64rem;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--accent);background:var(--accent-soft);padding:2px 7px;border-radius:999px;flex:none}
.qtools{display:flex;gap:8px;margin-bottom:8px}
ol.oneliner{padding-left:1.4em}ol.oneliner li{margin:6px 0}ol.oneliner li span{margin-right:8px}ol.oneliner b{color:var(--brand)}
.mq{border:1px solid var(--border);border-radius:var(--r);padding:14px 16px;margin:10px 0;background:var(--bg)}
.mq p{font-weight:650;margin-bottom:8px}.mq .opts{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:8px}
.mq button{font:inherit;font-size:.92rem;text-align:left;padding:9px 12px;border-radius:10px;border:1px solid var(--border);background:var(--surface);color:var(--text);cursor:pointer}
.mq button:hover:not(:disabled){border-color:var(--brand)}.mq button.right{border-color:var(--good);background:color-mix(in srgb,var(--good) 14%,var(--surface))}
.mq button.wrong{border-color:var(--bad);background:color-mix(in srgb,var(--bad) 14%,var(--surface))}.mq .why{margin:8px 0 0;font-size:.9rem;color:var(--muted)}
.score{font-weight:800;font-size:1.1rem;margin:14px 0}
.flash{position:relative;height:210px;perspective:1000px;cursor:pointer;margin:12px 0;outline:none}
.flash .face{position:absolute;inset:0;border-radius:16px;display:flex;align-items:center;justify-content:center;text-align:center;padding:24px;backface-visibility:hidden;transition:transform .45s ease;font-size:1.15rem}
.flash .front{background:var(--ink);color:#F3F1EC;font-weight:800;font-size:1.5rem}.flash .back{background:var(--brand-soft);color:var(--text);transform:rotateY(180deg)}
.flash.flip .front{transform:rotateY(180deg)}.flash.flip .back{transform:rotateY(0)}.flash:focus-visible{box-shadow:0 0 0 3px var(--brand);border-radius:16px}
.fnav{display:flex;gap:10px;align-items:center;flex-wrap:wrap}#fCount{color:var(--muted);min-width:70px;text-align:center}
.empty{display:none;padding:30px;text-align:center;color:var(--muted)}
@media (max-width:900px){#printBtn{display:none}.side{transform:translateX(-100%);transition:transform .25s;z-index:30;width:280px}.side.open{transform:none}main{margin-left:0}#menuBtn{display:inline-block}.brand span{display:none}}
@media (prefers-reduced-motion:reduce){.flash .face{transition:none}html{scroll-behavior:auto}}
@media print{.topbar,.side,.qtools,#mcqReset,.fnav{display:none}main{margin:0;padding:0}details.qa{break-inside:avoid}details.qa .ans{display:block}.sec{box-shadow:none}}
"""

JS = r"""
(function(){
var root=document.documentElement;
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v);}catch(e){return null;}}
var saved=store('hotel-notes-theme'); if(saved) root.setAttribute('data-theme',saved);
document.getElementById('themeBtn').onclick=function(){
  var dark=root.getAttribute('data-theme')==='dark'||(!root.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
  var next=dark?'light':'dark'; root.setAttribute('data-theme',next); store('hotel-notes-theme',next);};
var side=document.getElementById('side');
document.getElementById('menuBtn').onclick=function(){side.classList.toggle('open');};
side.addEventListener('click',function(e){if(e.target.tagName==='A')side.classList.remove('open');});
// search
var secs=[].slice.call(document.querySelectorAll('.sec')), links=[].slice.call(document.querySelectorAll('.side a'));
document.getElementById('q').addEventListener('input',function(){
  var q=this.value.trim().toLowerCase(), shown=0;
  secs.forEach(function(s){var hit=!q||s.textContent.toLowerCase().indexOf(q)>-1; s.style.display=hit?'':'none'; if(hit)shown++;
    if(q&&hit){[].forEach.call(s.querySelectorAll('details.qa'),function(d){d.open=d.textContent.toLowerCase().indexOf(q)>-1;});}});
  links.forEach(function(a){var s=document.getElementById(a.dataset.sec); a.style.display=s.style.display;});
  document.getElementById('empty').style.display=shown?'none':'block';});
// open / close all
document.addEventListener('click',function(e){var o=e.target.dataset.open,c=e.target.dataset.close;
  if(o||c){[].forEach.call(document.querySelectorAll('#'+(o||c)+' details.qa'),function(d){d.open=!!o;});}});
// active link
var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){links.forEach(function(a){a.classList.toggle('on',a.dataset.sec===en.target.id);});}});},{rootMargin:'-70px 0px -70% 0px'});
secs.forEach(function(s){io.observe(s);});
// MCQ
var box=document.getElementById('mcq'), right=0, done=0;
function score(){document.getElementById('mcqScore').textContent='Score: '+right+' / '+MCQ.length+(done===MCQ.length?(right>=12?'  — great, you\'re ready!':right>=8?'  — good, revise the ones you missed.':'  — read the notes again and retry.'):'');}
function buildMcq(){box.innerHTML='';right=0;done=0;
  MCQ.forEach(function(m,i){var d=document.createElement('div');d.className='mq';
    var p=document.createElement('p');p.textContent=(i+1)+'. '+m[0];d.appendChild(p);
    var o=document.createElement('div');o.className='opts';
    m[1].forEach(function(t,j){var b=document.createElement('button');b.textContent=t;
      b.onclick=function(){[].forEach.call(o.children,function(x){x.disabled=true;});
        o.children[m[2]].classList.add('right'); if(j!==m[2])b.classList.add('wrong'); else right++; done++;
        var w=document.createElement('p');w.className='why';w.textContent=(j===m[2]?'Correct. ':'Not quite. ')+m[3];d.appendChild(w);score();};
      o.appendChild(b);});
    d.appendChild(o);box.appendChild(d);});score();}
buildMcq();document.getElementById('mcqReset').onclick=buildMcq;
// flashcards
var fi=0, order=CARDS.map(function(_,i){return i;}), fc=document.getElementById('flash');
function show(){var c=CARDS[order[fi]];fc.classList.remove('flip');document.getElementById('fFront').textContent=c[0];
  document.getElementById('fBack').textContent=c[1];document.getElementById('fCount').textContent=(fi+1)+' / '+CARDS.length;}
function move(n){fi=(fi+n+CARDS.length)%CARDS.length;show();}
fc.onclick=function(){fc.classList.toggle('flip');};
fc.onkeydown=function(e){if(e.key===' '||e.key==='Enter'){e.preventDefault();fc.classList.toggle('flip');}if(e.key==='ArrowRight')move(1);if(e.key==='ArrowLeft')move(-1);};
document.getElementById('fPrev').onclick=function(){move(-1);};document.getElementById('fNext').onclick=function(){move(1);};
document.getElementById('fShuffle').onclick=function(){for(var i=order.length-1;i>0;i--){var j=Math.floor(Math.random()*(i+1));var t=order[i];order[i]=order[j];order[j]=t;}fi=0;show();};
show();
})();
"""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hotel Booking Viva Notes</title>
<meta name="description" content="Viva notes for the Java Hotel Room Booking System: code walkthrough, Java theory, likely questions, MCQs and flashcards.">
<meta name="color-scheme" content="light dark">
<style>{CSS}</style>
</head>
<body>
<header class="topbar">
  <button class="btn" id="menuBtn" aria-label="Open menu">☰</button>
  <div class="brand"><i></i><span>Hotel Booking · Viva Notes</span></div>
  <div class="search"><input id="q" type="search" placeholder="Search notes — e.g. HashMap, GST, static" aria-label="Search the notes"></div>
  <div class="spacer"></div>
  <button class="btn" id="themeBtn" aria-label="Switch light or dark theme">◐ Theme</button>
  <button class="btn" id="printBtn" onclick="window.print()">Print</button>
</header>
<nav class="side" id="side" aria-label="Sections">{''.join(nav)}</nav>
<main>
  <div class="hero"><h1>Hotel Room Booking System — Viva Notes</h1>
  <p>Java Programming · Semester 3 &nbsp;·&nbsp; <b>Manan Kochhar · Atharv Bains · Arshpreet Kaur</b></p></div>
  {body}
  <div class="empty" id="empty">Nothing matches that search.</div>
</main>
<script>var MCQ={json.dumps(MCQ)};var CARDS={json.dumps(CARDS)};</script>
<script>{JS}</script>
</body>
</html>
"""
with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(page)
print("saved", os.path.abspath(OUT), len(page) // 1024, "KB,", len(SECTIONS), "sections")
