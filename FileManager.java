import java.io.*;
import java.time.LocalDate;
import java.util.ArrayList;

/**
 * Saves bookings to bookings.txt and reads them back when the program starts,
 * so nothing is lost when you close it.
 *
 * One booking per line, fields separated by | :
 *   1001|Arshpreet|9876543210|arsh@gmail.com|788447845474|103|2026-12-01|2026-12-03|false
 *   id  |name     |phone     |email         |id proof    |room|check-in |check-out |cancelled
 */
public class FileManager {
    private static final String FILE_NAME = "bookings.txt";

    /** Writes every booking to the file, replacing what was there. */
    public static void save(ArrayList<Booking> bookings) throws IOException {
        // try-with-resources: the writer is closed automatically, even if an error happens
        try (BufferedWriter writer = new BufferedWriter(new FileWriter(FILE_NAME))) {
            for (Booking b : bookings) {
                Customer c = b.getCustomer();
                writer.write(b.getId() + "|" + c.getName() + "|" + c.getPhone() + "|" + c.getEmail() + "|"
                        + c.getIdProof() + "|" + b.getRoom().getNumber() + "|" + b.getCheckIn() + "|"
                        + b.getCheckOut() + "|" + b.isCancelled());
                writer.newLine();
            }
        }
    }

    /** Reads the file back into Booking objects. Needs the hotel to turn a room number into a Room. */
    public static ArrayList<Booking> load(Hotel hotel) {
        ArrayList<Booking> list = new ArrayList<>();
        File file = new File(FILE_NAME);
        if (!file.exists()) return list; // first run: nothing saved yet

        try (BufferedReader reader = new BufferedReader(new FileReader(file))) {
            String line;
            int lineNo = 0;
            while ((line = reader.readLine()) != null) {
                lineNo++;
                if (line.isBlank()) continue;
                // each line has its own try, so one broken line doesn't lose all the others
                try {
                    list.add(parse(line, hotel));
                } catch (Exception e) {
                    Display.error("Skipped line " + lineNo + " of " + FILE_NAME + " (" + e.getMessage() + ")");
                }
            }
        } catch (IOException e) {
            Display.error("Could not read " + FILE_NAME + ": " + e.getMessage());
        }
        return list;
    }

    /** Turns one line of text back into a Booking. */
    private static Booking parse(String line, Hotel hotel) {
        String[] p = line.split("\\|"); // | is special in regex, so it is escaped
        if (p.length != 9) throw new IllegalArgumentException("expected 9 fields");

        Room room = hotel.findRoom(Integer.parseInt(p[5]));
        if (room == null) throw new IllegalArgumentException("unknown room " + p[5]);

        // the file can be edited by hand, so check it the same way we check typed input
        if (!Customer.isValidName(p[1]) || !Customer.isValidPhone(p[2])
                || !Customer.isValidEmail(p[3]) || !Customer.isValidIdProof(p[4]))
            throw new IllegalArgumentException("invalid guest details");
        LocalDate in = LocalDate.parse(p[6]);
        LocalDate out = LocalDate.parse(p[7]);
        if (!out.isAfter(in)) throw new IllegalArgumentException("check-out is not after check-in");

        Customer c = new Customer(p[1], p[2], p[3], p[4]);
        Booking b = new Booking(Integer.parseInt(p[0]), c, room, in, out);
        if (Boolean.parseBoolean(p[8])) b.cancel();
        return b;
    }
}
