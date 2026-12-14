package com.hotel.util;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Unit tests for the form checks and the password hashing. */
class ValidatorTest {

    @Test
    void phoneMustBeAnIndianMobileNumber() {
        assertTrue(Validator.isValidPhone("9876543210"));
        assertFalse(Validator.isValidPhone("1234567890"));   // starts with 1
        assertFalse(Validator.isValidPhone("98765"));        // too short
        assertFalse(Validator.isValidPhone(null));
    }

    @Test
    void emailNeedsAnAtSignAndADot() {
        assertTrue(Validator.isValidEmail("guest@example.com"));
        assertFalse(Validator.isValidEmail("guest.example.com"));
        assertFalse(Validator.isValidEmail("guest@example"));
    }

    @Test
    void namesAreLettersAndSpaces() {
        assertTrue(Validator.isValidName("Arshpreet Kaur"));
        assertFalse(Validator.isValidName("A"));
        assertFalse(Validator.isValidName("<script>"));
    }

    @Test
    void idProofIsSixToTwentyLettersOrDigits() {
        assertTrue(Validator.isValidIdProof("P1234567"));
        assertFalse(Validator.isValidIdProof("12345"));
        assertFalse(Validator.isValidIdProof("AB 1234567"));
    }

    @Test
    void passwordHashMatchesOnlyTheRightPassword() {
        String stored = PasswordUtil.hash("correct horse");
        assertTrue(PasswordUtil.matches("correct horse", stored));
        assertFalse(PasswordUtil.matches("wrong horse", stored));
    }

    @Test
    void samePasswordGetsADifferentHashEachTime() {
        // a new random salt every time
        assertNotEquals(PasswordUtil.hash("secret1"), PasswordUtil.hash("secret1"));
    }

    @Test
    void storedHashIsSaltColonHash() {
        assertEquals(2, PasswordUtil.hash("secret1").split(":").length);
    }
}
