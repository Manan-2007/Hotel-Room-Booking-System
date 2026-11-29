import java.time.LocalDate;
import java.time.temporal.ChronoUnit;

/** One reservation: which customer, which room, and from when to when. */
public class Booking {
    // GST on hotel rooms in India: 5% if the room costs up to Rs. 7,500 a night, 18% above that
    public static final double GST_LIMIT = 7500;
    public static final double GST_LOW = 0.05;
    public static final double GST_HIGH = 0.18;

    private final int id;
    private final Customer customer;
    private final Room room;
    private final LocalDate checkIn;
    private final LocalDate checkOut;
    private boolean cancelled; // the only field that can change after booking

    public Booking(int id, Customer customer, Room room, LocalDate checkIn, LocalDate checkOut) {
        this.id = id;
        this.customer = customer;
        this.room = room;
        this.checkIn = checkIn;
        this.checkOut = checkOut;
    }

    public int getId() { return id; }
    public Customer getCustomer() { return customer; }
    public Room getRoom() { return room; }
    public LocalDate getCheckIn() { return checkIn; }
    public LocalDate getCheckOut() { return checkOut; }
    public boolean isCancelled() { return cancelled; }
    public void cancel() { cancelled = true; }

    // ---------- the bill ----------

    /** Nights stayed. The check-out day itself is not charged. */
    public long getNights() { return ChronoUnit.DAYS.between(checkIn, checkOut); }

    public double getSubtotal() { return getNights() * room.getPricePerNight(); }

    public double getGstRate() {
        return room.getPricePerNight() <= GST_LIMIT ? GST_LOW : GST_HIGH;
    }

    public double getGst() { return getSubtotal() * getGstRate(); }

    public double getTotal() { return getSubtotal() + getGst(); }

    // ---------- rules ----------

    /**
     * Does this booking hold the room on any night between in and out?
     * Two stays clash when each one starts before the other one ends.
     * Cancelled bookings never clash.
     */
    public boolean overlaps(LocalDate in, LocalDate out) {
        return !cancelled && in.isBefore(checkOut) && checkIn.isBefore(out);
    }

    /** Upcoming, Ongoing (guest is staying now), Completed or Cancelled. */
    public String getStatus() {
        LocalDate today = LocalDate.now();
        if (cancelled) return "Cancelled";
        if (checkOut.isBefore(today)) return "Completed";
        if (!checkIn.isAfter(today)) return "Ongoing";
        return "Upcoming";
    }

    /** Prints the bill inside a # box. */
    public void printBill() {
        Display.header("BILL  -  BOOKING #" + id + "  [" + getStatus().toUpperCase() + "]");
        Display.line("Customer  : " + customer.getName());
        Display.line("Phone     : " + customer.getPhone());
        Display.line("Email     : " + customer.getEmail());
        Display.line("ID proof  : " + customer.getMaskedIdProof());
        Display.divider();
        Display.line("Room      : " + room.getNumber() + " (" + room.getType() + ")");
        Display.line("Check-in  : " + checkIn);
        Display.line("Check-out : " + checkOut + "   (" + getNights() + " night(s))");
        Display.divider();
        Display.line(String.format("%-40s Rs. %,12.2f",
                String.format("Room rent  (Rs. %,.0f x %d night(s))", room.getPricePerNight(), getNights()),
                getSubtotal()));
        Display.line(String.format("%-40s Rs. %,12.2f", String.format("GST %.0f%%", getGstRate() * 100), getGst()));
        Display.divider();
        Display.line(String.format("%-40s Rs. %,12.2f", "TOTAL TO PAY", getTotal()));
        Display.footer();
    }
}
