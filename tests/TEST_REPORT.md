# Sagewood: functional test report

Run on 15 Dec 2026, 06:59 against http://localhost:8081/hotel and the hotel_booking MySQL database.

**55 of 55 passed.**

| ID | Area | Test | Expected | Actual | Result |
|---|---|---|---|---|---|
| T01 | Rooms | Home page loads and counts tonight's free rooms | HTTP 200 and 'x of 10 rooms free tonight' | HTTP 200, '8 of 10 rooms free tonight' | PASS |
| T02 | Rooms | Rooms page lists every room for free future dates | 10 room cards | HTTP 200, 10 room cards | PASS |
| T03 | Rooms | Search by category (Deluxe) | 2 cards, both Deluxe | 2 cards: ['Deluxe'] | PASS |
| T04 | Rooms | Availability for tonight marks booked rooms as taken | rooms 102 (arriving) and 301 (staying) taken | taken tonight: ['102', '301'] | PASS |
| T05 | Validation | Check-out before check-in is refused | 'Check-out must be at least one day after check-in.' | message shown: 'Check-out must be at least one day after check-in.' | PASS |
| T06 | Validation | Check-in in the past is refused | 'Check-in can't be in the past.' | message shown: 'Check-in can't be in the past.' | PASS |
| T07 | Validation | A stay longer than 30 nights is refused | 'One booking can be at most 30 nights.' | message shown: 'One booking can be at most 30 nights.' | PASS |
| T08 | Rooms | Room details page | Deluxe room 302, ₹4,000 and its amenities | HTTP 200, price and amenities shown | PASS |
| T09 | Rooms | A room that doesn't exist | HTTP 404 page | HTTP 404 | PASS |
| T10 | Billing | Bill preview, Suite 401 for 2 nights (18% GST) | ₹21,240.00 (18,000 + 3,240) | total ₹21,240.00 | PASS |
| T11 | Billing | Bill preview, Deluxe 301 for 2 nights (5% GST) | ₹8,400.00 (8,000 + 400) | total ₹8,400.00 | PASS |
| T12 | Accounts | Register with a wrong phone number | error under the phone box | phone error shown | PASS |
| T13 | Accounts | Register with two different passwords | 'The two passwords are different.' | password error shown | PASS |
| T14 | Accounts | Register a new customer | redirect, and a CUSTOMER row in the users table | HTTP 302 -> /rooms, DB row [['Test Guest', 'CUSTOMER']] | PASS |
| T15 | Accounts | Register the same email twice | 'There is already an account with this email' | duplicate refused | PASS |
| T16 | Security | The password is not stored as typed | a salt:hash value, never 'testpass1' | stored as salt:hash (69 chars) | PASS |
| T17 | Accounts | Log in with a wrong password | 'That email and password don't match an account.' | refused with message | PASS |
| T18 | Accounts | Log in as a customer | redirect to the home page | HTTP 302 -> / | PASS |
| T19 | Security | A private page without logging in | redirect to /login?next=/my-bookings | HTTP 302 -> /login?next=%2Fmy-bookings | PASS |
| T20 | Accounts | After logging in, the guest goes back to the page they wanted | redirect to /my-bookings | redirect -> /my-bookings | PASS |
| T21 | Security | Login refuses to redirect to another website | stays on the site | redirect -> /hotel/ | PASS |
| T22 | Security | A customer opens the front desk | HTTP 403 | HTTP 403 | PASS |
| T23 | Security | A customer opens someone else's booking | HTTP 404 (not shown) | HTTP 404 | PASS |
| T24 | Booking | Book room 203 for 3 nights | new BOOKED row, total ₹7,875.00 (7,500 + 5% GST) | booking 1010; DB ['203', '2027-01-14', '2027-01-17', '2', 'BOOKED', '7875.00'] | PASS |
| T25 | Booking | Book the same room for overlapping nights | refused, no new row | 'Room 203 is already booked on some of those nights. Pick another room or other dates.', rows 10 -> 10 | PASS |
| T26 | Booking | Arrive on the day the last guest leaves | allowed (stays touch but don't overlap) | -> /booking?id=1011 | PASS |
| T27 | Booking | More guests than the room sleeps | 'Room 101 is for 1 guest at most.' | 'Room 101 is for 1 guest at most.' | PASS |
| T28 | Booking | 8 people book the same room at the same moment (threads) | exactly 1 booking saved, 7 refused | 1 booked, 7 refused; DB rows 0 -> 1 | PASS |
| T29 | Booking | The new booking appears in My bookings | listed with its status | HTTP 200, booking 1010 listed | PASS |
| T30 | Booking | Change the dates of a booking | DB has the new dates and total ₹5,250.00 | DB ['2027-01-24', '2027-01-26', '5250.00'] | PASS |
| T31 | Booking | Change the dates onto nights that are taken | refused, dates unchanged | 'Room 203 is already booked on some of those nights. Pick other dates.', check-in still 2027-01-24 | PASS |
| T32 | Booking | Cancel a booking | status CANCELLED and cancelled_at set | 'Booking 1010 is cancelled. You won't be charged for it.', DB ['CANCELLED', '1'] | PASS |
| T33 | Booking | Cancel the same booking again | 'Booking ... is already cancelled.' | 'Booking 1010 is already cancelled.' | PASS |
| T34 | Booking | A cancelled booking frees the room | room 203 shows as free for those dates | room 203 free | PASS |
| T35 | Booking | Cancel on the day of check-in | refused: only until the day before | 'Bookings can be cancelled until the day before check-in.' | PASS |
| T36 | Front desk | Log in on the front desk login page | dashboard with the room board | redirect -> /admin, dashboard HTTP 200 | PASS |
| T52 | Two interfaces | Front desk page without logging in | sent to the front desk login, not the guest one | HTTP 302 -> /admin/login?next=%2Fadmin%2Fbookings | PASS |
| T53 | Two interfaces | Front desk account on the guest login | refused with a link to the front desk login | refused, link to front desk login | PASS |
| T54 | Two interfaces | Guest account on the front desk login | refused: staff only | refused, link to guest login | PASS |
| T37 | Front desk | Check in a guest arriving today (1005) | CHECKED_IN with a time | 'Arshpreet Kaur is checked in to room 102.', DB ['CHECKED_IN', '1'] | PASS |
| T38 | Front desk | Check in a booking that starts in 10 days | refused with the start date | 'Booking 1007 starts on Fri, 25 Dec 2026. The guest can check in from that day.' | PASS |
| T39 | Front desk | Check out a guest leaving today (1004) | CHECKED_OUT, bill ₹5,250.00 shown | 'Riya Sharma is checked out of room 201. Bill paid: ₹5,250.00.', DB ['CHECKED_OUT', '1'] | PASS |
| T40 | Front desk | Check out the same guest again | refused | 'Riya Sharma has already checked out.' | PASS |
| T41 | Front desk | Search bookings for 'riya' | only Riya Sharma's bookings | guests found: ['Riya Sharma'] | PASS |
| T42 | Front desk | Filter bookings by status (Cancelled) | only cancelled bookings | statuses shown: ['cancelled'] | PASS |
| T43 | Security | SQL injection in the search box | no rows and no error (PreparedStatement) | HTTP 200, 0 rows | PASS |
| T44 | Security | HTML typed into the search box | shown as text, not run | escaped | PASS |
| T45 | Front desk | Add room 205 | new row in rooms (INSERT) | -> /admin/rooms, DB [['DOUBLE', '2600.00']] | PASS |
| T46 | Front desk | Add room 205 again | 'Room 205 already exists.' | duplicate refused | PASS |
| T47 | Front desk | Add a room with a price of ₹50 | price error, no row saved | price error shown, nothing saved | PASS |
| T48 | Front desk | Change room 205's price | UPDATE saved; old bookings keep their price | room 205 now 2800.00; old booking 1001 still 2500.00 | PASS |
| T49 | Front desk | Delete a room that has bookings (301) | refused | 'Room 301 has 1 booking(s) in its history, so it can't be deleted. Edit it instead.', room still there: True | PASS |
| T50 | Front desk | Delete room 205 (never booked) | row removed (DELETE) | 'Room 205 is deleted.', row gone: True | PASS |
| T51 | Accounts | Log out | private pages ask for a login again | /my-bookings -> HTTP 302 | PASS |
| T55 | Two interfaces | Front desk logs out | back to the front desk login page | -> /admin/login | PASS |
