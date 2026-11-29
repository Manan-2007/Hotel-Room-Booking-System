import java.io.IOException;
import java.time.LocalDate;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;

/**
 * The heart of the system: the list of rooms, the bookings, and the rules
 * for checking availability, booking and cancelling.
 */
public class Hotel {
    // ArrayList: rooms are always shown in order, one after another
    private final ArrayList<Room> rooms = new ArrayList<>();
    // HashMap: find any booking straight from its ID (key = booking ID, value = the Booking)
    private final HashMap<Integer, Booking> bookings = new HashMap<>();
    private int nextId = 1001; // booking IDs start at 1001

    public static final int MAX_NIGHTS = 30;      // longest single stay
    public static final int MAX_DAYS_AHEAD = 365; // how far ahead you can book

    public Hotel() {
        // 10 rooms: the first digit is the floor
        rooms.add(new Room(101, RoomType.SINGLE));
        rooms.add(new Room(102, RoomType.SINGLE));
        rooms.add(new Room(103, RoomType.SINGLE));
        rooms.add(new Room(201, RoomType.DOUBLE));
        rooms.add(new Room(202, RoomType.DOUBLE));
        rooms.add(new Room(203, RoomType.DOUBLE));
        rooms.add(new Room(204, RoomType.DOUBLE));
        rooms.add(new Room(301, RoomType.DELUXE));
        rooms.add(new Room(302, RoomType.DELUXE));
        rooms.add(new Room(401, RoomType.SUITE));

        // load saved bookings, and carry on numbering after the highest saved ID
        for (Booking b : FileManager.load(this)) {
            if (bookings.containsKey(b.getId())) {
                Display.error("Skipped a second booking with the same ID " + b.getId());
                continue;
            }
            // a hand-edited file could double-book a room; keep the first booking, skip the clash
            if (!b.isCancelled() && !isAvailable(b.getRoom(), b.getCheckIn(), b.getCheckOut())) {
                Display.error("Skipped booking " + b.getId() + ": room " + b.getRoom().getNumber() + " is already booked then");
                continue;
            }
            bookings.put(b.getId(), b);
            nextId = Math.max(nextId, b.getId() + 1);
        }
    }

    public ArrayList<Room> getRooms() { return rooms; }

    /** All bookings, sorted by check-in date (earliest first). */
    public ArrayList<Booking> getBookings() {
        ArrayList<Booking> list = new ArrayList<>(bookings.values());
        list.sort(Comparator.comparing(Booking::getCheckIn).thenComparing(Booking::getId));
        return list;
    }

    public Room findRoom(int number) {
        for (Room r : rooms)
            if (r.getNumber() == number) return r;
        return null;
    }

    public Booking findBooking(int id) {
        return bookings.get(id); // null if there is no such booking
    }

    /** A room is free if none of its bookings overlaps these dates. */
    public boolean isAvailable(Room room, LocalDate in, LocalDate out) {
        for (Booking b : bookings.values())
            if (b.getRoom() == room && b.overlaps(in, out)) return false;
        return true;
    }

    public ArrayList<Room> availableRooms(LocalDate in, LocalDate out) {
        ArrayList<Room> free = new ArrayList<>();
        for (Room r : rooms)
            if (isAvailable(r, in, out)) free.add(r);
        return free;
    }

    /** Checks the dates the user typed. Throws BookingException with the reason if they're wrong. */
    public static void checkDates(LocalDate in, LocalDate out) throws BookingException {
        if (in.isBefore(LocalDate.now()))
            throw new BookingException("Check-in date cannot be in the past.");
        if (!out.isAfter(in))
            throw new BookingException("Check-out must be at least one day after check-in.");
        if (in.isAfter(LocalDate.now().plusDays(MAX_DAYS_AHEAD)))
            throw new BookingException("Bookings can only be made up to one year ahead.");
        if (ChronoUnit.DAYS.between(in, out) > MAX_NIGHTS)
            throw new BookingException("One booking can be at most " + MAX_NIGHTS + " nights.");
    }

    /** Makes a booking after checking every rule. */
    public Booking book(Customer customer, Room room, LocalDate in, LocalDate out) throws BookingException {
        checkDates(in, out);
        if (!isAvailable(room, in, out))
            throw new BookingException("Room " + room.getNumber() + " is already booked on some of those nights.");

        Booking b = new Booking(nextId, customer, room, in, out);
        nextId++;
        bookings.put(b.getId(), b);
        return b;
    }

    /** Cancels a booking. Only stays that haven't started yet can be cancelled. */
    public void cancel(int id) throws BookingException {
        Booking b = bookings.get(id);
        if (b == null)
            throw new BookingException("No booking found with ID " + id + ".");
        if (b.isCancelled())
            throw new BookingException("Booking " + id + " is already cancelled.");
        if (!b.getCheckIn().isAfter(LocalDate.now()))
            throw new BookingException("Only upcoming bookings can be cancelled. This one is " + b.getStatus() + ".");
        b.cancel();
    }

    /** Writes all bookings to bookings.txt. */
    public void save() throws IOException {
        FileManager.save(getBookings());
    }
}
