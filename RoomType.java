/**
 * The four kinds of room in the hotel, each with its price per night.
 *
 * An enum is a fixed list of constants. Using it instead of plain strings like "Single"
 * means a spelling mistake becomes a compile error, and every price lives in one place.
 */
public enum RoomType {
    SINGLE("Single", 1500),
    DOUBLE("Double", 2500),
    DELUXE("Deluxe", 4000),
    SUITE("Suite", 9000);

    private final String label;
    private final double pricePerNight;

    // An enum constructor is always private: Java calls it once for each constant above.
    RoomType(String label, double pricePerNight) {
        this.label = label;
        this.pricePerNight = pricePerNight;
    }

    public double getPricePerNight() { return pricePerNight; }

    @Override
    public String toString() { return label; }
}
