-- =====================================================================
--  Sagewood : Hotel Room Booking System
--  Step 3 of 3 : the MySQL user the website connects as
--
--  BEFORE RUNNING: replace  choose-a-password  below (both places are
--  the same line) with a password of your own, then put the same
--  password in src/main/resources/db.properties (copy it from
--  db.properties.example). Don't commit your real password.
--
--  The user can only read and change data in hotel_booking: it can't
--  drop tables or see your other databases.
--
--  Prefer your own MySQL user (e.g. root)? Skip this file and put that
--  user and password in db.properties instead.
-- =====================================================================

CREATE USER IF NOT EXISTS 'hotel_app'@'localhost' IDENTIFIED BY 'choose-a-password';
ALTER USER 'hotel_app'@'localhost' IDENTIFIED BY 'choose-a-password';
GRANT SELECT, INSERT, UPDATE, DELETE ON hotel_booking.* TO 'hotel_app'@'localhost';
FLUSH PRIVILEGES;

SHOW GRANTS FOR 'hotel_app'@'localhost';
