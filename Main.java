import java.io.IOException;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Scanner;

/**
 * Starting point of the program. Shows the menu, reads what the user types,
 * and calls the Hotel class to do the real work.
 *
 * Compile:  javac *.java
 * Run:      java Main
 */
public class Main {
    private static final Scanner sc = new Scanner(System.in);
    private static Hotel hotel;

    public static void main(String[] args) {
        Display.banner();
        hotel = new Hotel(); // builds the 10 rooms and loads bookings.txt
        Display.info("Loaded " + hotel.getBookings().size() + " saved booking(s) from bookings.txt");

        while (true) {
            showMenu();
            int choice = readInt("Enter your choice: ");
            switch (choice) {
                case 1: viewAllRooms(); break;
                case 2: checkAvailability(); break;
                case 3: bookRoom(); break;
                case 4: cancelBooking(); break;
                case 5: viewBill(); break;
                case 6: listBookings(); break;
                case 7: Reports.show(hotel); break;
                case 0:
                    Display.header("Thank you for using the Hotel Room Booking System. Goodbye!");
                    return;
                default:
                    Display.error("Please choose a number from 0 to 7.");
            }
            pause();
        }
    }

    private static void showMenu() {
        Display.header("MAIN MENU                                today: " + LocalDate.now());
        Display.line("[1]  View all rooms");
        Display.line("[2]  Check room availability");
        Display.line("[3]  Book a room");
        Display.line("[4]  Cancel a booking");
        Display.line("[5]  View a bill");
        Display.line("[6]  List all bookings");
        Display.line("[7]  Reports");
        Display.divider();
        Display.line("[0]  Exit");
        Display.footer();
    }

    // ---------- 1. all rooms ----------
    private static void viewAllRooms() {
        LocalDate today = LocalDate.now();
        Display.header("ALL ROOMS  -  status for tonight");
        Display.line(String.format("%-6s %-8s %15s %6s   %-10s", "ROOM", "TYPE", "PRICE/NIGHT", "GST", "TONIGHT"));
        Display.divider();
        for (Room r : hotel.getRooms()) {
            boolean free = hotel.isAvailable(r, today, today.plusDays(1));
            int gst = r.getPricePerNight() <= Booking.GST_LIMIT ? 5 : 18;
            Display.line(String.format("%-6d %-8s %,15.2f %5d%%   %-10s",
                    r.getNumber(), r.getType(), r.getPricePerNight(), gst, free ? "Free" : "Occupied"));
        }
        Display.footer();
    }

    // ---------- 2. availability ----------
    private static void checkAvailability() {
        Display.header("CHECK ROOM AVAILABILITY");
        LocalDate[] dates = readDates();
        if (dates == null) return;
        showFreeRooms(dates[0], dates[1]);
    }

    /** Prints the free rooms for these dates and returns them. */
    private static ArrayList<Room> showFreeRooms(LocalDate in, LocalDate out) {
        Display.info("Checking " + hotel.getRooms().size() + " rooms against every booking for clashes...");
        ArrayList<Room> free = hotel.availableRooms(in, out);
        Display.info(free.size() + " room(s) free from " + in + " to " + out);

        Display.header("FREE ROOMS  " + in + "  ->  " + out);
        if (free.isEmpty()) {
            Display.line("Sorry, every room is booked for these dates.");
        } else {
            Display.line(String.format("%-6s %-8s %15s", "ROOM", "TYPE", "PRICE/NIGHT"));
            Display.divider();
            for (Room r : free)
                Display.line(String.format("%-6d %-8s %,15.2f", r.getNumber(), r.getType(), r.getPricePerNight()));
        }
        Display.footer();
        return free;
    }

    // ---------- 3. booking ----------
    private static void bookRoom() {
        Display.header("BOOK A ROOM");

        Display.step(1, 4, "Enter your dates");
        LocalDate[] dates = readDates();
        if (dates == null) return;

        Display.step(2, 4, "Choose a room");
        ArrayList<Room> free = showFreeRooms(dates[0], dates[1]);
        if (free.isEmpty()) return;
        int number = readInt("Room number: ");
        if (number < 0) {
            Display.error("Please type the room number, like 101.");
            return;
        }
        Room room = hotel.findRoom(number);
        if (room == null || !free.contains(room)) {
            Display.error("That room is not in the free list above.");
            return;
        }
        Display.ok(room + " selected");

        Display.step(3, 4, "Customer details");
        String name = readValid("Full name        : ", "name", "Letters and spaces only.");
        String phone = readValid("Phone (10 digit) : ", "phone", "10 digits, starting with 6, 7, 8 or 9.");
        String email = readValid("Email            : ", "email", "Example: name@gmail.com");
        String idProof = readValid("ID proof number  : ", "id", "6 to 20 letters or digits, no spaces.");
        Customer customer = new Customer(name, phone, email, idProof);

        Display.step(4, 4, "Confirm and save");
        if (!isYes(read("Confirm booking of " + room + "? (y/n): "))) {
            Display.info("Booking not made.");
            return;
        }

        try {
            Display.info("Calling hotel.book() - it checks the dates and the room once more...");
            Booking b = hotel.book(customer, room, dates[0], dates[1]);
            Display.progress("Saving to bookings.txt");
            if (save()) Display.ok("Booking confirmed! Your booking ID is " + b.getId());
            else Display.error("Booking " + b.getId() + " is made but NOT saved - it will be lost when you exit.");
            b.printBill();
        } catch (BookingException e) {
            Display.error(e.getMessage());
        }
    }

    // ---------- 4. cancel ----------
    private static void cancelBooking() {
        Display.header("CANCEL A BOOKING");
        int id = readInt("Booking ID to cancel: ");
        Booking b = hotel.findBooking(id);
        if (id < 0) {
            Display.error("Booking IDs are numbers, like 1001.");
            return;
        }
        if (b == null) {
            Display.error("No booking found with ID " + id + ".");
            return;
        }
        if (!b.getStatus().equals("Upcoming")) {
            Display.error("Only upcoming bookings can be cancelled. This one is: " + b.getStatus());
            return;
        }
        b.printBill();
        if (!isYes(read("Cancel this booking? (y/n): "))) {
            Display.info("Nothing was cancelled.");
            return;
        }
        try {
            hotel.cancel(id);
            Display.progress("Updating bookings.txt");
            if (save()) Display.ok("Booking " + id + " cancelled. Room " + b.getRoom().getNumber() + " is free again.");
            else Display.error("Cancelled, but NOT saved - it will come back when you restart.");
        } catch (BookingException e) {
            Display.error(e.getMessage());
        }
    }

    // ---------- 5. bill ----------
    private static void viewBill() {
        Display.header("VIEW A BILL");
        int id = readInt("Booking ID: ");
        Booking b = hotel.findBooking(id);
        if (id < 0) Display.error("Booking IDs are numbers, like 1001.");
        else if (b == null) Display.error("No booking found with ID " + id + ".");
        else b.printBill();
    }

    // ---------- 6. all bookings ----------
    private static void listBookings() {
        ArrayList<Booking> list = hotel.getBookings();
        Display.header("ALL BOOKINGS  (" + list.size() + ")  -  earliest check-in first");
        if (list.isEmpty()) {
            Display.line("No bookings yet. Choose option 3 to make one.");
        } else {
            Display.line(String.format("%-5s %-16s %-4s %-10s %-10s %-9s", "ID", "NAME", "ROOM",
                    "CHECK-IN", "CHECK-OUT", "STATUS"));
            Display.divider();
            for (Booking b : list) {
                String name = b.getCustomer().getName();
                if (name.length() > 16) name = name.substring(0, 15) + ".";
                Display.line(String.format("%-5d %-16s %-4d %-10s %-10s %-9s", b.getId(), name,
                        b.getRoom().getNumber(), b.getCheckIn(), b.getCheckOut(), b.getStatus()));
            }
        }
        Display.footer();
    }

    // ---------- helpers ----------

    /** Saves to bookings.txt. Returns false (and says why) if the file can't be written. */
    private static boolean save() {
        try {
            hotel.save();
            return true;
        } catch (IOException e) {
            Display.error("Could not save to bookings.txt: " + e.getMessage());
            return false;
        }
    }

    /** Reads one line. If the input has ended (Ctrl+D), the program closes cleanly. */
    private static String read(String prompt) {
        System.out.print(prompt);
        if (!sc.hasNextLine()) {
            System.out.println();
            System.exit(0);
        }
        return sc.nextLine().trim();
    }

    /** Reads a whole number. Returns -1 if the user typed something that isn't a number. */
    private static int readInt(String prompt) {
        try {
            return Integer.parseInt(read(prompt));
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    /** Keeps asking until the input passes the matching check in Customer. */
    private static String readValid(String prompt, String field, String hint) {
        while (true) {
            String s = read(prompt);
            boolean valid;
            switch (field) {
                case "name":  valid = Customer.isValidName(s); break;
                case "phone": valid = Customer.isValidPhone(s); break;
                case "email": valid = Customer.isValidEmail(s); break;
                default:      valid = Customer.isValidIdProof(s);
            }
            if (valid) return s;
            Display.error(hint + " Try again.");
        }
    }

    /** Reads check-in and check-out. Returns null (and says why) if they are wrong. */
    private static LocalDate[] readDates() {
        try {
            LocalDate in = LocalDate.parse(read("Check-in  (YYYY-MM-DD): "));
            LocalDate out = LocalDate.parse(read("Check-out (YYYY-MM-DD): "));
            Hotel.checkDates(in, out);
            return new LocalDate[] { in, out };
        } catch (DateTimeParseException e) {
            Display.error("Wrong date format. Type it like " + LocalDate.now().plusDays(1));
        } catch (BookingException e) {
            Display.error(e.getMessage());
        }
        return null;
    }

    /** "y" or "yes", in any case. */
    private static boolean isYes(String answer) {
        return answer.equalsIgnoreCase("y") || answer.equalsIgnoreCase("yes");
    }

    private static void pause() {
        read("\nPress Enter to go back to the menu...");
    }
}
