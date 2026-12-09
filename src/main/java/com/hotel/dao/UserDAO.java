package com.hotel.dao;

import com.hotel.model.User;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * DAO = Data Access Object: the only class that runs SQL on the users table.
 * Every query uses a PreparedStatement with ? placeholders, so typed text can never
 * change the SQL itself (no SQL injection).
 */
public class UserDAO {

    /** Finds the user with this email, including their password hash. null if there is none. */
    public User findByEmail(String email) throws SQLException {
        String sql = "SELECT * FROM users WHERE email = ?";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, email);
            try (ResultSet rs = ps.executeQuery()) {
                if (!rs.next()) return null;
                User user = mapUser(rs);
                user.setPasswordHash(rs.getString("password_hash"));
                return user;
            }
        }
    }

    public boolean emailExists(String email) throws SQLException {
        String sql = "SELECT 1 FROM users WHERE email = ?";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql)) {
            ps.setString(1, email);
            try (ResultSet rs = ps.executeQuery()) {
                return rs.next();
            }
        }
    }

    /** Saves a new customer and returns the user_id MySQL gave them (AUTO_INCREMENT). */
    public int insert(User user) throws SQLException {
        String sql = "INSERT INTO users (full_name, email, phone, id_proof, password_hash, role) "
                   + "VALUES (?, ?, ?, ?, ?, ?)";
        try (Connection con = DBConnection.getConnection();
             PreparedStatement ps = con.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            ps.setString(1, user.getName());
            ps.setString(2, user.getEmail());
            ps.setString(3, user.getPhone());
            ps.setString(4, user.getIdProof());
            ps.setString(5, user.getPasswordHash());
            ps.setString(6, user.getRole().name());
            ps.executeUpdate();
            try (ResultSet keys = ps.getGeneratedKeys()) {
                keys.next();
                return keys.getInt(1);
            }
        }
    }

    /** Turns the current row of a ResultSet into a User. BookingDAO uses it too, for its JOIN. */
    static User mapUser(ResultSet rs) throws SQLException {
        return new User(
                rs.getInt("user_id"),
                rs.getString("full_name"),
                rs.getString("email"),
                rs.getString("phone"),
                rs.getString("id_proof"),
                User.Role.valueOf(rs.getString("role")));
    }
}
