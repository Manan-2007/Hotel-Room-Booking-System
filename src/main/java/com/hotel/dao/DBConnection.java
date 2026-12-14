package com.hotel.dao;

import java.io.IOException;
import java.io.InputStream;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.Properties;

/**
 * Opens connections to MySQL.
 *
 * The address, user name and password are read from src/main/resources/db.properties.
 * That file is NOT in git (it holds a password): copy db.properties.example to db.properties
 * and fill it in. Environment variables HOTEL_DB_URL, HOTEL_DB_USER and HOTEL_DB_PASSWORD,
 * if set, win over the file.
 *
 * Every DAO method opens a connection in a try-with-resources block, which closes it again
 * as soon as the method is done, even if an exception is thrown.
 */
public class DBConnection {
    private static final Properties CONFIG = new Properties();

    // a static block runs once, the first time the class is used
    static {
        try (InputStream in = DBConnection.class.getClassLoader().getResourceAsStream("db.properties")) {
            if (in != null) CONFIG.load(in);
            // registers the MySQL driver with DriverManager (needed inside Tomcat)
            Class.forName("com.mysql.cj.jdbc.Driver");
        } catch (IOException | ClassNotFoundException e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    private DBConnection() { }

    public static Connection getConnection() throws SQLException {
        String url = setting("HOTEL_DB_URL", "db.url");
        String user = setting("HOTEL_DB_USER", "db.user");
        String password = setting("HOTEL_DB_PASSWORD", "db.password");
        if (url == null || user == null || password == null)
            throw new SQLException("Database settings are missing. Copy src/main/resources/db.properties.example "
                    + "to db.properties and fill in the MySQL user and password.");
        return DriverManager.getConnection(url, user, password);
    }

    /** The environment variable if it is set, otherwise the value from db.properties. */
    private static String setting(String envName, String key) {
        String fromEnv = System.getenv(envName);
        return (fromEnv != null && !fromEnv.isBlank()) ? fromEnv : CONFIG.getProperty(key);
    }
}
