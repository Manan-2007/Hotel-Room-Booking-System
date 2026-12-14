package com.hotel.model;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** One row of the rooms table. */
public class Room {
    private final int number;
    private final RoomType type;
    private final double pricePerNight;
    private final int capacity;
    private final String bedType;
    private final int sizeSqft;
    private final String view;
    private final String amenities;   // comma-separated in the database
    private final String description;
    private final String photo;       // e.g. "deluxe-1" -> images/rooms/deluxe-1.jpg

    public Room(int number, RoomType type, double pricePerNight, int capacity, String bedType,
                int sizeSqft, String view, String amenities, String description, String photo) {
        this.number = number;
        this.type = type;
        this.pricePerNight = pricePerNight;
        this.capacity = capacity;
        this.bedType = bedType;
        this.sizeSqft = sizeSqft;
        this.view = view;
        this.amenities = amenities;
        this.description = description;
        this.photo = photo;
    }

    public int getNumber() { return number; }
    public RoomType getType() { return type; }
    public double getPricePerNight() { return pricePerNight; }
    public int getCapacity() { return capacity; }
    public String getBedType() { return bedType; }
    public int getSizeSqft() { return sizeSqft; }
    public String getView() { return view; }
    public String getAmenities() { return amenities; }
    public String getDescription() { return description; }
    public String getPhoto() { return photo; }

    /** The first digit of the room number is the floor: room 301 is on floor 3. */
    public int getFloor() { return number / 100; }

    /** "Wi-Fi, Air conditioning, Mini bar" becomes a list of three items. */
    public List<String> getAmenityList() {
        return Arrays.asList(amenities.split(",\\s*"));
    }

    /** The same list, each with the name of the icon to draw next to it. */
    public List<Amenity> getAmenityItems() {
        List<Amenity> items = new ArrayList<>();
        for (String name : getAmenityList()) items.add(new Amenity(name));
        return items;
    }

    /**
     * Photos for the room page: this room's own photo first, then the others of its type,
     * then the shared bathroom and view photos. A LinkedHashSet keeps the order and drops repeats.
     */
    public List<String> getGallery() {
        Set<String> photos = new LinkedHashSet<>();
        photos.add("rooms/" + photo);
        for (String p : type.getPhotos()) photos.add("rooms/" + p);
        photos.add("bath");
        photos.add("view");
        return new ArrayList<>(photos);
    }

    /** The GST rate for this room's price (5% or 18%). */
    public double getGstRate() { return Booking.gstRateFor(pricePerNight); }

    @Override
    public String toString() {
        return "Room " + number + " (" + type + ")";
    }

    /** One amenity and the icon that goes with it. A nested class, because only Room uses it. */
    public static class Amenity {
        private final String label;

        public Amenity(String label) { this.label = label; }

        public String getLabel() { return label; }

        /** Picks an icon from the name. Anything unknown gets a plain dot. */
        public String getIcon() {
            String l = label.toLowerCase();
            if (l.contains("wi-fi") || l.contains("wifi")) return "wifi";
            if (l.contains("air")) return "snow";
            if (l.contains("tv")) return "tv";
            if (l.contains("tea") || l.contains("coffee") || l.contains("breakfast")) return "cup";
            if (l.contains("bath")) return "bath";
            if (l.contains("desk")) return "desk";
            if (l.contains("bar")) return "glass";
            if (l.contains("living") || l.contains("sofa")) return "sofa";
            if (l.contains("balcony") || l.contains("terrace")) return "sun";
            if (l.contains("wardrobe")) return "hanger";
            if (l.contains("dining")) return "table";
            return "dot";
        }
    }
}
