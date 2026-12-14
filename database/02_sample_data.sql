-- =====================================================================
--  Sagewood : Hotel Room Booking System
--  Step 2 of 3 : the 10 rooms, demo accounts and demo bookings
--
--  Run after 01_create_database.sql. Running 01 + 02 again resets the demo.
-- =====================================================================

USE hotel_booking;

-- ---------------------------------------------------------------------
--  The 10 rooms of Sagewood, a small hill retreat
-- ---------------------------------------------------------------------
INSERT INTO rooms (room_number, category, price_per_night, capacity, bed_type, size_sqft, view_type,
                   amenities, description, photo) VALUES
(101, 'SINGLE', 1500, 1, 'Single bed',             160, 'Garden',
     'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'Opens onto the herb garden. A single bed, a writing desk and plenty of morning light.', 'single-1'),
(102, 'SINGLE', 1500, 1, 'Single bed',             160, 'Courtyard',
     'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'Faces the stone courtyard, the quietest side of the house.', 'single-2'),
(103, 'SINGLE', 1500, 1, 'Single bed',             175, 'Pine forest',
     'Wi-Fi, Air conditioning, Work desk, Tea and coffee',
     'Our largest single room, with a corner window into the pines.', 'single-1'),
(201, 'DOUBLE', 2500, 2, 'Queen bed',              240, 'Garden',
     'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'A queen bed and a reading chair, looking over the garden.', 'double-1'),
(202, 'DOUBLE', 2500, 2, 'Two twin beds',          240, 'Courtyard',
     'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'Two separate beds, good for friends or colleagues travelling together.', 'double-2'),
(203, 'DOUBLE', 2500, 2, 'Queen bed',              250, 'Valley',
     'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'A queen bed with the whole valley in the window.', 'double-1'),
(204, 'DOUBLE', 2500, 3, 'Queen bed and sofa bed', 270, 'Valley',
     'Wi-Fi, Air conditioning, Smart TV, Tea and coffee, Wardrobe',
     'Room for a family of three: a queen bed plus a sofa bed.', 'double-2'),
(301, 'DELUXE', 4000, 3, 'King bed',               340, 'Valley',
     'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Work desk',
     'Warm oak walls, a king bed and a deep bathtub, high above the valley.', 'deluxe-1'),
(302, 'DELUXE', 4000, 3, 'King bed',               340, 'Mountain',
     'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Work desk',
     'Faces the snow line, so you wake to the morning sun on the peaks.', 'deluxe-2'),
(401, 'SUITE',  9000, 4, 'King bed and sofa bed',  620, 'Panoramic',
     'Wi-Fi, Air conditioning, Smart TV, Mini bar, Bathtub, Living room, Dining table, Balcony',
     'The whole top floor: a bedroom, a separate living room and a balcony on three sides.', 'suite-1');

-- ---------------------------------------------------------------------
--  Demo accounts. The passwords are stored as salted PBKDF2 hashes.
--  The plain demo passwords are listed in README.md (Demo accounts).
--    frontdesk@sagewood.test -> the front desk (ADMIN)
--    the other four          -> guests (CUSTOMER)
-- ---------------------------------------------------------------------
INSERT INTO users (full_name, email, phone, id_proof, password_hash, role) VALUES
('Front Desk',     'frontdesk@sagewood.test', '9000000001', 'STAFF0001',
     'e1YuukAXGhUXyBKcvhJ7Cg==:/fP8EdXtSj9PxdtTB4uLhiGlhzuEaTuEQHCK4IYc+bc=', 'ADMIN'),
('Manan Kochhar',  'manan@example.com',       '9812345678', 'AADH12345678',
     'B8K7ASy+j2ZRj6miMO2aAw==:B59ns5Y+6Hz568eHrYJZGDN4DSwpUHW+88wZvFky69A=', 'CUSTOMER'),
('Arshpreet Kaur', 'arshpreet@example.com',   '9876543210', '788447845474',
     'B8K7ASy+j2ZRj6miMO2aAw==:B59ns5Y+6Hz568eHrYJZGDN4DSwpUHW+88wZvFky69A=', 'CUSTOMER'),
('Atharv Bains',   'atharv@example.com',      '9123456789', 'P1234567',
     'B8K7ASy+j2ZRj6miMO2aAw==:B59ns5Y+6Hz568eHrYJZGDN4DSwpUHW+88wZvFky69A=', 'CUSTOMER'),
('Riya Sharma',    'riya@example.com',        '9988776655', 'DL0420110012345',
     'B8K7ASy+j2ZRj6miMO2aAw==:B59ns5Y+6Hz568eHrYJZGDN4DSwpUHW+88wZvFky69A=', 'CUSTOMER');

-- ---------------------------------------------------------------------
--  Demo bookings. Dates are counted from today (CURDATE), so the demo
--  always has someone arriving, someone leaving, someone staying, stays
--  coming up, a cancellation and past stays, whatever day you run this.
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
     NOW() - INTERVAL 1 DAY, NULL, NULL, NULL),
-- 1008: Arshpreet, in 3 days, 3 nights in a Deluxe: 12,000 + 600 GST
(3, 302, CURDATE() + INTERVAL 3 DAY, CURDATE() + INTERVAL 6 DAY, 2, 4000, 12600.00, 'BOOKED',
     NOW() - INTERVAL 2 DAY, NULL, NULL, NULL),
-- 1009: Riya, past stay with family, 3 nights: 7,500 + 375 GST
(5, 204, CURDATE() - INTERVAL 12 DAY, CURDATE() - INTERVAL 9 DAY, 3, 2500, 7875.00, 'CHECKED_OUT',
     NOW() - INTERVAL 25 DAY, NOW() - INTERVAL 12 DAY, NOW() - INTERVAL 9 DAY, NULL);

-- A quick look at what was added
SELECT category, COUNT(*) AS rooms, MIN(price_per_night) AS price FROM rooms GROUP BY category;
SELECT b.booking_id, u.full_name, b.room_number, b.check_in, b.check_out, b.status, b.total_amount
FROM bookings b JOIN users u ON u.user_id = b.user_id ORDER BY b.booking_id;
