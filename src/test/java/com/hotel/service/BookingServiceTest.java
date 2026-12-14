package com.hotel.service;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

/** Unit tests for the date rules (BookingService.checkDates is static, so no database is needed). */
class BookingServiceTest {
    private static final LocalDate TODAY = LocalDate.now();

    @Test
    void normalStayIsAccepted() {
        assertDoesNotThrow(() -> BookingService.checkDates(TODAY.plusDays(1), TODAY.plusDays(3)));
    }

    @Test
    void checkInTodayIsAccepted() {
        assertDoesNotThrow(() -> BookingService.checkDates(TODAY, TODAY.plusDays(1)));
    }

    @Test
    void pastCheckInIsRefused() {
        BookingException e = assertThrows(BookingException.class,
                () -> BookingService.checkDates(TODAY.minusDays(1), TODAY.plusDays(1)));
        assertEquals("Check-in can't be in the past.", e.getMessage());
    }

    @Test
    void checkOutMustBeAfterCheckIn() {
        assertThrows(BookingException.class, () -> BookingService.checkDates(TODAY.plusDays(2), TODAY.plusDays(2)));
        assertThrows(BookingException.class, () -> BookingService.checkDates(TODAY.plusDays(3), TODAY.plusDays(2)));
    }

    @Test
    void moreThanThirtyNightsIsRefused() {
        assertThrows(BookingException.class, () -> BookingService.checkDates(TODAY.plusDays(1), TODAY.plusDays(32)));
        assertDoesNotThrow(() -> BookingService.checkDates(TODAY.plusDays(1), TODAY.plusDays(31)));
    }

    @Test
    void moreThanAYearAheadIsRefused() {
        assertThrows(BookingException.class,
                () -> BookingService.checkDates(TODAY.plusDays(366), TODAY.plusDays(368)));
    }
}
