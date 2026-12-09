package com.hotel.dao;

import java.io.IOException;
import java.io.InputStream;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.Properties;

/**
 * Opens connections to MySQL. The address, user name and password come from
 * src/main/resources/db.properties, so they can be changed without touching the code.
 *
 * Every DAO method opens a connection in a try-with-resources block, which closes it again
 * as soon as the method is done, even if an exception is thrown.
 */
public class DBConnection {
    private static final Properties CONFIG = new Properties();

    // a static block runs once, the first time the class is used
    static {
        try (InputStream in = DBConnection.class.getClassLoader().getResourceAsStream("db.properties")) {
            if (in == null) throw new IllegalStateException("db.properties was not found on the classpath");
            CONFIG.load(in);
            // registers the MySQL driver with DriverManager (needed inside Tomcat)
            Class.forName("com.mysql.cj.jdbc.Driver");
        } catch (IOException | ClassNotFoundException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    private DBConnection() { }

    public static Connection getConnection() throws SQLException {
        return DriverManager.getConnection(
                CONFIG.getProperty("db.url"),
                CONFIG.getProperty("db.user"),
                CONFIG.getProperty("db.password"));
    }
}
