/**
 * Our own exception for "this booking can't be done" - a past date, a room that is
 * already taken, a booking that can't be cancelled, and so on.
 *
 * It extends Exception, so it is a CHECKED exception: the compiler forces every caller
 * of Hotel.book() and Hotel.cancel() to handle it with try/catch.
 */
public class BookingException extends Exception {
    public BookingException(String message) {
        super(message); // pass the message up to the Exception class, so getMessage() returns it
    }
}
