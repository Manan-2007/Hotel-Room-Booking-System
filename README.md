<div align="center">

```text
##################################################################
#                                                                #
#       H O T E L   R O O M   B O O K I N G   S Y S T E M        #
#        Java Project  |  Manan  -  Atharv  -  Arshpreet         #
#                                                                #
##################################################################
```

**Book rooms, print GST bills and track every stay, all from the terminal.**

![Java](https://img.shields.io/badge/Java-11%2B-b07219?style=flat-square&logo=openjdk&logoColor=white)
![Runs in](https://img.shields.io/badge/runs%20in-terminal-22252B?style=flat-square&logo=gnometerminal&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none-35605E?style=flat-square)
![Files](https://img.shields.io/badge/source-10%20.java%20files-A57F45?style=flat-square)

[Quick start](#-quick-start) ·
[What it looks like](#-what-it-looks-like) ·
[Features](#-features) ·
[How it works](#-how-it-works) ·
[Java concepts](#-java-concepts-used) ·
[Viva material](#-viva-material)

</div>

---

## ⚡ Quick start

```bash
git clone https://github.com/Manan-2007/Hotel-Room-Booking-System.git
cd Hotel-Room-Booking-System
javac *.java
java Main
```

That's it. You don't need a database, an IDE or any libraries, just a JDK (Java 11 or newer).
The program creates `bookings.txt` the first time you book a room.

---

## 🖥 What it looks like

### The main menu

```text
   >> Loaded 4 saved booking(s) from bookings.txt

##################################################################
#  MAIN MENU                                today: 2026-11-29    #
##################################################################
#  [1]  View all rooms                                           #
#  [2]  Check room availability                                  #
#  [3]  Book a room                                              #
#  [4]  Cancel a booking                                         #
#  [5]  View a bill                                              #
#  [6]  List all bookings                                        #
#  [7]  Reports                                                  #
#----------------------------------------------------------------#
#  [0]  Exit                                                     #
##################################################################
Enter your choice: 3
```

### Booking a room: 4 guided steps

Each step prints what the program is doing, and wrong input gets a clear message and another try.

```text
[STEP 1/4]  Enter your dates
------------------------------------------------------------------
Check-in  (YYYY-MM-DD): 2026-12-10
Check-out (YYYY-MM-DD): 2026-12-12

[STEP 2/4]  Choose a room
------------------------------------------------------------------
   >> Checking 10 rooms against every booking for clashes...
   >> 10 room(s) free from 2026-12-10 to 2026-12-12
Room number: 401
   [  OK  ] Room 401 (Suite) selected

[STEP 3/4]  Customer details
------------------------------------------------------------------
Full name        : Atharv Bains
Phone (10 digit) : 98765
   [ FAIL ] Enter exactly 10 digits. Try again.
Phone (10 digit) : 9123456789
Email            : atharv@gmail.com
ID proof number  : P1234567

[STEP 4/4]  Confirm and save
------------------------------------------------------------------
Confirm booking of Room 401 (Suite)? (y/n): y
   >> Calling hotel.book() - it checks the dates and the room once more...
   Saving to bookings.txt  [####################] 100%
   [  OK  ] Booking confirmed! Your booking ID is 1001
```

### The bill (GST included, ID proof masked)

```text
##################################################################
#  BILL  -  BOOKING #1001  [UPCOMING]                            #
##################################################################
#  Customer  : Atharv Bains                                      #
#  Phone     : 9123456789                                        #
#  Email     : atharv@gmail.com                                  #
#  ID proof  : XXXX4567                                          #
#----------------------------------------------------------------#
#  Room      : 401 (Suite)                                       #
#  Check-in  : 2026-12-10                                        #
#  Check-out : 2026-12-12   (2 night(s))                         #
#----------------------------------------------------------------#
#  Room rent  (Rs. 9,000 x 2 night(s))      Rs.    18,000.00     #
#  GST 18%                                  Rs.     3,240.00     #
#----------------------------------------------------------------#
#  TOTAL TO PAY                             Rs.    21,240.00     #
##################################################################
```

### Reports for the manager

```text
##################################################################
#  REPORTS  -  2026-11-29                                        #
##################################################################
#  Total revenue      : Rs. 32,790.00  (excl. cancelled)         #
#  Bookings           : 3 active/completed, 1 cancelled          #
#  Rooms busy tonight : 1 of 10                                  #
#----------------------------------------------------------------#
#  TYPE      ROOMS   BOOKINGS      REVENUE (Rs.)                 #
#----------------------------------------------------------------#
#  Single        3          1           3,150.00                 #
#  Double        4          0               0.00                 #
#  Deluxe        2          1           8,400.00                 #
#  Suite         1          1          21,240.00                 #
##################################################################
```

---

## ✨ Features

| | Feature | Details |
|---|---|---|
| `[1]` | **View all rooms** | All 10 rooms with their price, GST rate, and whether each is free or occupied tonight |
| `[2]` | **Check availability** | Every room that is free between any two dates |
| `[3]` | **Book a room** | 4 guided steps: dates, room, guest details, confirm. Then the bill is printed |
| `[4]` | **Cancel a booking** | Only for upcoming stays. The room becomes free again straight away |
| `[5]` | **View a bill** | Nights × rate + GST, with the guest's ID proof masked (`XXXXXXXX5474`) |
| `[6]` | **List all bookings** | Sorted by check-in date, with a live status: Upcoming, Ongoing, Completed or Cancelled |
| `[7]` | **Reports** | Revenue, cancellations, rooms busy tonight, and a breakdown by room type |
| 💾 | **Auto-save** | Every booking and cancellation is written to `bookings.txt` and loaded again at start-up |
| 🛡 | **Input checks** | Name, phone, email, ID proof and dates are all validated. A typo never crashes the program |

### The rooms

| Rooms | Type | Price / night | GST |
|---|---|---:|---:|
| 101 – 103 | Single | Rs. 1,500 | 5% |
| 201 – 204 | Double | Rs. 2,500 | 5% |
| 301 – 302 | Deluxe | Rs. 4,000 | 5% |
| 401 | Suite | Rs. 9,000 | 18% |

### The rules

- **No double bookings.** Two stays clash when each one starts before the other one ends.
  A new guest *can* check in on the day the last guest checks out.
- **Nights** = days from check-in to check-out. The check-out day is not charged.
- **GST** is 5% when a room costs up to Rs. 7,500 a night, and 18% above that.
- **Dates:** check-in can't be in the past, and check-out must be at least one day after check-in.
- **Cancelling** only works for upcoming stays. A cancelled booking stays in the records, so the reports can count it.

---

## 🧩 How it works

```mermaid
flowchart LR
    Main["Main<br/><small>menu + input</small>"] -->|"book() / cancel()"| Hotel["Hotel<br/><small>rooms, bookings, rules</small>"]
    Hotel -. "throws BookingException" .-> Main
    Hotel -->|HashMap| Booking["Booking<br/><small>stay + bill</small>"]
    Hotel -->|ArrayList| Room
    Booking --> Customer
    Booking --> Room
    Room --> RoomType["RoomType<br/><small>enum: prices</small>"]
    Hotel --> FileManager --> File[("bookings.txt")]
    Main --> Reports["Reports<br/><small>streams</small>"]
```

`Main` only handles the screen, and every rule lives in `Hotel`. If a rule is broken, `Hotel` throws a
`BookingException` and `Main` catches it and shows the reason.

### Project structure

```text
Hotel-Room-Booking-System/
├── Main.java              menu, keyboard input, the 4-step booking
├── Hotel.java             rooms (ArrayList), bookings (HashMap), the rules
├── Booking.java           one stay: nights, GST, total, status, overlap check
├── Customer.java          guest details + validation + ID masking
├── Room.java              room number + type
├── RoomType.java          enum: SINGLE, DOUBLE, DELUXE, SUITE with prices
├── BookingException.java  our own checked exception
├── FileManager.java       saves / loads bookings.txt
├── Reports.java           revenue and occupancy with streams
├── Display.java           the # boxes, [STEP] labels, OK / FAIL, loading bar
└── viva/                  presentation, script and viva notes
```

### Saved data: `bookings.txt`

One booking per line, with fields separated by `|`:

```text
id  |name          |phone     |email           |id proof    |room|check-in  |check-out |cancelled
1001|Atharv Bains  |9123456789|atharv@gmail.com|P1234567    |401 |2026-12-10|2026-12-12|false
```

(The spaces above are only there for readability. The real file has none.) If someone breaks a line by hand,
the program skips that line with a warning and still loads all the others.

---

## ☕ Java concepts used

| Concept | Where |
|---|---|
| Classes, objects, constructors, `this` | `Room`, `Customer`, `Booking` |
| Encapsulation (`private final` + getters) | every model class |
| `static` methods and constants | `Display`, `Customer.isValidPhone()`, `Booking.GST_LIMIT` |
| Enum with fields and a constructor | `RoomType` |
| Inheritance | `BookingException extends Exception` |
| Custom checked exceptions, `throw` / `throws` / `try-catch` | `Hotel.book()`, `Hotel.cancel()`, `Main` |
| `ArrayList`, `HashMap`, generics | `Hotel` |
| `Comparator` + method references | `Hotel.getBookings()` |
| Streams and lambdas | `Reports` |
| File I/O with try-with-resources | `FileManager` |
| Date API (`LocalDate`, `ChronoUnit`) | `Booking`, `Hotel` |
| Regex validation | `Customer` |
| `Scanner`, `switch`, `String.format` | `Main`, `Display` |
| `Thread.sleep()` | the loading bar in `Display` |

---

## 🎓 Viva material

Everything for the presentation is in [`viva/`](viva/):

| File | What it is |
|---|---|
| [`Hotel_Room_Booking_System_Presentation.pptx`](viva/Hotel_Room_Booking_System_Presentation.pptx) | 14 slides. Each speaker's lines are in the speaker notes |
| [`Hotel_Presentation_Script.docx`](viva/Hotel_Presentation_Script.docx) | The short spoken script (about 2.5 minutes) and a live-demo plan |
| [`notes.html`](viva/notes.html) | Viva notes: code walkthrough, Java theory, about 45 likely questions, an MCQ test and flashcards. Open it in any browser; it works offline |
| [`build/`](viva/build/) | Python scripts that regenerate the three files: `build.py`, then `make_script.py`, then `make_notes.py` |

---

## 👥 Team

| | Name | Presents |
|---|---|---|
| 🧭 | **Manan Kochhar** · [@Manan-2007](https://github.com/Manan-2007) | Opening, design and the booking flow |
| ☕ | **Atharv Bains** · [@atharv22x](https://github.com/atharv22x) | Core Java: OOP, enum, collections, the overlap rule |
| 🛡 | **Arshpreet Kaur** · [@Arshpreet3232kaur](https://github.com/Arshpreet3232kaur) | The bill, exceptions and file handling |

<div align="center">

```text
##################################################################
#  Thank you for using the Hotel Room Booking System. Goodbye!   #
##################################################################
```

</div>
