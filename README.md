<div align="center">

```text
##################################################################
#                                                                #
#                     S  A  G  E  W  O  O  D                     #
#          Hotel Room Booking System  |  Java Web Project        #
#                                                                #
##################################################################
```

**A ten-room hill retreat that guests book online and the front desk runs from one dashboard.**

![Java](https://img.shields.io/badge/Java-17%2B-6B7F6E?style=flat-square&logo=openjdk&logoColor=white)
![Servlets](https://img.shields.io/badge/Servlets%20%2B%20JSP-Tomcat%2010.1-26302A?style=flat-square&logo=apachetomcat&logoColor=white)
![JDBC](https://img.shields.io/badge/JDBC-PreparedStatement-A7B8A7?style=flat-square)
![MySQL](https://img.shields.io/badge/MySQL-8%2B-C9BDAF?style=flat-square&logo=mysql&logoColor=white)
![Tests](https://img.shields.io/badge/tests-55%20end--to--end%20%2B%2023%20JUnit-5E7261?style=flat-square)

[Quick start](#-quick-start) ·
[Screens](#-screens) ·
[Features](#-features) ·
[How it works](#-how-it-works) ·
[Database](#-database) ·
[Testing](#-testing) ·
[Java concepts](#-java-concepts-used)

</div>

---

## ⚡ Quick start

You need **JDK 17 or newer** and **MySQL 8 or newer**. Maven and Tomcat are downloaded for you.

**1. Create the database.** In MySQL Workbench open and run these files in order, or use the command line:

```bash
mysql -u root -p < database/01_create_database.sql
```
```bash
mysql -u root -p < database/02_sample_data.sql
```

`01` makes the `hotel_booking` database and its 3 tables; `02` adds the 10 rooms, demo accounts and demo bookings
(dated from today). Running both again resets the demo.

**2. Give the website a MySQL login.** Pick a password, put it in `database/03_create_app_user.sql` (where it says
`choose-a-password`) and run that file as root. Then copy the settings file and put the same password in it:

```bash
cp src/main/resources/db.properties.example src/main/resources/db.properties
```

`db.properties` is in `.gitignore`, so your password never goes into git. (You can also put `root` and its password there.)

**3. Start the website.** The start script builds it, starts Tomcat and opens your browser when it's ready:

```bash
./start.sh
```

On Windows, double-click **`start.bat`**. Stop it with Ctrl+C. (Without the script: `./mvnw package cargo:run`, then open
**http://localhost:8081/hotel**.)

### Two interfaces

| | Who | Log in at | What they can do |
|---|---|---|---|
| **Guest website** | Customers | `/hotel/login` | Browse and search rooms, book, change dates, cancel, see their own bills |
| **Front desk** | Hotel staff (ADMIN) | `/hotel/admin/login` | See **all** bookings, check guests in and out, manage rooms, revenue |

Each login only accepts its own kind of account, and front desk pages send you to the front desk login.

### Demo accounts

These exist only in the local demo data from `02_sample_data.sql`.

| Who | Email | Password |
|---|---|---|
| Front desk (log in at `/hotel/admin/login`) | `frontdesk@sagewood.test` | `Sagewood@123` |
| Guests (log in at `/hotel/login`) | `manan@example.com`, `arshpreet@example.com`, `atharv@example.com`, `riya@example.com` | `Guest@123` |

### MySQL Workbench

| Field | Value |
|---|---|
| Hostname / port | `127.0.0.1` / `3306` |
| Username | `hotel_app` (password from your `db.properties`) or `root` |
| Default schema | `hotel_booking` |
| Files | `database/01_create_database.sql` … `04_viva_queries.sql` |

`database/04_viva_queries.sql` has 12 numbered queries, each matching a Java method: the JOIN behind every bill, free
rooms for two dates, revenue by room type, and a booking transaction that ends in `ROLLBACK`.

### Running it from an IDE

| IDE | How |
|---|---|
| **IntelliJ IDEA** | Open the folder (it's a Maven project). In the Maven panel, run *Execute Maven Goal* → `package cargo:run` |
| **Eclipse** (Enterprise Java) | *File → Import → Existing Maven Projects*, then *Run As → Run on Server* → Tomcat 10.1 |
| **VS Code** | With the *Extension Pack for Java*, run `./mvnw package cargo:run` in the terminal |

Already have Tomcat 10.1+? `./mvnw package` builds `target/hotel.war`; copy it into Tomcat's `webapps` folder.

---

## 🖥 Screens

| Home | Rooms for your dates |
|---|---|
| ![Home](docs/screenshots/home.jpg) | ![Rooms](docs/screenshots/rooms.jpg) |
| **A room, with the bill before you book** | **A booking and its bill** |
| ![Room](docs/screenshots/room.jpg) | ![Booking](docs/screenshots/booking.jpg) |
| **Front desk dashboard** | **All bookings: search, filter, check in and out** |
| ![Front desk](docs/screenshots/front-desk.jpg) | ![Bookings](docs/screenshots/front-desk-bookings.jpg) |

Every page also works on a phone and a tablet. Colours: Sage `#6B7F6E`, Moss `#A7B8A7`, Mist `#D9E1D9`,
Ivory `#F4EFE8`, Sand `#C9BDAF`, defined once as CSS variables in `css/style.css`. Type: Instrument Serif for
headlines, Figtree for text.

The look and feel is front end only. One small optional script, `js/app.js`, adds a two-month date range calendar,
a guests stepper, a first-visit loader, scroll reveals, counting numbers and toast messages. It sends the same form
fields as before, so the servlets don't change, and with JavaScript switched off every page still works with plain
HTML5 date boxes. Motion turns off for anyone whose system asks for reduced motion.

---

## ✨ Features

| Feature | What it does | Page | Code |
|---|---|---|---|
| **Registration and login** | Every field checked; passwords stored as salted PBKDF2 hashes; a separate front desk login | `/register`, `/login`, `/admin/login` | `RegisterServlet`, `LoginServlet`, `PasswordUtil`, `Validator` |
| **Available rooms** | Room types with photos and prices, free rooms tonight | `/` | `HomeServlet` |
| **Search by category** | Single, Double, Deluxe or Suite | `/rooms?type=DELUXE` | `RoomDAO.findByType` |
| **Check availability** | Free rooms first for any dates, each with the full price | `/rooms`, `/room?no=301` | `BookingService.takenRooms`, `Booking.overlaps` |
| **Book a room** | Pick guests, see the bill, confirm, get a booking ID | `/room` → `/book` | `BookingService.book` (a transaction) |
| **Change dates** | Same room and price; the new nights are checked first | `/booking/edit?id=…` | `BookingService.changeStay` |
| **Cancel** | Free until the day before check-in; the room is free again at once | `/booking?id=…` | `BookingService.cancel` |
| **Check-in and check-out** | Today's arrivals and staying guests, one click each | `/admin`, `/admin/bookings` | `FrontDeskServlet` |
| **Booking charges** | Nights × price + GST (5% or 18%) | `/room`, `/booking` | `Booking.getSubtotal / getGst / getTotal` |
| **Booking history** | Guests see their own; the front desk searches all | `/my-bookings`, `/admin/bookings` | `BookingDAO.findByUser`, `search` |
| **Room management** | Add, edit and delete rooms (full CRUD) | `/admin/rooms` | `RoomFormServlet`, `RoomDAO` |
| **Reports** | Room board, booked and paid revenue, revenue by type | `/admin` | `AdminServlet`, `Report` |

### The rules

- **No double bookings.** Two stays clash when each one starts before the other one ends, so a guest *can* arrive on
  the day the last one leaves. The check and the save run in one transaction with the room's row locked
  (`SELECT … FOR UPDATE`): 8 simultaneous requests for the same room give exactly 1 booking.
- **Nights** = days from check-in to check-out; the check-out day isn't charged.
- **GST** is 5% when a room costs up to ₹7,500 a night, 18% above.
- **Dates:** not in the past, at most a year ahead, check-out after check-in, at most 30 nights.
- **Change or cancel** until the day before check-in. **Check-in** from the check-in date. **Check-out** marks the bill paid.
- The price is saved with each booking, so changing a room's price never changes an old bill.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> BOOKED : guest books
    BOOKED --> BOOKED : change dates
    BOOKED --> CHECKED_IN : front desk
    CHECKED_IN --> CHECKED_OUT : front desk, bill paid
    BOOKED --> CANCELLED : until the day before
```

---

## 🧩 How it works

```mermaid
flowchart LR
    B["Browser<br/><small>HTML + CSS</small>"] -->|"GET / POST"| F["AuthFilter<br/><small>logged in? admin?</small>"]
    F --> S["Servlets<br/><small>one per page</small>"]
    S -->|"forward"| J["JSP views<br/><small>JSTL + EL</small>"]
    J -->|"HTML"| B
    S --> SV["BookingService<br/><small>the rules</small>"]
    SV -. "BookingException" .-> S
    S --> D["DAOs<br/><small>all the SQL</small>"]
    SV --> D
    D -->|"JDBC"| DB[("MySQL<br/>hotel_booking")]
```

Forms use **Post/Redirect/Get**: after a booking the servlet redirects to the bill, so refreshing can't book twice.

```text
BookServlet.doPost()
 └─ BookingService.book(guest, room 302, dates, 2 guests)
     ├─ checkDates(), capacity check          else BookingException
     ├─ con.setAutoCommit(false)               start a transaction
     ├─ bookingDAO.lockRoom()                  SELECT ... FOR UPDATE: others wait
     ├─ bookingDAO.findActiveForRoom()         any overlaps()?  -> rollback + BookingException
     ├─ bookingDAO.insert()                    INSERT, MySQL returns the ID
     └─ con.commit()
 └─ redirect to /booking?id=…                  the bill
```

---

## 🗄 Database

```mermaid
erDiagram
    users ||--o{ bookings : makes
    rooms ||--o{ bookings : "is booked in"
    users {
        int user_id PK
        varchar email UK
        varchar password_hash
        enum role "CUSTOMER or ADMIN"
    }
    rooms {
        int room_number PK
        enum category "SINGLE DOUBLE DELUXE SUITE"
        decimal price_per_night
        int capacity
        varchar photo
    }
    bookings {
        int booking_id PK "from 1001"
        int user_id FK
        int room_number FK
        date check_in
        date check_out
        decimal price_per_night "price when booked"
        decimal total_amount "rent + GST"
        enum status "BOOKED CHECKED_IN CHECKED_OUT CANCELLED"
    }
```

Constraints: primary and foreign keys, `UNIQUE` email, `CHECK (check_out > check_in)`, `CHECK (guests >= 1)`,
ENUMs, and an index on `(room_number, check_in, check_out)` for the clash check.

To check JDBC on its own, without the website: `./mvnw -q compile exec:java` runs `JdbcCheck`, which prints the MySQL
version, the row count of each table and the confirmed bookings (a JOIN with a `PreparedStatement`).

---

## 📁 Project structure

```text
Hotel-Room-Booking-System/
├── start.sh, start.bat          build, start and open the browser (Mac/Linux, Windows)
├── pom.xml                       Maven: dependencies, JUnit, Tomcat runner (cargo, port 8081)
├── database/                     01 create, 02 sample data, 03 app user, 04 viva queries
├── src/main/java/com/hotel/
│   ├── model/                    Room, RoomType, User, Booking, BookingStatus
│   ├── dao/                      DBConnection, UserDAO, RoomDAO, BookingDAO   (all the SQL)
│   ├── service/                  BookingService (rules), Report (streams), BookingException
│   ├── util/                     Validator (regex), PasswordUtil (PBKDF2)
│   ├── web/                      BaseServlet, AuthFilter and 16 servlets, one per page or action
│   └── tools/JdbcCheck.java      JDBC on its own (mvnw compile exec:java)
├── src/main/resources/           db.properties.example (copy to db.properties)
├── src/main/webapp/
│   ├── css/style.css             the design system: palette tokens, components, layouts, motion
│   ├── js/app.js                 optional: date range calendar, guests stepper, animations
│   ├── images/                   room and hotel photos (see images/CREDITS.md), icons.svg
│   └── WEB-INF/views/            14 JSP pages + shared header, footer, sidebar
├── src/test/java/                JUnit: BookingTest, BookingServiceTest, ValidatorTest
├── tests/functional_tests.py     55 end-to-end tests against the running site and MySQL
├── tests/link_crawl.py           follows every link and file as visitor, guest and front desk
├── docs/screenshots/             the pictures in this README
└── viva/                         presentation material
```

---

## ✅ Testing

| What | How to run | Result |
|---|---|---|
| Unit tests (JUnit 5): bill, GST, overlap rule, dates, validation, hashing | `./mvnw test` | 23 / 23 pass |
| End-to-end: real HTTP requests, then the rows in MySQL are checked | `python3 tests/functional_tests.py` | 55 / 55 pass |
| Every link, image and stylesheet, as visitor, guest and front desk | crawler | 0 broken |

The end-to-end report with expected and actual results for every case is in `tests/TEST_REPORT.md`.

---

## ☕ Java concepts used

| Concept | Where |
|---|---|
| Classes, objects, encapsulation | `model/*` (private fields, getters, the bill inside `Booking`) |
| Inheritance, abstract class | `BaseServlet extends HttpServlet`, 16 servlets extend `BaseServlet`; `BookingException extends Exception` |
| Interfaces | `AuthFilter implements Filter` |
| Enums with fields and methods, nested classes | `RoomType`, `BookingStatus.holdsRoom()`, `User.Role`, `Room.Amenity`, `Report.TypeRow` |
| Custom checked exception, multi-catch, try-with-resources | `BookingService`, servlets, every DAO method |
| Collections and generics | `ArrayList`, `HashMap`, `HashSet`, `TreeMap`, `EnumMap`, `LinkedHashMap`, `LinkedHashSet` |
| Comparator, method references, lambdas, streams, Collectors | `RoomsServlet`, `AdminServlet`, `Report`, `HomeServlet`, `MyBookingsServlet` |
| Varargs | `RoomType(…, String... photos)`, `BookingDAO.query(String, int...)` |
| Date API | `LocalDate`, `LocalDateTime`, `ChronoUnit`, `DateTimeFormatter` |
| Regex | `Validator` |
| **JDBC**: Connection, PreparedStatement, ResultSet, generated keys, full CRUD | `dao/*` |
| **Transactions**: `setAutoCommit(false)`, `commit()`, `rollback()`, `SELECT … FOR UPDATE` | `BookingService.book()`, `changeStay()` |
| Multithreading | Tomcat runs each request on its own thread; tested with 8 simultaneous bookings |
| File I/O | `DBConnection` loads `db.properties` with an `InputStream` |
| Servlets, sessions, filters, JSP, JSTL, EL | `web/*`, `WEB-INF/views/*` |
| Security | PBKDF2 + salt, PreparedStatement, `<c:out>` escaping, login filter, no secrets in git |
| JUnit 5 | `src/test/java` |

---

## 🛠 If something goes wrong

| You see | Fix |
|---|---|
| `Database settings are missing` | Copy `db.properties.example` to `db.properties` and fill it in |
| `Access denied for user 'hotel_app'` | The password in `db.properties` must match the one in `03_create_app_user.sql` |
| `Communications link failure` | MySQL isn't running. Start it, then reload |
| `Public Key Retrieval is not allowed` | Add `?allowPublicKeyRetrieval=true` to the end of `db.url` |
| Port 8081 already in use | Stop the other server, or change `cargo.servlet.port` in `pom.xml` |
| Old styling after editing `style.css` | Raise the `?v=` number on the stylesheet link in `WEB-INF/views/common/head.jspf` |

---

<div align="center">

```text
##################################################################
#     Thank you for staying at Sagewood. See you next time!      #
##################################################################
```

</div>
