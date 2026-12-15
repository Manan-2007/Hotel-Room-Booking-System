"""
The words of the final viva, in one place. build_deck.py puts them in the speaker notes and
make_script.py builds the speaker script from them, so the two can never disagree.

Same team, same order and same topics as the first viva:
  Atharv    - opening and the project      (slides 1-4)
  Arshpreet - design and OOP               (slides 5-8)
  Manan     - data, rules and closing      (slides 9-14)
"""

TEAM = ["Atharv Bains", "Arshpreet Kaur", "Manan Kochhar"]

SECTIONS = [
    ("Atharv", "Opening and the project", (1, 4)),
    ("Arshpreet", "Design and OOP", (5, 8)),
    ("Manan", "Data, rules and closing", (9, 14)),
]

# (slide number, speaker, slide title, what they say)
SLIDES = [
    (1, "Atharv", "Title",
     "Good morning, everyone. We're Atharv, Arshpreet and Manan, and this is Sagewood: a hotel room booking "
     "website built with Java Servlets, JDBC and MySQL."),
    (2, "Atharv", "The problem",
     "Small hotels still take bookings on a register and a phone. That causes double bookings, wrong GST on bills, "
     "guests who can't see which rooms are free, and no record of past stays."),
    (3, "Atharv", "Our solution",
     "Sagewood fixes all four. Guests browse rooms, check availability for their dates, book, change the dates or "
     "cancel, and see the bill. The front desk checks guests in and out, manages rooms and sees revenue on one dashboard."),
    (4, "Atharv", "Stack and architecture",
     "The stack is what the course asked for: HTML and CSS pages, Java Servlets on Tomcat, JDBC and MySQL, with no "
     "framework. A request passes a login filter, reaches a servlet, the servlet uses our service and DAO classes, "
     "and a JSP page sends the HTML back."),
    (5, "Arshpreet", "How the classes work together",
     "Our code is in five packages. Model has plain objects like Room and Booking. DAO holds every SQL query. "
     "Service holds the hotel's rules. Web has one servlet per page, and util checks input and hashes passwords."),
    (6, "Arshpreet", "One booking, step by step",
     "Here is one booking. BookServlet calls BookingService.book. It checks the dates, starts a transaction, locks "
     "the room's row, looks for any clash, inserts the booking and commits. If anything clashes, it rolls back and "
     "the guest sees a clear message."),
    (7, "Arshpreet", "OOP in our code",
     "We use the OOP ideas we studied. Fields are private with getters. Every servlet extends our BaseServlet, which "
     "extends HttpServlet. AuthFilter implements the Filter interface. Room types and booking statuses are enums, and "
     "BookingException is our own checked exception."),
    (8, "Arshpreet", "The redesign",
     "For the final evaluation we redesigned every page. The colours come from a calm sage and ivory palette, with "
     "Inter for text. There are real room photos, pill buttons and a booking card that shows the full price before "
     "you book, and every page works on a phone."),
    (9, "Manan", "The database",
     "MySQL has three tables: users, rooms and bookings. Bookings links to the other two with foreign keys. CHECK "
     "constraints stop a check-out before check-in, and we copy the price into each booking so old bills never change."),
    (10, "Manan", "JDBC and CRUD",
     "JDBC works in five steps: load the driver, open a connection, prepare the SQL with question marks, run it, and "
     "turn each row of the ResultSet into a Java object. We use all four CRUD operations, always with PreparedStatement."),
    (11, "Manan", "No double bookings",
     "The key rule: two stays clash when each one starts before the other ends, so a guest can arrive on the day "
     "another leaves. We tested eight people booking the same room at the same moment, and exactly one booking was saved."),
    (12, "Manan", "The bill and safety",
     "The bill is nights times price, plus GST: five percent up to seventy-five hundred rupees a night, eighteen percent "
     "above. Two nights in the suite is twenty-one thousand two hundred and forty. Passwords are stored as salted "
     "hashes, never as typed."),
    (13, "Manan", "Testing and the live demo",
     "We tested everything. Fifty-five end-to-end tests against the real database pass, and so do twenty-three JUnit "
     "tests. In the demo we book a room, show the new row in MySQL Workbench, then check the guest in and out."),
    (14, "Manan", "Thank you",
     "Sagewood brings together the whole syllabus: OOP, collections, streams, exceptions, JDBC with transactions, "
     "servlets and testing. Thank you. We're happy to take questions or show the live demo."),
]

HANDOFFS = {
    4: "Now Arshpreet will show how the classes work together.",
    8: "Now Manan will explain the database, JDBC and the rules.",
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
