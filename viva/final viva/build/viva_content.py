"""
The words of the final viva, in one place. build_deck.py puts them in the speaker notes and
make_script.py builds the speaker script from them, so the two can never disagree.

The deck follows the teacher's brief layer by layer, the way the Synora decks followed the course units:
every content slide carries a "NN · TOPIC" label naming the part of the brief it covers.

Same team, same order and same topics as the first viva:
  Atharv    - opening and the project                    (slides 1-5)
  Arshpreet - frontend, servlets and Core Java           (slides 6-11)
  Manan     - database, JDBC, the rules and closing      (slides 12-19)
"""

TEAM = ["Atharv Bains", "Arshpreet Kaur", "Manan Kochhar"]

SECTIONS = [
    ("Atharv", "Opening and the project", (1, 5)),
    ("Arshpreet", "Frontend, servlets and Core Java", (6, 11)),
    ("Manan", "Database, JDBC, the rules and closing", (12, 19)),
]

# (slide number, speaker, slide title, what they say)
SLIDES = [
    (1, "Atharv", "Title",
     "Good morning, everyone. We're Atharv, Arshpreet and Manan, and this is Sagewood: a hotel room booking "
     "website built with HTML and CSS, Core Java, JDBC and MySQL."),
    (2, "Atharv", "The problem",
     "Small hotels still take bookings on a register and a phone. That causes double bookings, wrong GST on bills, "
     "guests who can't see which rooms are free, and no record of past stays."),
    (3, "Atharv", "The brief's features",
     "The brief lists eight features, and Sagewood has all eight: registration and login, the room list, search by "
     "category, availability, booking and cancelling, check-in and check-out, the bill, and booking history. Each "
     "one has its own page."),
    (4, "Atharv", "From evaluation 1 to final",
     "In the first evaluation this was a terminal program that saved to a text file. We kept its rules: the room "
     "types, the clash check, our exception and the bill. The menu became web pages, and the text file became a "
     "MySQL database."),
    (5, "Atharv", "Tech stack",
     "We followed the brief's four layers: HTML and CSS pages, Core Java for the logic, JDBC for the connection and "
     "MySQL for the data. Java Servlets on Tomcat handle the browser's requests, with no framework, as the brief suggests."),
    (6, "Arshpreet", "Frontend: HTML and CSS",
     "The brief asks for forms, a dashboard, tables, buttons and navigation, and here they are. The forms check their "
     "fields in the browser with required and pattern, and the server checks them again. All the styling is one "
     "stylesheet using Flexbox, Grid and media queries."),
    (7, "Arshpreet", "Design on every screen",
     "We kept the design calm: a sage and ivory palette, Figtree for text and Instrument Serif for headings. "
     "Every page works on a phone. One small optional script adds the date calendar and the animations; the site "
     "still works without it."),
    (8, "Arshpreet", "Servlets and JSP",
     "Here is how a page is made. The browser asks for /rooms. AuthFilter checks the login, RoomsServlet reads the "
     "dates, asks the DAO for rooms and hands them to a JSP page, which loops over them with c:forEach and sends HTML back."),
    (9, "Arshpreet", "Classes and packages",
     "Our thirty-three classes sit in five packages. Model has plain objects like Room and Booking. DAO holds every "
     "SQL query. Service holds the hotel's rules. Web has one servlet per page, and util checks input and hashes passwords."),
    (10, "Arshpreet", "OOP in our code",
     "We use the OOP ideas we studied. Fields are private with getters. Every servlet extends our BaseServlet, which "
     "extends HttpServlet. AuthFilter implements the Filter interface. Room types and booking statuses are enums, and "
     "BookingException is our own checked exception."),
    (11, "Arshpreet", "Collections and validation",
     "For data structures we use lists, sets and maps. The rooms page puts free rooms first with a Comparator, and "
     "the home page groups rooms by type with a stream into an EnumMap. Names, phone numbers, emails and ID proofs are checked with regular expressions."),
    (12, "Manan", "The database",
     "MySQL has three tables: users, rooms and bookings. Bookings links to the other two with foreign keys. CHECK "
     "constraints stop a check-out before check-in, and we copy the price into each booking so old bills never change."),
    (13, "Manan", "JDBC and CRUD",
     "JDBC works in five steps: load the driver, open a connection, prepare the SQL with question marks, run it, and "
     "turn each row of the ResultSet into a Java object. We use all four CRUD operations, always with PreparedStatement."),
    (14, "Manan", "One booking, step by step",
     "Here is one booking. BookingService checks the dates, starts a transaction, locks the room's row, looks for any "
     "clash, inserts the booking and commits. If anything clashes, it rolls back and the guest sees a clear message."),
    (15, "Manan", "No double bookings",
     "The key rule: two stays clash when each one starts before the other ends, so a guest can arrive on the day "
     "another leaves. We tested eight people booking the same room at the same moment, and exactly one booking was saved."),
    (16, "Manan", "The bill and safety",
     "The bill is nights times price, plus GST: five percent up to seventy-five hundred rupees a night, eighteen percent "
     "above. Two nights in the suite is twenty-one thousand two hundred and forty. Passwords are stored as salted "
     "hashes, never as typed."),
    (17, "Manan", "Testing and the live demo",
     "We tested everything. Fifty-five end-to-end tests against the real database pass, and so do twenty-three JUnit "
     "tests. In the demo we book a room, show the new row in MySQL Workbench, then check the guest in and out."),
    (18, "Manan", "The whole brief, covered",
     "To sum up: every item in the brief's four layers is in Sagewood. On top of it we added a front desk login, "
     "changing dates, row locking, password hashing, room management and automated tests."),
    (19, "Manan", "Thank you",
     "Thank you for listening. We're happy to take questions or show the live demo."),
]

HANDOFFS = {
    5: "Now Arshpreet will show the pages and the Java behind them.",
    11: "Now Manan will explain the database, JDBC and the rules.",
}

# the live demo, in order (used by the script and the demo guide)
DEMO = [
    ("Start MySQL and the website", "./mvnw package cargo:run, then open http://localhost:8081/hotel"),
    ("Show the home page and Rooms", "Pick dates two weeks ahead, filter to Suite, open room 401"),
    ("Book as a guest", "Log in as atharv@example.com, book 401 for 2 nights: bill shows Rs. 21,240 with 18% GST"),
    ("Try to double-book", "Open 401 for overlapping dates: it shows as booked, and /book refuses it"),
    ("Show the row in MySQL Workbench", "Run query 4 in database/04_viva_queries.sql: the new booking is there"),
    ("Front desk", "Log in as frontdesk@sagewood.test: check in Arshpreet (room 102), check out Riya (room 201)"),
    ("Show the change in Workbench", "Re-run the query: statuses and checked_in_at / checked_out_at times changed"),
    ("JDBC on its own (if asked)", "./mvnw -q compile exec:java runs JdbcCheck: server, row counts and a JOIN"),
]
