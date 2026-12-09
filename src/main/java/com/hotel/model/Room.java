package com.hotel.model;

import java.util.Arrays;
import java.util.List;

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

    public Room(int number, RoomType type, double pricePerNight, int capacity, String bedType,
                int sizeSqft, String view, String amenities, String description) {
        this.number = number;
        this.type = type;
        this.pricePerNight = pricePerNight;
        this.capacity = capacity;
        this.bedType = bedType;
        this.sizeSqft = sizeSqft;
        this.view = view;
        this.amenities = amenities;
        this.description = description;
    }

    public int getNumber() { return number; }
    public RoomType getType() { return type; }
    public double getPricePerNight() { return pricePerNight; }
    public int getCapacity() { return capacity; }
    public String getBedType() { return bedType; }
    public int getSizeSqft() { return sizeSqft; }
    public String getView() { return view; }
    public String getDescription() { return description; }

    /** The first digit of the room number is the floor: room 301 is on floor 3. */
    public int getFloor() { return number / 100; }

    /** "Wi-Fi, Air conditioning, Mini bar" becomes a list of three items. */
    public List<String> getAmenityList() {
        return Arrays.asList(amenities.split(",\\s*"));
    }

    /** The GST rate for this room's price (5% or 18%). */
    public double getGstRate() { return Booking.gstRateFor(pricePerNight); }

    @Override
    public String toString() {
        return "Room " + number + " (" + type + ")";
    }
}
