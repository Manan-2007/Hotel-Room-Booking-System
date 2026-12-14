package com.hotel.service;

import com.hotel.model.Booking;
import com.hotel.model.BookingStatus;
import com.hotel.model.Room;
import com.hotel.model.RoomType;

import java.util.ArrayList;
import java.util.List;

/**
 * The numbers on the front desk page. They are worked out in Java with streams and lambdas:
 * "take the bookings, keep these ones, then add up / count".
 */
public class Report {
    private final double bookedRevenue;    // every booking that isn't cancelled
    private final double collected;        // bookings already paid (checked out)
    private final long totalBookings;
    private final long cancelled;
    private final long inHouse;            // guests staying right now
    private final int roomCount;
    private final List<TypeRow> byType = new ArrayList<>();

    public Report(List<Room> rooms, List<Booking> bookings) {
        roomCount = rooms.size();
        totalBookings = bookings.size();

        cancelled = bookings.stream()
                .filter(b -> b.getStatus() == BookingStatus.CANCELLED)
                .count();

        bookedRevenue = bookings.stream()
                .filter(b -> b.getStatus() != BookingStatus.CANCELLED) // ignore cancelled bookings
                .mapToDouble(Booking::getTotal)                        // each booking -> its bill total
                .sum();                                                // add them all up

        collected = bookings.stream()
                .filter(b -> b.getStatus() == BookingStatus.CHECKED_OUT)
                .mapToDouble(Booking::getTotal)
                .sum();

        inHouse = bookings.stream()
                .filter(b -> b.getStatus() == BookingStatus.CHECKED_IN)
                .count();

        // one row per room type; values() gives every constant of the enum
        for (RoomType type : RoomType.values()) {
            long typeRooms = rooms.stream().filter(r -> r.getType() == type).count();
            List<Booking> kept = bookings.stream()
                    .filter(b -> b.getRoom().getType() == type && b.getStatus() != BookingStatus.CANCELLED)
                    .toList();
            double money = kept.stream().mapToDouble(Booking::getTotal).sum();
            long nights = kept.stream().mapToLong(Booking::getNights).sum();
            int percent = bookedRevenue == 0 ? 0 : (int) Math.round(money * 100 / bookedRevenue);
            byType.add(new TypeRow(type, typeRooms, kept.size(), nights, money, percent));
        }
    }

    public double getBookedRevenue() { return bookedRevenue; }
    public double getCollected() { return collected; }
    public long getTotalBookings() { return totalBookings; }
    public long getCancelled() { return cancelled; }
    public long getInHouse() { return inHouse; }
    public int getRoomCount() { return roomCount; }
    public List<TypeRow> getByType() { return byType; }

    /** One line of the "by room type" table. */
    public static class TypeRow {
        private final RoomType type;
        private final long rooms;
        private final long bookings;
        private final long nights;
        private final double revenue;
        private final int percent;     // share of all revenue, for the bar on the dashboard

        TypeRow(RoomType type, long rooms, long bookings, long nights, double revenue, int percent) {
            this.type = type;
            this.rooms = rooms;
            this.bookings = bookings;
            this.nights = nights;
            this.revenue = revenue;
            this.percent = percent;
        }

        public RoomType getType() { return type; }
        public long getRooms() { return rooms; }
        public long getBookings() { return bookings; }
        public long getNights() { return nights; }
        public double getRevenue() { return revenue; }
        public int getPercent() { return percent; }
    }
}
