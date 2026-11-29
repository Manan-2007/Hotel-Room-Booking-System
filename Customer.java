/** The guest's details, saved with every booking. */
public class Customer {
    // private + final: other classes can read these through getters, but nobody can change them
    private final String name;
    private final String phone;
    private final String email;
    private final String idProof;

    public Customer(String name, String phone, String email, String idProof) {
        this.name = name;
        this.phone = phone;
        this.email = email;
        this.idProof = idProof;
    }

    public String getName() { return name; }
    public String getPhone() { return phone; }
    public String getEmail() { return email; }
    public String getIdProof() { return idProof; }

    /** Hides all but the last 4 characters, e.g. XXXXXXXX5474, so the full ID never shows on a bill. */
    public String getMaskedIdProof() {
        if (idProof.length() <= 4) return idProof;
        return "X".repeat(idProof.length() - 4) + idProof.substring(idProof.length() - 4);
    }

    // ---------- input checks (static: they don't need a Customer object) ----------

    /** Letters and spaces only, at least 2 characters. */
    public static boolean isValidName(String s) {
        return s.matches("[A-Za-z ]{2,40}");
    }

    /** An Indian mobile number: 10 digits, starting with 6, 7, 8 or 9. */
    public static boolean isValidPhone(String s) {
        return s.matches("[6-9][0-9]{9}");
    }

    /** Something@something.something, with no spaces and no | (| separates fields in bookings.txt). */
    public static boolean isValidEmail(String s) {
        return s.matches("[^@ |]+@[^@ |]+\\.[^@ |]+");
    }

    /** 6 to 20 letters or digits (Aadhaar, passport, licence...). At least 6, so masking always hides some of it. */
    public static boolean isValidIdProof(String s) {
        return s.matches("[A-Za-z0-9]{6,20}");
    }
}
