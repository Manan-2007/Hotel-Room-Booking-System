<div align="center">

```text
##################################################################
#                                                                #
#       H O T E L   R O O M   B O O K I N G   S Y S T E M        #
#        Java Project  |  Manan  -  Atharv  -  Arshpreet         #
#                                                                #
##################################################################
```

**A hotel booking website: guests find a free room, book it and see the bill with GST.
The front desk checks them in and out.**

![Java](https://img.shields.io/badge/Java-17%2B-b07219?style=flat-square&logo=openjdk&logoColor=white)
![Servlets](https://img.shields.io/badge/Servlets%20%2B%20JSP-Tomcat%2010.1-22252B?style=flat-square&logo=apachetomcat&logoColor=white)
![JDBC](https://img.shields.io/badge/JDBC-PreparedStatement-35605E?style=flat-square)
![MySQL](https://img.shields.io/badge/MySQL-8%2B-A57F45?style=flat-square&logo=mysql&logoColor=white)

[Quick start](#-quick-start) ·
[Screens](#-screens) ·
[Features](#-features) ·
[How it works](#-how-it-works) ·
[Database](#-database) ·
[Java concepts](#-java-concepts-used)

</div>

---

## ⚡ Quick start

You need **JDK 17 or newer** and **MySQL 8 or newer**. Maven and Tomcat are downloaded for you.

**1. Create the database** (asks for your MySQL root password):

```bash
mysql -u root -p < database/hotel_booking.sql
```

This makes the `hotel_booking` database with its tables, the 10 rooms, some demo bookings and a MySQL
user called `hotel_app` that the website logs in with. Run it again any time to reset the demo data.

**2. Start the website:**

```bash
./mvnw package cargo:run
```

On Windows use `mvnw.cmd package cargo:run`. The first run downloads Maven and Tomcat, so it takes a minute.
When you see `Press Ctrl-C to stop the container...`, open **http://localhost:8080/hotel**.

**3. Log in with a demo account**, or create your own from the menu bar:

| Who | Email | Password |
|---|---|---|
| Front desk (admin) | `admin@example.com` | `admin123` |
| Guest | `manan@example.com`, `arshpreet@example.com`, `atharv@example.com`, `riya@example.com` | `guest123` |

### Running it from an IDE

| IDE | How |
|---|---|
| **IntelliJ IDEA** | Open the folder (it's a Maven project). In the Maven panel, run *Execute Maven Goal* → `package cargo:run` |
| **Eclipse** (Enterprise Java) | *File → Import → Existing Maven Projects*, then right-click the project → *Run As → Run on Server* → Tomcat 10.1 |
| **VS Code** | Install the *Extension Pack for Java*, then run `./mvnw package cargo:run` in the terminal |

Already have Tomcat 10.1 or newer? `./mvnw package` builds `target/hotel.war`. Copy it into Tomcat's `webapps` folder.

---

## 🖥 Screens

| Home: tonight's key rack | Rooms: search by type and dates |
|---|---|
| ![Home page](docs/screenshots/home.jpg) | ![Rooms page](docs/screenshots/rooms.jpg) |
| **Front desk: check-in, check-out, revenue** | **A booking and its bill** |
| ![Front desk](docs/screenshots/front-desk.jpg) | ![Bill](docs/screenshots/bill.jpg) |

The home page shows the hotel's **key rack** for tonight: a key on its hook means the room is free, an
empty hook means it's taken. Click any key to open that room.

---

## ✨ Features

Every feature from the project brief, and where it lives:

| Feature | What it does | Page | Code |
|---|---|---|---|
| **Registration and login** | Name, email, mobile, ID proof and password, each checked. Passwords are stored as salted PBKDF2 hashes | `/register`, `/login` | `RegisterServlet`, `LoginServlet`, `PasswordUtil`, `Validator` |
| **Available rooms** | All 10 rooms with tonight's state, and the rates table | `/` | `HomeServlet` |
| **Search by category** | Single, Double, Deluxe or Suite (or any type) | `/rooms?type=DELUXE` | `RoomsServlet`, `RoomDAO.findByType` |
| **Check availability** | Pick dates; free rooms are listed first, each with the full price | `/rooms`, `/room?no=301` | `BookingService.takenRooms`, `Booking.overlaps` |
| **Book a room** | Choose guests, confirm, get a booking ID and the bill | `/room` → `/book` | `BookServlet`, `BookingService.book` (a JDBC transaction) |
| **Cancel a booking** | Free until the day before check-in; the room is free again at once | `/booking?id=…` | `CancelServlet`, `BookingService.cancel` |
| **Check-in and check-out** | Front desk lists today's arrivals and staying guests, with one-click buttons | `/admin` | `AdminServlet`, `FrontDeskServlet` |
| **Booking charges** | Nights × price + GST (5% or 18%), shown before booking and on the bill | `/room`, `/booking` | `Booking.getSubtotal / getGst / getTotal` |
| **Booking history** | Guests see their own bookings; the front desk sees all, filtered by status | `/my-bookings`, `/admin` | `MyBookingsServlet`, `BookingDAO.findByUser` |
| **Reports** | Revenue booked and paid, rooms in use tonight, revenue by room type | `/admin` | `Report` (streams) |

**Also:** pages that need a login send you to the login page and bring you back afterwards, guests can only
see their own bookings, every message says what went wrong and how to fix it, and it works on a phone.

### The rooms

| Rooms | Type | Sleeps | Price / night | GST |
|---|---|---:|---:|---:|
| 101 – 103 | Single | 1 | ₹1,500 | 5% |
| 201 – 204 | Double | 2–3 | ₹2,500 | 5% |
| 301 – 302 | Deluxe | 3 | ₹4,000 | 5% |
| 401 | Suite | 4 | ₹9,000 | 18% |

### The rules

- **No double bookings.** Two stays clash when each one starts before the other one ends, so a new guest
  *can* arrive on the day the last one leaves. The check and the save happen in one transaction with the room
  locked, so two people pressing *Book* at the same moment can't both get it.
- **Nights** = days from check-in to check-out. The check-out day is not charged.
- **GST** is 5% when a room costs up to ₹7,500 a night, and 18% above that.
- **Dates:** check-in can't be in the past or more than a year ahead, check-out must be after check-in,
  and one booking can be at most 30 nights.
- **Cancelling** is allowed until the day before check-in. A cancelled booking stays in the history.
- **Check-in** is allowed from the check-in date. **Check-out** marks the bill as paid and frees the room.
- The price is saved with each booking, so changing a room's price later doesn't change old bills.

A booking moves through these states:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> BOOKED : guest books
    BOOKED --> CHECKED_IN : front desk, from the check-in date
    CHECKED_IN --> CHECKED_OUT : front desk, bill paid
    BOOKED --> CANCELLED : guest, until the day before
```

---

## 🧩 How it works

```mermaid
flowchart LR
    B["Browser<br/><small>HTML + CSS</small>"] -->|"GET / POST"| F["AuthFilter<br/><small>logged in?</small>"]
    F --> S["Servlets<br/><small>one per page</small>"]
    S -->|"forward"| J["JSP views<br/><small>WEB-INF/views</small>"]
    J -->|"HTML"| B
    S --> SV["BookingService<br/><small>the rules</small>"]
    SV -. "throws BookingException" .-> S
    S --> D["DAOs<br/><small>SQL only</small>"]
    SV --> D
    D -->|"JDBC<br/>PreparedStatement"| DB[("MySQL<br/>hotel_booking")]
```

1. The browser sends a request, e.g. `GET /rooms?checkIn=2026-12-10&checkOut=2026-12-12&type=DELUXE`.
2. `AuthFilter` runs first for private pages. Not logged in? It redirects to `/login`.
3. The servlet reads the parameters and asks `BookingService` or a DAO for data.
4. The DAO runs SQL through JDBC and turns each row of the `ResultSet` into a Java object.
5. The servlet puts the objects on the request and forwards to a JSP, which writes the HTML.

Forms use **Post/Redirect/Get**: after booking, the servlet redirects to the bill, so refreshing the page
can't book the room twice.

### Booking a room, step by step

```text
BookServlet.doPost()
 └─ BookingService.book(guest, room 302, 12 Dec, 14 Dec, 2 guests)
     ├─ checkDates()                     not in the past, max 30 nights...    else BookingException
     ├─ roomDAO.findByNumber(302)        does the room exist, enough beds?    else BookingException
     ├─ con.setAutoCommit(false)         start a transaction
     ├─ bookingDAO.lockRoom()            SELECT ... FOR UPDATE: others wait here
     ├─ bookingDAO.findActiveForRoom()   any clash?  Booking.overlaps()       else rollback + BookingException
     ├─ bookingDAO.insert()              INSERT INTO bookings ...             MySQL gives back the ID
     └─ con.commit()                     saved, lock released
 └─ redirect to /booking?id=1008         the bill
```

---

## 🗄 Database

Three tables. `database/hotel_booking.sql` creates them and fills in the demo data.

```mermaid
erDiagram
    users ||--o{ bookings : makes
    rooms ||--o{ bookings : "is booked in"
    users {
        int user_id PK
        varchar full_name
        varchar email UK
        char phone
        varchar id_proof
        varchar password_hash
        enum role "CUSTOMER or ADMIN"
    }
    rooms {
        int room_number PK
        enum category "SINGLE DOUBLE DELUXE SUITE"
        decimal price_per_night
        int capacity
        varchar bed_type
        int size_sqft
        varchar view_type
        varchar amenities
    }
    bookings {
        int booking_id PK "starts at 1001"
        int user_id FK
        int room_number FK
        date check_in
        date check_out
        int guests
        decimal price_per_night "price when booked"
        decimal total_amount "rent + GST"
        enum status "BOOKED CHECKED_IN CHECKED_OUT CANCELLED"
        datetime booked_at
        datetime checked_in_at
        datetime checked_out_at
        datetime cancelled_at
    }
```

The demo bookings are dated from the day you run the script, so there is always a guest arriving today,
one leaving today, one staying, one coming up, one cancelled and two past stays.

The website connects with the settings in [`src/main/resources/db.properties`](src/main/resources/db.properties).
To use your own MySQL user instead of `hotel_app`, change `db.user` and `db.password` there.

---

## 📁 Project structure

```text
Hotel-Room-Booking-System/
├── pom.xml                         Maven: dependencies + the Tomcat runner (cargo)
├── mvnw, mvnw.cmd                  Maven wrapper: no need to install Maven
├── database/
│   └── hotel_booking.sql           tables, rooms, demo users and bookings, the app's MySQL user
├── src/main/java/com/hotel/
│   ├── model/                      plain Java objects, one per table
│   │   ├── Room.java               number, type, price, beds, size, view, amenities
│   │   ├── RoomType.java           enum: SINGLE, DOUBLE, DELUXE, SUITE
│   │   ├── User.java               guest or front desk; ID masking
│   │   ├── Booking.java            dates, nights, GST, total, overlap and status rules
│   │   └── BookingStatus.java      enum: BOOKED, CHECKED_IN, CHECKED_OUT, CANCELLED
│   ├── dao/                        all the SQL (JDBC)
│   │   ├── DBConnection.java       reads db.properties, opens connections
│   │   ├── UserDAO.java            find by email, register
│   │   ├── RoomDAO.java            all rooms, by type, by number
│   │   └── BookingDAO.java         insert, find, history, lock, change status
│   ├── service/
│   │   ├── BookingService.java     the rules: availability, book, cancel, check-in, check-out
│   │   ├── BookingException.java   our checked exception; its message is shown on the page
│   │   └── Report.java             front desk numbers, with streams
│   ├── util/
│   │   ├── Validator.java          regex checks for every form field
│   │   └── PasswordUtil.java       salted PBKDF2 password hashes
│   └── web/                        servlets: one per page or action
│       ├── BaseServlet.java        shared helpers (every servlet extends it)
│       ├── AuthFilter.java         login check for private pages, admin check for /admin
│       ├── HomeServlet.java        /
│       ├── RoomsServlet.java       /rooms
│       ├── RoomServlet.java        /room
│       ├── LoginServlet.java       /login        RegisterServlet.java   /register
│       ├── LogoutServlet.java      /logout       BookServlet.java       /book
│       ├── BookingServlet.java     /booking      CancelServlet.java     /cancel
│       ├── MyBookingsServlet.java  /my-bookings  AdminServlet.java      /admin
│       └── FrontDeskServlet.java   /admin/check-in, /admin/check-out
├── src/main/resources/
│   └── db.properties               MySQL address, user, password
├── src/main/webapp/
│   ├── css/style.css               the whole look, including the key rack
│   └── WEB-INF/
│       ├── web.xml                 UTF-8, session timeout, error pages
│       └── views/                  JSP pages (HTML + JSTL tags), reachable only through servlets
│           ├── home.jsp  rooms.jsp  room.jsp  booking.jsp  my-bookings.jsp
│           ├── admin.jsp  login.jsp  register.jsp  error.jsp
│           └── common/             header, footer, key rack, bookings table
├── docs/screenshots/               the pictures in this README
└── viva/                           presentation material
```

---

## ☕ Java concepts used

| Concept | Where |
|---|---|
| Classes, objects, constructors, `this` | `Room`, `User`, `Booking` |
| Encapsulation (`private final` + getters) | every model class |
| Inheritance | every servlet `extends BaseServlet extends HttpServlet`; `BookingException extends Exception` |
| Interfaces | `AuthFilter implements Filter` |
| Enums with fields, constructors and methods | `RoomType`, `BookingStatus`, `User.Role` |
| Nested classes | `User.Role`, `Report.TypeRow` |
| `static` methods, blocks and constants | `Validator`, `DBConnection`'s static block, `Booking.GST_LIMIT` |
| Custom checked exception, `throw` / `throws` / `try-catch` / multi-catch | `BookingService`, every servlet |
| **JDBC**: `Connection`, `PreparedStatement`, `ResultSet`, generated keys | `dao/` |
| **JDBC transaction**: `setAutoCommit(false)`, `commit()`, `rollback()`, `SELECT ... FOR UPDATE` | `BookingService.book()` |
| try-with-resources | every DAO method (connections always closed) |
| Collections: `ArrayList`, `HashMap`, `HashSet`, `TreeMap`, `EnumMap`, `LinkedHashMap` | servlets, `BookingService.takenRooms()` |
| `Comparator` chains + method references | `RoomsServlet` (free rooms first), `AdminServlet` |
| Streams, lambdas, `Collectors.groupingBy / partitioningBy / counting` | `Report`, `HomeServlet`, `MyBookingsServlet`, `AdminServlet` |
| Generics | `List<Booking>`, `Map<Integer, List<Room>>` |
| Varargs | `BookingDAO.query(String sql, int... params)` |
| Date API (`LocalDate`, `LocalDateTime`, `ChronoUnit`, `DateTimeFormatter`) | `Booking`, `BookingService` |
| Regex validation | `Validator` |
| Security: hashing (`SecretKeyFactory`, `SecureRandom`), SQL-injection-safe queries, HTML escaping | `PasswordUtil`, DAOs, `<c:out>` in JSPs |
| Servlets: `doGet` / `doPost`, `@WebServlet`, `@WebFilter`, sessions, forward vs redirect | `web/` |
| JSP + JSTL + EL: `<c:forEach>`, `<c:if>`, `<c:choose>`, `<fmt:formatNumber>`, `${...}` | `WEB-INF/views/` |

---

## 🛠 If something goes wrong

| You see | Fix |
|---|---|
| `Access denied for user 'hotel_app'` | Run `database/hotel_booking.sql` again, or put your own MySQL user and password in `db.properties` |
| `Communications link failure` | MySQL isn't running. Start it, then reload the page |
| `Public Key Retrieval is not allowed` | Add `?allowPublicKeyRetrieval=true` to the end of `db.url` in `db.properties` |
| `Address already in use` / port 8080 busy | Stop the other server, or change `cargo.servlet.port` in `pom.xml` |
| Old styling after changing `style.css` | Raise the `?v=` number on the stylesheet link in `WEB-INF/views/common/header.jspf` |

---

<div align="center">

```text
##################################################################
#  Thank you for using the Hotel Room Booking System. Goodbye!   #
##################################################################
```

</div>
