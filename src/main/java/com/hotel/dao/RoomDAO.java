package com.hotel.dao;

import com.hotel.model.Room;
import com.hotel.model.RoomType;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

/** Reads the rooms table. Rooms are added by database/hotel_booking.sql, so there is no insert here. */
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
                rs.getString("description"));
    }
}
