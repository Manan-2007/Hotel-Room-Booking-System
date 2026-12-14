package com.hotel.tools;

import com.hotel.dao.DBConnection;

import java.sql.Connection;
import java.sql.DatabaseMetaData;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

/**
 * A small program to show JDBC working on its own, without Tomcat.
 * Run it with:   ./mvnw -q compile exec:java
 *
 * It connects with the same settings as the website (db.properties), prints which MySQL server
 * it reached, counts the rows in each table and lists the confirmed bookings with a JOIN.
 */
public class JdbcCheck {

    public static void main(String[] args) {
        // try-with-resources closes the connection at the end, even if a query fails
        try (Connection con = DBConnection.getConnection()) {
            DatabaseMetaData meta = con.getMetaData();
            System.out.println("Connected with JDBC");
            System.out.println("  Server : " + meta.getDatabaseProductName() + " " + meta.getDatabaseProductVersion());
            System.out.println("  Driver : " + meta.getDriverName() + " " + meta.getDriverVersion());
            System.out.println("  URL    : " + meta.getURL());
            System.out.println("  User   : " + meta.getUserName());

            // a plain Statement is fine here: the table names are fixed in the code, nothing is typed in
            System.out.println("\nRows in each table");
            try (Statement st = con.createStatement()) {
                for (String table : new String[]{"users", "rooms", "bookings"}) {
                    try (ResultSet rs = st.executeQuery("SELECT COUNT(*) FROM " + table)) {
                        rs.next();
                        System.out.printf("  %-9s %d%n", table, rs.getInt(1));
                    }
                }
            }

            // a PreparedStatement with a ? placeholder, and a JOIN across all three tables
            System.out.println("\nConfirmed bookings (status = BOOKED)");
            String sql = "SELECT b.booking_id, u.full_name, r.room_number, r.category, b.check_in, b.check_out, b.total_amount "
                       + "FROM bookings b JOIN users u ON u.user_id = b.user_id JOIN rooms r ON r.room_number = b.room_number "
                       + "WHERE b.status = ? ORDER BY b.check_in";
            try (PreparedStatement ps = con.prepareStatement(sql)) {
                ps.setString(1, "BOOKED");
                try (ResultSet rs = ps.executeQuery()) {
                    while (rs.next()) {
                        System.out.printf("  #%d  %-16s room %d (%s)  %s to %s  Rs. %,.2f%n",
                                rs.getInt("booking_id"), rs.getString("full_name"), rs.getInt("room_number"),
                                rs.getString("category"), rs.getDate("check_in"), rs.getDate("check_out"),
                                rs.getDouble("total_amount"));
                    }
                }
            }
        } catch (SQLException e) {
            System.out.println("Could not use the database: " + e.getMessage());
            System.exit(1);
        }
    }
}
