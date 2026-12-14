package com.hotel.service;

import com.hotel.dao.BookingDAO;
import com.hotel.dao.DBConnection;
import com.hotel.dao.RoomDAO;
import com.hotel.model.Booking;
import com.hotel.model.BookingStatus;
import com.hotel.model.Room;
import com.hotel.model.User;

import java.sql.Connection;
import java.sql.SQLException;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * The hotel's rules: which rooms are free, booking, cancelling, check-in and check-out.
 * The servlets call this class; this class calls the DAOs for the SQL.
 * When a rule is broken it throws a BookingException whose message is shown on the page.
 */
public class BookingService {
    public static final int MAX_NIGHTS = 30;      // longest single stay
    public static final int MAX_DAYS_AHEAD = 365; // how far ahead you can book

    private final RoomDAO roomDAO = new RoomDAO();
    private final BookingDAO bookingDAO = new BookingDAO();

    /** Checks the dates someone picked. Throws BookingException with the reason if they're wrong. */
    public static void checkDates(LocalDate in, LocalDate out) throws BookingException {
        LocalDate today = LocalDate.now();
        if (in.isBefore(today))
            throw new BookingException("Check-in can't be in the past.");
        if (!out.isAfter(in))
            throw new BookingException("Check-out must be at least one day after check-in.");
        if (in.isAfter(today.plusDays(MAX_DAYS_AHEAD)))
            throw new BookingException("Rooms can be booked up to one year ahead.");
        if (ChronoUnit.DAYS.between(in, out) > MAX_NIGHTS)
            throw new BookingException("One booking can be at most " + MAX_NIGHTS + " nights.");
    }

    /**
     * Numbers of the rooms that are taken on at least one night between in and out.
     * A HashSet makes "is room 301 taken?" a single quick lookup.
     */
    public Set<Integer> takenRooms(LocalDate in, LocalDate out) throws SQLException {
        Set<Integer> taken = new HashSet<>();
        for (Booking b : bookingDAO.findActive())
            if (b.overlaps(in, out)) taken.add(b.getRoom().getNumber());
        return taken;
    }

    /**
     * Books a room after checking every rule. The check and the INSERT run in one
     * transaction, with the room's row locked, so two people can't book the same nights.
     */
    public Booking book(User guest, int roomNumber, LocalDate in, LocalDate out, int guests)
            throws BookingException, SQLException {
        checkDates(in, out);
        Room room = roomDAO.findByNumber(roomNumber);
        if (room == null)
            throw new BookingException("There is no room " + roomNumber + ".");
        if (guests < 1 || guests > room.getCapacity())
            throw new BookingException("Room " + roomNumber + " is for " + room.getCapacity()
                    + (room.getCapacity() == 1 ? " guest" : " guests") + " at most.");

        Booking booking = new Booking(guest, room, in, out, guests);

        try (Connection con = DBConnection.getConnection()) {
            con.setAutoCommit(false);              // start a transaction
            try {
                bookingDAO.lockRoom(con, roomNumber);
                for (Booking other : bookingDAO.findActiveForRoom(con, roomNumber)) {
                    if (other.overlaps(in, out))
                        throw new BookingException("Room " + roomNumber + " is already booked on some of those nights. "
                                + "Pick another room or other dates.");
                }
                booking.setId(bookingDAO.insert(con, booking));
                con.commit();                      // save the booking and release the lock
            } catch (BookingException | SQLException e) {
                con.rollback();                    // undo everything since setAutoCommit(false)
                throw e;
            }
        }
        return booking;
    }

    /** A guest cancels their own booking (the front desk can cancel any). */
    public void cancel(int bookingId, User user) throws BookingException, SQLException {
        Booking b = bookingDAO.findById(bookingId);
        if (b == null || (!user.isAdmin() && b.getGuest().getId() != user.getId()))
            throw new BookingException("No booking found with ID " + bookingId + ".");
        if (b.getStatus() == BookingStatus.CANCELLED)
            throw new BookingException("Booking " + bookingId + " is already cancelled.");
        if (b.getStatus() != BookingStatus.BOOKED)
            throw new BookingException("Booking " + bookingId + " is " + b.getStatusLabel().toLowerCase()
                    + ", so it can't be cancelled.");
        if (!b.canCancel())
            throw new BookingException("Bookings can be cancelled until the day before check-in.");
        change(b, BookingStatus.CANCELLED);
    }

    /**
     * A guest moves their stay to new dates or changes the number of guests, until the day before
     * check-in. Same room, same price per night; the total is worked out again. Like book(), the
     * clash check and the UPDATE run in one transaction with the room locked.
     */
    public Booking changeStay(int bookingId, User user, LocalDate in, LocalDate out, int guests)
            throws BookingException, SQLException {
        Booking old = bookingDAO.findById(bookingId);
        if (old == null || (!user.isAdmin() && old.getGuest().getId() != user.getId()))
            throw new BookingException("No booking found with ID " + bookingId + ".");
        if (!old.canChange())
            throw new BookingException("Bookings can be changed until the day before check-in.");
        checkDates(in, out);
        Room room = old.getRoom();
        if (guests < 1 || guests > room.getCapacity())
            throw new BookingException("Room " + room.getNumber() + " is for " + room.getCapacity()
                    + (room.getCapacity() == 1 ? " guest" : " guests") + " at most.");

        // the same room and price, with the new dates; getTotal() works out the new bill
        Booking changed = new Booking(old.getGuest(), room, in, out, guests, old.getPricePerNight());
        changed.setId(bookingId);
        changed.setBookedAt(old.getBookedAt());

        try (Connection con = DBConnection.getConnection()) {
            con.setAutoCommit(false);
            try {
                bookingDAO.lockRoom(con, room.getNumber());
                for (Booking other : bookingDAO.findActiveForRoom(con, room.getNumber())) {
                    if (other.getId() != bookingId && other.overlaps(in, out))
                        throw new BookingException("Room " + room.getNumber() + " is already booked on some of "
                                + "those nights. Pick other dates.");
                }
                bookingDAO.updateStay(con, bookingId, in, out, guests, changed.getTotal());
                con.commit();
            } catch (BookingException | SQLException e) {
                con.rollback();
                throw e;
            }
        }
        return changed;
    }

    /** Front desk: the guest has arrived. */
    public Booking checkIn(int bookingId) throws BookingException, SQLException {
        Booking b = find(bookingId);
        if (b.getStatus() == BookingStatus.CHECKED_IN)
            throw new BookingException(b.getGuest().getName() + " is already checked in.");
        if (b.getStatus() != BookingStatus.BOOKED)
            throw new BookingException("Booking " + bookingId + " is " + b.getStatusLabel().toLowerCase()
                    + ", so it can't be checked in.");
        if (LocalDate.now().isBefore(b.getCheckIn()))
            throw new BookingException("Booking " + bookingId + " starts on " + b.getCheckInText()
                    + ". The guest can check in from that day.");
        if (!b.canCheckIn())
            throw new BookingException("The dates of booking " + bookingId + " have passed.");
        change(b, BookingStatus.CHECKED_IN);
        return b;
    }

    /** Front desk: the guest pays the bill and leaves. The room is free again from now. */
    public Booking checkOut(int bookingId) throws BookingException, SQLException {
        Booking b = find(bookingId);
        if (b.getStatus() == BookingStatus.CHECKED_OUT)
            throw new BookingException(b.getGuest().getName() + " has already checked out.");
        if (!b.canCheckOut())
            throw new BookingException("Booking " + bookingId + " is " + b.getStatusLabel().toLowerCase()
                    + ". Only guests who have checked in can check out.");
        change(b, BookingStatus.CHECKED_OUT);
        return b;
    }

    // ---------- helpers ----------

    private Booking find(int bookingId) throws BookingException, SQLException {
        Booking b = bookingDAO.findById(bookingId);
        if (b == null) throw new BookingException("No booking found with ID " + bookingId + ".");
        return b;
    }

    private void change(Booking b, BookingStatus to) throws BookingException, SQLException {
        if (!bookingDAO.changeStatus(b.getId(), b.getStatus(), to))
            throw new BookingException("Booking " + b.getId() + " was changed by someone else. Reload the page and try again.");
        b.setStatus(to);
    }
}
