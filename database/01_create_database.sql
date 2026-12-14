-- =====================================================================
--  Sagewood : Hotel Room Booking System
--  Step 1 of 3 : the database and its 3 tables
--
--  MySQL Workbench : File > Open SQL Script, then the lightning bolt (Execute).
--  Command line    : mysql -u root -p < database/01_create_database.sql
--
--  Running it again DELETES the hotel_booking database and starts empty.
--  Only hotel_booking is touched; your other databases are left alone.
-- =====================================================================

DROP DATABASE IF EXISTS hotel_booking;
CREATE DATABASE hotel_booking CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE hotel_booking;

-- ---------------------------------------------------------------------
--  users : guests who book rooms, and the front desk (ADMIN)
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
    description     VARCHAR(300) NOT NULL,
    photo           VARCHAR(40) NOT NULL,          -- file in images/rooms/, without .jpg
    CONSTRAINT chk_room_price    CHECK (price_per_night > 0),
    CONSTRAINT chk_room_capacity CHECK (capacity BETWEEN 1 AND 6)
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
    INDEX idx_room_dates (room_number, check_in, check_out),
    INDEX idx_user (user_id)
) AUTO_INCREMENT = 1001;

SHOW TABLES;
