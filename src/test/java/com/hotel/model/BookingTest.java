package com.hotel.model;

import org.junit.jupiter.api.Test;

import java.time.LocalDate;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

/** Unit tests for the bill and the double-booking rule in Booking. No database needed. */
class BookingTest {
    private static final LocalDate DAY = LocalDate.now().plusDays(10);

    private static Room room(RoomType type, double price) {
        return new Room(301, type, price, 3, "King bed", 340, "Valley", "Wi-Fi", "Test room", "deluxe-1");
    }

    private static Booking booking(double price, LocalDate in, LocalDate out) {
        return new Booking(null, room(RoomType.DELUXE, price), in, out, 2);
    }

    @Test
    void nightsDoNotCountTheCheckOutDay() {
        assertEquals(2, booking(4000, DAY, DAY.plusDays(2)).getNights());
    }

    @Test
    void gstIsFivePercentUpTo7500() {
        Booking b = booking(4000, DAY, DAY.plusDays(2));
        assertEquals(8000.0, b.getSubtotal(), 0.001);
        assertEquals(400.0, b.getGst(), 0.001);
        assertEquals(8400.0, b.getTotal(), 0.001);
        assertEquals(5, b.getGstPercent());
    }

    @Test
    void gstIsFivePercentAtExactly7500() {
        assertEquals(0.05, Booking.gstRateFor(7500), 0.0001);
    }

    @Test
    void gstIsEighteenPercentAbove7500() {
        Booking suite = booking(9000, DAY, DAY.plusDays(2));
        assertEquals(18, suite.getGstPercent());
        assertEquals(21240.0, suite.getTotal(), 0.001);
    }

    @Test
    void staysThatShareANightOverlap() {
        Booking b = booking(4000, DAY, DAY.plusDays(3));
        assertTrue(b.overlaps(DAY.plusDays(1), DAY.plusDays(2)));   // inside
        assertTrue(b.overlaps(DAY.minusDays(1), DAY.plusDays(1)));  // starts before, ends during
        assertTrue(b.overlaps(DAY.minusDays(2), DAY.plusDays(5)));  // covers the whole stay
    }

    @Test
    void newGuestCanArriveOnTheDayTheLastOneLeaves() {
        Booking b = booking(4000, DAY, DAY.plusDays(3));
        assertFalse(b.overlaps(DAY.plusDays(3), DAY.plusDays(5)));
        assertFalse(b.overlaps(DAY.minusDays(2), DAY));
    }

    @Test
    void cancelledBookingsNeverBlockTheRoom() {
        Booking b = booking(4000, DAY, DAY.plusDays(3));
        b.setStatus(BookingStatus.CANCELLED);
        assertFalse(b.overlaps(DAY, DAY.plusDays(3)));
    }

    @Test
    void upcomingBookingsCanBeCancelledOrChanged() {
        Booking b = booking(4000, DAY, DAY.plusDays(2));
        assertTrue(b.canCancel());
        assertTrue(b.canChange());
    }

    @Test
    void aStayThatStartsTodayCannotBeCancelledButCanBeCheckedIn() {
        LocalDate today = LocalDate.now();
        Booking b = booking(4000, today, today.plusDays(2));
        assertFalse(b.canCancel());
        assertTrue(b.canCheckIn());
    }

    @Test
    void onlyCheckedInGuestsCanCheckOut() {
        Booking b = booking(4000, DAY, DAY.plusDays(2));
        assertFalse(b.canCheckOut());
        b.setStatus(BookingStatus.CHECKED_IN);
        assertTrue(b.canCheckOut());
    }
}
