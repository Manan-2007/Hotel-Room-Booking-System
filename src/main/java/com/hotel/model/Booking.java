package com.hotel.model;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;

/** One reservation: which guest, which room, from when to when, and the bill. One row of the bookings table. */
public class Booking {
    // GST on hotel rooms in India: 5% if the room costs up to Rs. 7,500 a night, 18% above that
    public static final double GST_LIMIT = 7500;
    public static final double GST_LOW = 0.05;
    public static final double GST_HIGH = 0.18;

    private static final DateTimeFormatter DAY = DateTimeFormatter.ofPattern("EEE, d MMM yyyy");
    private static final DateTimeFormatter DAY_TIME = DateTimeFormatter.ofPattern("d MMM yyyy, h:mm a");
    private static final DateTimeFormatter SHORT = DateTimeFormatter.ofPattern("EEE, d MMM");

    private int id;
    private final User guest;
    private final Room room;
    private final LocalDate checkIn;
    private final LocalDate checkOut;
    private final int guests;
    private final double pricePerNight; // the room's price on the day it was booked
    private BookingStatus status = BookingStatus.BOOKED;
    private LocalDateTime bookedAt;
    private LocalDateTime checkedInAt;
    private LocalDateTime checkedOutAt;
    private LocalDateTime cancelledAt;

    /** A new booking: the price is copied from the room, so a later price change doesn't alter this bill. */
    public Booking(User guest, Room room, LocalDate checkIn, LocalDate checkOut, int guests) {
        this(guest, room, checkIn, checkOut, guests, room.getPricePerNight());
    }

    /** A booking read back from the database, with the price that was saved with it. */
    public Booking(User guest, Room room, LocalDate checkIn, LocalDate checkOut, int guests, double pricePerNight) {
        this.guest = guest;
        this.room = room;
        this.checkIn = checkIn;
        this.checkOut = checkOut;
        this.guests = guests;
        this.pricePerNight = pricePerNight;
    }

    public int getId() { return id; }
    public void setId(int id) { this.id = id; }
    public User getGuest() { return guest; }
    public Room getRoom() { return room; }
    public LocalDate getCheckIn() { return checkIn; }
    public LocalDate getCheckOut() { return checkOut; }
    public int getGuests() { return guests; }
    public double getPricePerNight() { return pricePerNight; }
    public BookingStatus getStatus() { return status; }
    public void setStatus(BookingStatus status) { this.status = status; }
    public LocalDateTime getBookedAt() { return bookedAt; }
    public void setBookedAt(LocalDateTime t) { this.bookedAt = t; }
    public LocalDateTime getCheckedInAt() { return checkedInAt; }
    public void setCheckedInAt(LocalDateTime t) { this.checkedInAt = t; }
    public LocalDateTime getCheckedOutAt() { return checkedOutAt; }
    public void setCheckedOutAt(LocalDateTime t) { this.checkedOutAt = t; }
    public LocalDateTime getCancelledAt() { return cancelledAt; }
    public void setCancelledAt(LocalDateTime t) { this.cancelledAt = t; }

    // ---------- the bill ----------

    /** Nights stayed. The check-out day itself is not charged. */
    public long getNights() { return ChronoUnit.DAYS.between(checkIn, checkOut); }

    public double getSubtotal() { return getNights() * pricePerNight; }

    public static double gstRateFor(double pricePerNight) {
        return pricePerNight <= GST_LIMIT ? GST_LOW : GST_HIGH;
    }

    public double getGstRate() { return gstRateFor(pricePerNight); }

    /** 5 or 18, for showing "GST 5%" on the bill. */
    public int getGstPercent() { return (int) Math.round(getGstRate() * 100); }

    public double getGst() { return getSubtotal() * getGstRate(); }

    public double getTotal() { return getSubtotal() + getGst(); }

    // ---------- rules ----------

    /**
     * Does this booking hold the room on any night between in and out?
     * Two stays clash when each one starts before the other one ends,
     * so a new guest can arrive on the day the last one leaves.
     */
    public boolean overlaps(LocalDate in, LocalDate out) {
        return status.holdsRoom() && in.isBefore(checkOut) && checkIn.isBefore(out);
    }

    /** Guests can cancel until the day before check-in. */
    public boolean canCancel() {
        return status == BookingStatus.BOOKED && checkIn.isAfter(LocalDate.now());
    }

    /** Changing the dates or the number of guests follows the same rule as cancelling. */
    public boolean canChange() {
        return canCancel();
    }

    /** The front desk can check a guest in from the check-in date until the last night. */
    public boolean canCheckIn() {
        LocalDate today = LocalDate.now();
        return status == BookingStatus.BOOKED && !today.isBefore(checkIn) && today.isBefore(checkOut);
    }

    public boolean canCheckOut() {
        return status == BookingStatus.CHECKED_IN;
    }

    /** A checked-in guest whose check-out day is today (or has passed). */
    public boolean isDueOut() {
        return status == BookingStatus.CHECKED_IN && !checkOut.isAfter(LocalDate.now());
    }

    /** Confirmed, Checked in, Checked out, Cancelled, or No-show for a confirmed stay whose dates have passed. */
    public String getStatusLabel() {
        if (status == BookingStatus.BOOKED && !checkOut.isAfter(LocalDate.now())) return "No-show";
        return status.getLabel();
    }

    /** booked, checked_in... used as a CSS class to colour the status badge. */
    public String getStatusCss() {
        return status.name().toLowerCase();
    }

    // ---------- dates as text for the pages ----------

    public String getCheckInText() { return checkIn.format(DAY); }
    public String getCheckOutText() { return checkOut.format(DAY); }
    public String getCheckInShort() { return checkIn.format(SHORT); }
    public String getCheckOutShort() { return checkOut.format(SHORT); }
    public String getBookedAtText() { return format(bookedAt); }
    public String getCheckedInAtText() { return format(checkedInAt); }
    public String getCheckedOutAtText() { return format(checkedOutAt); }
    public String getCancelledAtText() { return format(cancelledAt); }

    private static String format(LocalDateTime t) {
        return t == null ? null : t.format(DAY_TIME);
    }
}
