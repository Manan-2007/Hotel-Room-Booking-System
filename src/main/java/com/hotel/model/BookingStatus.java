package com.hotel.model;

/**
 * Where a booking is in its life:
 *
 *   BOOKED ──check in──> CHECKED_IN ──check out──> CHECKED_OUT
 *     │
 *     └──cancel──> CANCELLED
 *
 * Same names as the "status" column of the bookings table.
 */
public enum BookingStatus {
    BOOKED("Confirmed"),
    CHECKED_IN("Checked in"),
    CHECKED_OUT("Checked out"),
    CANCELLED("Cancelled");

    private final String label;

    BookingStatus(String label) {
        this.label = label;
    }

    public String getLabel() { return label; }

    /** Only these two hold the room. A cancelled or finished stay leaves it free for others. */
    public boolean holdsRoom() {
        return this == BOOKED || this == CHECKED_IN;
    }
}
