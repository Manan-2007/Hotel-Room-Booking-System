package com.hotel.model;

/**
 * The four categories of room. The same names are used in the "category" column of the rooms table,
 * so RoomType.valueOf(text from MySQL) turns a database value back into one of these constants.
 * Each type also knows its photos (files in src/main/webapp/images/rooms/).
 */
public enum RoomType {
    SINGLE("Single", "A quiet room with one bed, for solo travellers", "single-1", "single-2"),
    DOUBLE("Double", "Room for two, with a queen bed or twin beds", "double-1", "double-2"),
    DELUXE("Deluxe", "A larger room with a king bed and a seating corner", "deluxe-1", "deluxe-2"),
    SUITE("Suite", "Separate bedroom and living room on the top floor", "suite-1", "suite-2");

    private final String label;
    private final String summary;
    private final String[] photos;

    // An enum constructor is always private: Java calls it once for each constant above.
    // "String... photos" is varargs: any number of photo names can be passed.
    RoomType(String label, String summary, String... photos) {
        this.label = label;
        this.summary = summary;
        this.photos = photos;
    }

    public String getLabel() { return label; }
    public String getSummary() { return summary; }

    /** SINGLE, DOUBLE... The JSP pages use this as the value of the category drop-down. */
    public String getCode() { return name(); }

    /** The photo names for this type, e.g. ["deluxe-1", "deluxe-2"]. */
    public String[] getPhotos() { return photos.clone(); }

    /** The first photo, used on the "Rooms by type" cards. */
    public String getCoverPhoto() { return photos[0]; }

    @Override
    public String toString() { return label; }
}
