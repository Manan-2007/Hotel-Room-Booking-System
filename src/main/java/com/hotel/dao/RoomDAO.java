package com.hotel.dao;

import com.hotel.model.Room;
import com.hotel.model.RoomType;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * All SQL for the rooms table: the full CRUD set.
 *   Create = insert()   Read = findAll(), findByType(), findByNumber()
 *   Update = update()   Delete = delete()
 */
public class RoomDAO {

    public List<Room> findAll() throws SQLException {
        String sql = "SELECT * FROM rooms ORDER BY room_number";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            List<Room> rooms = new ArrayList<>();
            while (rs.next()) rooms.add(mapRoom(rs));
            return rooms;
        }
    }

    /** Search by category: only the rooms of one type. */
    public List<Room> findByType(RoomType type) throws SQLException {
        String sql = "SELECT * FROM rooms WHERE category = ? ORDER BY room_number";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, type.name());
            try (ResultSet rs = ps.executeQuery()) {
                List<Room> rooms = new ArrayList<>();
                while (rs.next()) rooms.add(mapRoom(rs));
                return rooms;
            }
        }
    }

    /** null if there is no room with this number. */
    public Room findByNumber(int number) throws SQLException {
        String sql = "SELECT * FROM rooms WHERE room_number = ?";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setInt(1, number);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next() ? mapRoom(rs) : null;
            }
        }
    }

    /** Adds a new room. MySQL refuses a room number that already exists (it is the PRIMARY KEY). */
    public void insert(Room r) throws SQLException {
        String sql = "INSERT INTO rooms (room_number, category, price_per_night, capacity, bed_type, "
                   + "size_sqft, view_type, amenities, description, photo) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            fill(ps, r);
            ps.executeUpdate();
        }
    }

    /** Saves changes to a room. Old bookings keep the price they were booked at. */
    public boolean update(Room r) throws SQLException {
        String sql = "UPDATE rooms SET category = ?, price_per_night = ?, capacity = ?, bed_type = ?, "
                   + "size_sqft = ?, view_type = ?, amenities = ?, description = ?, photo = ? WHERE room_number = ?";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, r.getType().name());
            ps.setDouble(2, r.getPricePerNight());
            ps.setInt(3, r.getCapacity());
            ps.setString(4, r.getBedType());
            ps.setInt(5, r.getSizeSqft());
            ps.setString(6, r.getView());
            ps.setString(7, r.getAmenities());
            ps.setString(8, r.getDescription());
            ps.setString(9, r.getPhoto());
            ps.setInt(10, r.getNumber());
            return ps.executeUpdate() == 1;
        }
    }

    /** Deletes a room. Only call it for a room with no bookings (the foreign key would refuse anyway). */
    public boolean delete(int number) throws SQLException {
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement("DELETE FROM rooms WHERE room_number = ?")) {
            ps.setInt(1, number);
            return ps.executeUpdate() == 1;
        }
    }

    /** How many bookings each room has ever had: {101=1, 102=1, 203=1...}. A LEFT JOIN keeps rooms with 0. */
    public Map<Integer, Integer> bookingCounts() throws SQLException {
        String sql = "SELECT r.room_number, COUNT(b.booking_id) AS total "
                   + "FROM rooms r LEFT JOIN bookings b ON b.room_number = r.room_number "
                   + "GROUP BY r.room_number";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql);
             ResultSet rs = ps.executeQuery()) {
            Map<Integer, Integer> counts = new HashMap<>();
            while (rs.next()) counts.put(rs.getInt("room_number"), rs.getInt("total"));
            return counts;
        }
    }

    private void fill(PreparedStatement ps, Room r) throws SQLException {
        ps.setInt(1, r.getNumber());
        ps.setString(2, r.getType().name());
        ps.setDouble(3, r.getPricePerNight());
        ps.setInt(4, r.getCapacity());
        ps.setString(5, r.getBedType());
        ps.setInt(6, r.getSizeSqft());
        ps.setString(7, r.getView());
        ps.setString(8, r.getAmenities());
        ps.setString(9, r.getDescription());
        ps.setString(10, r.getPhoto());
    }

    /** Turns the current row of a ResultSet into a Room. BookingDAO uses it too, for its JOIN. */
    static Room mapRoom(ResultSet rs) throws SQLException {
        return new Room(
                rs.getInt("room_number"),
                RoomType.valueOf(rs.getString("category")),
                rs.getDouble("price_per_night"),
                rs.getInt("capacity"),
                rs.getString("bed_type"),
                rs.getInt("size_sqft"),
                rs.getString("view_type"),
                rs.getString("amenities"),
                rs.getString("description"),
                rs.getString("photo"));
    }
}
