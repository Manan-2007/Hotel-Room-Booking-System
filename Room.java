/** One room in the hotel. Its type decides the price. */
public class Room {
    private final int number;
    private final RoomType type;

    public Room(int number, RoomType type) {
        this.number = number;
        this.type = type;
    }

    public int getNumber() { return number; }
    public RoomType getType() { return type; }
    public double getPricePerNight() { return type.getPricePerNight(); }

    @Override
    public String toString() {
        return "Room " + number + " (" + type + ")";
    }
}
