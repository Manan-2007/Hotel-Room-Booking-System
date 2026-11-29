import java.time.LocalDate;
import java.util.ArrayList;

/**
 * The manager's summary: revenue, cancellations, rooms in use tonight, and a breakdown by room type.
 * The totals use streams + lambdas: "take the bookings, keep these ones, then add up / count".
 */
public class Reports {

    public static void show(Hotel hotel) {
        ArrayList<Booking> all = hotel.getBookings();
        LocalDate today = LocalDate.now();

        // ---------- totals, with streams ----------
        long cancelled = all.stream().filter(b -> b.isCancelled()).count();
        long kept = all.size() - cancelled;

        double revenue = all.stream()
                .filter(b -> !b.isCancelled())      // ignore cancelled bookings
                .mapToDouble(b -> b.getTotal())     // turn each booking into its bill total
                .sum();                             // add them all up

        long busyTonight = all.stream()
                .filter(b -> b.overlaps(today, today.plusDays(1))) // someone is in the room tonight
                .count();

        Display.header("REPORTS  -  " + today);
        Display.line(String.format("Total revenue      : Rs. %,.2f  (excl. cancelled)", revenue));
        Display.line("Bookings           : " + kept + " active/completed, " + cancelled + " cancelled");
        Display.line("Rooms busy tonight : " + busyTonight + " of " + hotel.getRooms().size());
        Display.divider();

        // ---------- breakdown by room type, with simple loops ----------
        Display.line(String.format("%-8s %6s %10s %18s", "TYPE", "ROOMS", "BOOKINGS", "REVENUE (Rs.)"));
        Display.divider();
        for (RoomType type : RoomType.values()) {   // values() gives every constant of the enum
            int rooms = 0, bookings = 0;
            double money = 0;
            for (Room r : hotel.getRooms())
                if (r.getType() == type) rooms++;
            for (Booking b : all) {
                if (!b.isCancelled() && b.getRoom().getType() == type) {
                    bookings++;
                    money += b.getTotal();
                }
            }
            Display.line(String.format("%-8s %6d %10d %,18.2f", type, rooms, bookings, money));
        }
        Display.footer();
    }
}
