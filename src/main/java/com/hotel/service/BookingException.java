package com.hotel.service;

/**
 * Our own exception for "this can't be done": a past date, a room that is already taken,
 * a booking that can't be cancelled any more, and so on. The message is shown to the user.
 *
 * It extends Exception, so it is a CHECKED exception: the compiler forces every caller
 * of BookingService.book(), cancel(), checkIn() and checkOut() to handle it.
 */
public class BookingException extends Exception {
    public BookingException(String message) {
        super(message); // pass the message up to the Exception class, so getMessage() returns it
    }
}
