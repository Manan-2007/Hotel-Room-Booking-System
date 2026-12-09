package com.hotel.util;

/**
 * Checks for what people type into the forms. The browser checks too (required, type="email"...),
 * but anyone can skip the browser, so the server always checks again.
 */
public class Validator {

    private Validator() { } // only static methods, so no objects of this class

    /** Letters, spaces, dots and apostrophes, 2 to 60 characters. */
    public static boolean isValidName(String s) {
        return s != null && s.matches("[A-Za-z][A-Za-z .']{1,59}");
    }

    /** An Indian mobile number: 10 digits, starting with 6, 7, 8 or 9. */
    public static boolean isValidPhone(String s) {
        return s != null && s.matches("[6-9][0-9]{9}");
    }

    /** something@something.something, no spaces, at most 100 characters. */
    public static boolean isValidEmail(String s) {
        return s != null && s.length() <= 100 && s.matches("[^@\\s]+@[^@\\s]+\\.[^@\\s]+");
    }

    /** 6 to 20 letters or digits (Aadhaar, passport, licence...). At least 6, so masking always hides some of it. */
    public static boolean isValidIdProof(String s) {
        return s != null && s.matches("[A-Za-z0-9]{6,20}");
    }

    public static boolean isValidPassword(String s) {
        return s != null && s.length() >= 6 && s.length() <= 64;
    }

    /** Trims spaces from both ends, and turns a missing value into "". */
    public static String clean(String s) {
        return s == null ? "" : s.trim();
    }
}
