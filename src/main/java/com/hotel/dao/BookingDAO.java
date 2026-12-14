package com.hotel.dao;

import com.hotel.model.Booking;
import com.hotel.model.BookingStatus;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;

/**
 * All SQL for the bookings table. Each booking is read together with its guest and its room
 * using a JOIN, so a Booking object always comes back complete.
 */
public class BookingDAO {

    // b = bookings, u = users, r = rooms. The booking's own price is renamed booked_price,
    // because the rooms table has a price_per_night column too.
    private static final String SELECT =
            "SELECT b.booking_id, b.check_in, b.check_out, b.guests, b.price_per_night AS booked_price, "
          + "       b.status, b.booked_at, b.checked_in_at, b.checked_out_at, b.cancelled_at, "
          + "       u.user_id, u.full_name, u.email, u.phone, u.id_proof, u.role, "
          + "       r.room_number, r.category, r.price_per_night, r.capacity, r.bed_type, "
          + "       r.size_sqft, r.view_type, r.amenities, r.description, r.photo "
          + "FROM bookings b "
          + "JOIN users u ON u.user_id = b.user_id "
          + "JOIN rooms r ON r.room_number = b.room_number ";

    /**
     * Saves a new booking and returns the booking_id MySQL gave it.
     * It takes the Connection from BookingService, because it runs inside that method's transaction.
     */
    public int insert(Connection con, Booking b) throws SQLException {
        String sql = "INSERT INTO bookings (user_id, room_number, check_in, check_out, guests, "
                   + "price_per_night, total_amount, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?)";
        try (PreparedStatement ps = con.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            ps.setInt(1, b.getGuest().getId());
            ps.setInt(2, b.getRoom().getNumber());
            ps.setObject(3, b.getCheckIn());   // LocalDate goes into a DATE column
            ps.setObject(4, b.getCheckOut());
            ps.setInt(5, b.getGuests());
            ps.setDouble(6, b.getPricePerNight());
            ps.setDouble(7, b.getTotal());
            ps.setString(8, b.getStatus().name());
            ps.executeUpdate();
            try (ResultSet keys = ps.getGeneratedKeys()) {
                keys.next();
                return keys.getInt(1);
            }
        }
    }

    /** null if there is no booking with this ID. */
    public Booking findById(int id) throws SQLException {
        List<Booking> list = query(SELECT + "WHERE b.booking_id = ?", id);
        return list.isEmpty() ? null : list.get(0);
    }

    /** One customer's booking history, newest stay first. */
    public List<Booking> findByUser(int userId) throws SQLException {
        return query(SELECT + "WHERE b.user_id = ? ORDER BY b.check_in DESC, b.booking_id DESC", userId);
    }

    /** Every booking, for the front desk. */
    public List<Booking> findAll() throws SQLException {
        return query(SELECT + "ORDER BY b.check_in DESC, b.booking_id DESC");
    }

    /**
     * The front desk's search box and status tabs. text matches part of the guest's name or email,
     * or a booking ID / room number exactly. Empty text or a null status means "don't filter on it".
     * LIKE with a ? placeholder is still a PreparedStatement, so the search text can't change the SQL.
     */
    public List<Booking> search(String text, BookingStatus status) throws SQLException {
        StringBuilder sql = new StringBuilder(SELECT + "WHERE 1 = 1 ");
        List<Object> params = new ArrayList<>();
        if (text != null && !text.isBlank()) {
            sql.append("AND (u.full_name LIKE ? OR u.email LIKE ? "
                     + "OR CAST(b.booking_id AS CHAR) = ? OR CAST(b.room_number AS CHAR) = ?) ");
            String like = "%" + text.trim() + "%";
            params.add(like);
            params.add(like);
            params.add(text.trim());
            params.add(text.trim());
        }
        if (status != null) {
            sql.append("AND b.status = ? ");
            params.add(status.name());
        }
        sql.append("ORDER BY b.check_in DESC, b.booking_id DESC");

        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql.toString())) {
            for (int i = 0; i < params.size(); i++) ps.setObject(i + 1, params.get(i));
            return readAll(ps);
        }
    }

    /**
     * Saves new dates / guests and the new total for a booking that hasn't started yet.
     * Runs inside BookingService.changeStay()'s transaction, so it takes that Connection.
     */
    public void updateStay(Connection con, int id, LocalDate in, LocalDate out, int guests, double total)
            throws SQLException {
        String sql = "UPDATE bookings SET check_in = ?, check_out = ?, guests = ?, total_amount = ? "
                   + "WHERE booking_id = ? AND status = 'BOOKED'";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setObject(1, in);
            ps.setObject(2, out);
            ps.setInt(3, guests);
            ps.setDouble(4, total);
            ps.setInt(5, id);
            if (ps.executeUpdate() != 1) throw new SQLException("Booking " + id + " could not be updated");
        }
    }

    /** Bookings that still hold their room (confirmed or checked in). Used to work out availability. */
    public List<Booking> findActive() throws SQLException {
        return query(SELECT + "WHERE b.status IN ('BOOKED', 'CHECKED_IN') ORDER BY b.check_in");
    }

    /**
     * Locks the room's row until the transaction ends (SELECT ... FOR UPDATE).
     * If two people press "Confirm" for the same room at the same moment, the second one
     * waits here until the first has finished, so both can't get the room.
     */
    public void lockRoom(Connection con, int roomNumber) throws SQLException {
        try (PreparedStatement ps = con.prepareStatement(
                "SELECT room_number FROM rooms WHERE room_number = ? FOR UPDATE")) {
            ps.setInt(1, roomNumber);
            ps.executeQuery().close();
        }
    }

    /** The active bookings of one room, read inside the booking transaction. */
    public List<Booking> findActiveForRoom(Connection con, int roomNumber) throws SQLException {
        String sql = SELECT + "WHERE b.room_number = ? AND b.status IN ('BOOKED', 'CHECKED_IN')";
        try (PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setInt(1, roomNumber);
            return readAll(ps);
        }
    }

    /**
     * Moves a booking from one status to the next and stamps the time, e.g. BOOKED -> CHECKED_IN
     * and checked_in_at = now. "AND status = ?" makes sure it is still in the status we expect;
     * returns false if it wasn't (someone else changed it first).
     */
    public boolean changeStatus(int id, BookingStatus from, BookingStatus to) throws SQLException {
        String timeColumn;
        switch (to) {
            case CHECKED_IN:  timeColumn = "checked_in_at";  break;
            case CHECKED_OUT: timeColumn = "checked_out_at"; break;
            case CANCELLED:   timeColumn = "cancelled_at";   break;
            default: throw new IllegalArgumentException("Can't change a booking to " + to);
        }
        String sql = "UPDATE bookings SET status = ?, " + timeColumn + " = ? WHERE booking_id = ? AND status = ?";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, to.name());
            ps.setObject(2, LocalDateTime.now().withNano(0));
            ps.setInt(3, id);
            ps.setString(4, from.name());
            return ps.executeUpdate() == 1; // executeUpdate returns how many rows changed
        }
    }

    // ---------- helpers ----------

    /** Runs a SELECT whose ? placeholders are all whole numbers. */
    private List<Booking> query(String sql, int... params) throws SQLException {
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            for (int i = 0; i < params.length; i++) ps.setInt(i + 1, params[i]);
            return readAll(ps);
        }
    }

    private List<Booking> readAll(PreparedStatement ps) throws SQLException {
        List<Booking> list = new ArrayList<>();
        try (ResultSet rs = ps.executeQuery()) {
            while (rs.next()) list.add(mapBooking(rs));
        }
        return list;
    }

    private Booking mapBooking(ResultSet rs) throws SQLException {
        Booking b = new Booking(
                UserDAO.mapUser(rs),
                RoomDAO.mapRoom(rs),
                rs.getObject("check_in", LocalDate.class),
                rs.getObject("check_out", LocalDate.class),
                rs.getInt("guests"),
                rs.getDouble("booked_price"));
        b.setId(rs.getInt("booking_id"));
        b.setStatus(BookingStatus.valueOf(rs.getString("status")));
        b.setBookedAt(rs.getObject("booked_at", LocalDateTime.class));
        b.setCheckedInAt(rs.getObject("checked_in_at", LocalDateTime.class));
        b.setCheckedOutAt(rs.getObject("checked_out_at", LocalDateTime.class));
        b.setCancelledAt(rs.getObject("cancelled_at", LocalDateTime.class));
        return b;
    }
}
