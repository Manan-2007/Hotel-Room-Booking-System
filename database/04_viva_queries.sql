-- =====================================================================
--  Sagewood : Hotel Room Booking System
--  Queries to run in MySQL Workbench during the viva.
--  Each one matches something the Java code does (the class is named).
--  Run them one at a time: put the cursor on a query, press Ctrl+Enter
--  (Cmd+Enter on a Mac).
-- =====================================================================

USE hotel_booking;

-- 1. The three tables and their keys
SHOW TABLES;
DESCRIBE bookings;

-- 2. All rooms, as on the Rooms page                         (RoomDAO.findAll)
SELECT room_number, category, price_per_night, capacity, view_type FROM rooms ORDER BY room_number;

-- 3. Search by category                                      (RoomDAO.findByType)
SELECT room_number, price_per_night FROM rooms WHERE category = 'DELUXE';

-- 4. Every booking with its guest and room: a JOIN across the 3 tables   (BookingDAO.SELECT)
SELECT b.booking_id, u.full_name, r.room_number, r.category, b.check_in, b.check_out,
       DATEDIFF(b.check_out, b.check_in) AS nights, b.total_amount, b.status
FROM bookings b
JOIN users u ON u.user_id = b.user_id
JOIN rooms r ON r.room_number = b.room_number
ORDER BY b.check_in;

-- 5. Which rooms are taken between two dates?                (Booking.overlaps / BookingService.takenRooms)
--    Two stays clash when each one starts before the other one ends.
SET @in  = CURDATE();
SET @out = CURDATE() + INTERVAL 2 DAY;
SELECT room_number, booking_id, check_in, check_out, status
FROM bookings
WHERE status IN ('BOOKED', 'CHECKED_IN')
  AND check_in < @out AND @in < check_out;

-- 6. Rooms that are FREE for those dates
SELECT r.room_number, r.category, r.price_per_night
FROM rooms r
WHERE NOT EXISTS (SELECT 1 FROM bookings b
                  WHERE b.room_number = r.room_number
                    AND b.status IN ('BOOKED', 'CHECKED_IN')
                    AND b.check_in < @out AND @in < b.check_out)
ORDER BY r.room_number;

-- 7. One guest's booking history                             (BookingDAO.findByUser)
SELECT booking_id, room_number, check_in, check_out, status, total_amount
FROM bookings WHERE user_id = (SELECT user_id FROM users WHERE email = 'atharv@example.com')
ORDER BY check_in DESC;

-- 8. Revenue by room type, cancelled bookings left out       (Report, done in Java with streams)
SELECT r.category, COUNT(b.booking_id) AS bookings,
       SUM(DATEDIFF(b.check_out, b.check_in)) AS nights_sold,
       SUM(b.total_amount) AS revenue
FROM rooms r
LEFT JOIN bookings b ON b.room_number = r.room_number AND b.status <> 'CANCELLED'
GROUP BY r.category
ORDER BY revenue DESC;

-- 9. How many bookings each room has had                     (RoomDAO.bookingCounts)
SELECT r.room_number, COUNT(b.booking_id) AS total
FROM rooms r LEFT JOIN bookings b ON b.room_number = r.room_number
GROUP BY r.room_number;

-- 10. Guests arriving today and guests leaving today          (the front desk dashboard)
SELECT booking_id, room_number, status FROM bookings WHERE check_in  = CURDATE() AND status = 'BOOKED';
SELECT booking_id, room_number, status FROM bookings WHERE check_out = CURDATE() AND status = 'CHECKED_IN';

-- 11. A transaction, like BookingService.book(): lock the room, check, insert.
--     ROLLBACK at the end undoes it, so the demo data stays the same.
START TRANSACTION;
SELECT room_number FROM rooms WHERE room_number = 203 FOR UPDATE;
SELECT COUNT(*) AS clashes FROM bookings
WHERE room_number = 203 AND status IN ('BOOKED', 'CHECKED_IN')
  AND check_in < CURDATE() + INTERVAL 32 DAY AND CURDATE() + INTERVAL 30 DAY < check_out;
INSERT INTO bookings (user_id, room_number, check_in, check_out, guests, price_per_night, total_amount)
VALUES (2, 203, CURDATE() + INTERVAL 30 DAY, CURDATE() + INTERVAL 32 DAY, 2, 2500, 5250.00);
SELECT * FROM bookings ORDER BY booking_id DESC LIMIT 1;
ROLLBACK;

-- 12. The database refuses bad data on its own (each line below fails on purpose)
-- INSERT INTO bookings (user_id, room_number, check_in, check_out, price_per_night, total_amount)
--     VALUES (2, 999, CURDATE(), CURDATE() + INTERVAL 1 DAY, 1000, 1050);   -- no room 999: foreign key
-- INSERT INTO bookings (user_id, room_number, check_in, check_out, price_per_night, total_amount)
--     VALUES (2, 101, CURDATE(), CURDATE(), 1500, 1575);                    -- CHECK (check_out > check_in)
-- INSERT INTO users (full_name, email, phone, id_proof, password_hash)
--     VALUES ('Copy', 'manan@example.com', '9000000000', 'ABC123', 'x');    -- UNIQUE email
