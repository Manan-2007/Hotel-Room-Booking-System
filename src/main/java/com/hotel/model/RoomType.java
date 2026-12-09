package com.hotel.model;

/**
 * The four categories of room. The same names are used in the "category" column of the rooms table,
 * so RoomType.valueOf(text from MySQL) turns a database value back into one of these constants.
 */
public enum RoomType {
    SINGLE("Single", "One bed for a solo traveller"),
    DOUBLE("Double", "Room for two, with a queen or twin beds"),
    DELUXE("Deluxe", "Bigger room with a king bed and a seating corner"),
    SUITE("Suite", "Separate bedroom and living room on the top floor");

    private final String label;
    private final String summary;

    // An enum constructor is always private: Java calls it once for each constant above.
    RoomType(String label, String summary) {
        this.label = label;
        this.summary = summary;
    }

    public String getLabel() { return label; }
    public String getSummary() { return summary; }

    /** SINGLE, DOUBLE... The JSP pages use this as the value of the category drop-down. */
    public String getCode() { return name(); }

    @Override
    public String toString() { return label; }
}
