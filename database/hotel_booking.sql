-- =====================================================================
--  Hotel Room Booking System : MySQL database
--
--  Run it once as root:   mysql -u root -p < database/hotel_booking.sql
--
--  It creates the hotel_booking database, its 3 tables, the 10 rooms,
--  some demo guests and bookings, and the MySQL user the web app logs in
--  with (see src/main/resources/db.properties).
--
--  Running it again RESETS everything back to the demo data.
-- =====================================================================

DROP DATABASE IF EXISTS hotel_booking;
CREATE DATABASE hotel_booking;
USE hotel_booking;

-- ---------------------------------------------------------------------
--  users : customers who book rooms, and the front desk (ADMIN)
-- ---------------------------------------------------------------------
CREATE TABLE users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    full_name     VARCHAR(60)  NOT NULL,
    email         VARCHAR(100) NOT NULL UNIQUE,
    phone         CHAR(10)     NOT NULL,
    id_proof      VARCHAR(20)  NOT NULL,           -- Aadhaar, passport or licence number
    password_hash VARCHAR(100) NOT NULL,           -- "salt:hash" made by PasswordUtil, never the password
    role          ENUM('CUSTOMER', 'ADMIN') NOT NULL DEFAULT 'CUSTOMER',
    created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------------------
--  rooms : the first digit of the room number is the floor
-- ---------------------------------------------------------------------
CREATE TABLE rooms (
    room_number     INT PRIMARY KEY,
    category        ENUM('SINGLE', 'DOUBLE', 'DELUXE', 'SUITE') NOT NULL,
    price_per_night DECIMAL(10, 2) NOT NULL,
    capacity        INT NOT NULL,                  -- most guests allowed
    bed_type        VARCHAR(40) NOT NULL,
    size_sqft       INT NOT NULL,
    view_type       VARCHAR(30) NOT NULL,
    amenities       VARCHAR(200) NOT NULL,         -- comma-separated
    description     VARCHAR(300) NOT NULL
);

-- ---------------------------------------------------------------------
--  bookings : one row per reservation. Booking IDs start at 1001.
--  status moves BOOKED -> CHECKED_IN -> CHECKED_OUT, or BOOKED -> CANCELLED
-- ---------------------------------------------------------------------
CREATE TABLE bookings (
    booking_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    room_number     INT NOT NULL,
    check_in        DATE NOT NULL,
    check_out       DATE NOT NULL,
    guests          INT NOT NULL DEFAULT 1,
    price_per_night DECIMAL(10, 2) NOT NULL,       -- the room's price when it was booked
    total_amount    DECIMAL(10, 2) NOT NULL,       -- rent + GST, worked out in Java (Booking.getTotal)
    status          ENUM('BOOKED', 'CHECKED_IN', 'CHECKED_OUT', 'CANCELLED') NOT NULL DEFAULT 'BOOKED',
    booked_at       DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    checked_in_at   DATETIME NULL,
    checked_out_at  DATETIME NULL,
    cancelled_at    DATETIME NULL,
    CONSTRAINT fk_booking_user FOREIGN KEY (user_id)     REFERENCES users (user_id),
    CONSTRAINT fk_booking_room FOREIGN KEY (room_number) REFERENCES rooms (room_number),
    CONSTRAINT chk_dates  CHECK (check_out > check_in),
    CONSTRAINT chk_guests CHECK (guests >= 1),
    INDEX idx_room_dates (room_number, check_in, check_out)
) AUTO_INCREMENT = 1001;

-- ---------------------------------------------------------------------
--  The 10 rooms
-- ---------------------------------------------------------------------
INSERT INTO rooms VALUES
(101, 'SINGLE', 1500, 1, 'Single bed',              160, 'Garden',    'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'A quiet room by the garden with a single bed and a desk by the window.'),
(102, 'SINGLE', 1500, 1, 'Single bed',              160, 'Courtyard', 'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'Looks onto the inner courtyard, so it stays quiet all day.'),
(103, 'SINGLE', 1500, 1, 'Single bed',              170, 'Street',    'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'The largest single room, with a corner window over the street.'),
(201, 'DOUBLE', 2500, 2, 'Queen bed',               240, 'Garden',    'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'A queen bed and a small sitting area facing the garden.'),
(202, 'DOUBLE', 2500, 2, 'Two twin beds',           240, 'Courtyard', 'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'Two separate beds, good for friends or colleagues travelling together.'),
(203, 'DOUBLE', 2500, 2, 'Queen bed',               250, 'City',      'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'A queen bed with a view across the city rooftops.'),
(204, 'DOUBLE', 2500, 3, 'Queen bed and sofa bed',  270, 'City',      'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'Room for a family of three: a queen bed plus a sofa bed.'),
(301, 'DELUXE', 4000, 3, 'King bed',                340, 'City',      'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Work desk',
     'A king bed, a bathtub and a reading corner, high above the street.'),
(302, 'DELUXE', 4000, 3, 'King bed',                340, 'Hills',     'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Work desk',
     'Faces the hills, so you get the morning sun. King bed and a bathtub.'),
(401, 'SUITE',  9000, 4, 'King bed and sofa bed',   620, 'Panoramic', 'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Living room, Dining table, Balcony',
     'The whole top floor: a bedroom, a separate living room and a balcony on three sides.');

-- ---------------------------------------------------------------------
--  Demo accounts (passwords are hashed; the plain ones are in README.md)
--    admin@example.com     -> front desk (ADMIN)
--    the other four        -> customers
-- ---------------------------------------------------------------------
INSERT INTO users (full_name, email, phone, id_proof, password_hash, role) VALUES
('Reception',      'admin@example.com',     '9000000001', 'STAFF0001',
     'zm/JNIRXvNrTMpq4sGyIiw==:xMCO2XrIp/uz3Q6u3yXwqWCCsJtMbtCagwc/RsV7z5k=', 'ADMIN'),
('Manan Kochhar',  'manan@example.com',     '9812345678', 'AADH12345678',
     'sd4N/LKBBpG4bnm4Xbb4YQ==:pcCWtEnD9PkU/mmg+GFofh0TpL0BqcPhIquy5tgiNrU=', 'CUSTOMER'),
('Arshpreet Kaur', 'arshpreet@example.com', '9876543210', '788447845474',
     'sd4N/LKBBpG4bnm4Xbb4YQ==:pcCWtEnD9PkU/mmg+GFofh0TpL0BqcPhIquy5tgiNrU=', 'CUSTOMER'),
('Atharv Bains',   'atharv@example.com',    '9123456789', 'P1234567',
     'sd4N/LKBBpG4bnm4Xbb4YQ==:pcCWtEnD9PkU/mmg+GFofh0TpL0BqcPhIquy5tgiNrU=', 'CUSTOMER'),
('Riya Sharma',    'riya@example.com',      '9988776655', 'DL0420110012345',
     'sd4N/LKBBpG4bnm4Xbb4YQ==:pcCWtEnD9PkU/mmg+GFofh0TpL0BqcPhIquy5tgiNrU=', 'CUSTOMER');

-- ---------------------------------------------------------------------
--  Demo bookings. Dates are counted from today (CURDATE), so the demo
--  always has someone to check in, someone to check out and something
--  to cancel, whatever day you run this.
--  total_amount = price x nights + GST (5% up to Rs. 7,500 a night, else 18%)
-- ---------------------------------------------------------------------
INSERT INTO bookings (user_id, room_number, check_in, check_out, guests, price_per_night, total_amount,
                      status, booked_at, checked_in_at, checked_out_at, cancelled_at) VALUES
-- 1001: Manan, past stay, 3 nights in a Double: 7,500 + 375 GST
(2, 203, CURDATE() - INTERVAL 20 DAY, CURDATE() - INTERVAL 17 DAY, 2, 2500, 7875.00, 'CHECKED_OUT',
     NOW() - INTERVAL 30 DAY, NOW() - INTERVAL 20 DAY, NOW() - INTERVAL 17 DAY, NULL),
-- 1002: Atharv, past stay, 2 nights in a Single: 3,000 + 150 GST
(4, 101, CURDATE() - INTERVAL 40 DAY, CURDATE() - INTERVAL 38 DAY, 1, 1500, 3150.00, 'CHECKED_OUT',
     NOW() - INTERVAL 45 DAY, NOW() - INTERVAL 40 DAY, NOW() - INTERVAL 38 DAY, NULL),
-- 1003: Manan, staying now, leaves tomorrow: 8,000 + 400 GST
(2, 301, CURDATE() - INTERVAL 1 DAY, CURDATE() + INTERVAL 1 DAY, 2, 4000, 8400.00, 'CHECKED_IN',
     NOW() - INTERVAL 7 DAY, NOW() - INTERVAL 1 DAY, NULL, NULL),
-- 1004: Riya, staying now, leaves today: 5,000 + 250 GST
(5, 201, CURDATE() - INTERVAL 2 DAY, CURDATE(), 2, 2500, 5250.00, 'CHECKED_IN',
     NOW() - INTERVAL 10 DAY, NOW() - INTERVAL 2 DAY, NULL, NULL),
-- 1005: Arshpreet, arrives today: 3,000 + 150 GST
(3, 102, CURDATE(), CURDATE() + INTERVAL 2 DAY, 1, 1500, 3150.00, 'BOOKED',
     NOW() - INTERVAL 3 DAY, NULL, NULL, NULL),
-- 1006: Riya, cancelled: 5,000 + 250 GST
(5, 202, CURDATE() + INTERVAL 5 DAY, CURDATE() + INTERVAL 7 DAY, 2, 2500, 5250.00, 'CANCELLED',
     NOW() - INTERVAL 4 DAY, NULL, NULL, NOW() - INTERVAL 2 DAY),
-- 1007: Atharv, in 10 days, the Suite: 18,000 + 3,240 GST (18%, because 9,000 > 7,500)
(4, 401, CURDATE() + INTERVAL 10 DAY, CURDATE() + INTERVAL 12 DAY, 3, 9000, 21240.00, 'BOOKED',
     NOW() - INTERVAL 1 DAY, NULL, NULL, NULL);

-- ---------------------------------------------------------------------
--  The MySQL user the web app connects as (db.properties). It can only
--  read and change data in this one database.
-- ---------------------------------------------------------------------
DROP USER IF EXISTS 'hotel_app'@'localhost';
CREATE USER 'hotel_app'@'localhost' IDENTIFIED BY 'Hotel@123';
GRANT SELECT, INSERT, UPDATE, DELETE ON hotel_booking.* TO 'hotel_app'@'localhost';
FLUSH PRIVILEGES;

-- A quick look at what was created
SELECT category, COUNT(*) AS rooms, MIN(price_per_night) AS price FROM rooms GROUP BY category;
SELECT b.booking_id, u.full_name, b.room_number, b.check_in, b.check_out, b.status, b.total_amount
FROM bookings b JOIN users u ON u.user_id = b.user_id ORDER BY b.booking_id;
