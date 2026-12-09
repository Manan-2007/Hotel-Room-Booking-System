package com.hotel.model;

/**
 * Someone who can log in: a customer (guest) or the front desk (admin).
 * One row of the users table. The object is kept in the HTTP session while they are logged in.
 */
public class User {

    /** CUSTOMER books rooms. ADMIN works at the front desk: checks guests in and out, sees every booking. */
    public enum Role { CUSTOMER, ADMIN }

    private int id;
    private final String name;
    private final String email;
    private final String phone;
    private final String idProof;
    private final Role role;
    private String passwordHash; // never the password itself; see util.PasswordUtil

    public User(int id, String name, String email, String phone, String idProof, Role role) {
        this.id = id;
        this.name = name;
        this.email = email;
        this.phone = phone;
        this.idProof = idProof;
        this.role = role;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public String getName() { return name; }
    public String getEmail() { return email; }
    public String getPhone() { return phone; }
    public String getIdProof() { return idProof; }
    public Role getRole() { return role; }
    public boolean isAdmin() { return role == Role.ADMIN; }

    public String getPasswordHash() { return passwordHash; }
    public void setPasswordHash(String passwordHash) { this.passwordHash = passwordHash; }

    /** "Manan Kochhar" gives "Manan", for the greeting in the menu bar. */
    public String getFirstName() {
        int space = name.indexOf(' ');
        return space == -1 ? name : name.substring(0, space);
    }

    /** Hides all but the last 4 characters, e.g. XXXXXXXX5474, so the full ID never shows on a bill. */
    public String getMaskedIdProof() {
        if (idProof.length() <= 4) return idProof;
        return "X".repeat(idProof.length() - 4) + idProof.substring(idProof.length() - 4);
    }
}
