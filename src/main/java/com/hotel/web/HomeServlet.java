package com.hotel.web;

import com.hotel.dao.RoomDAO;
import com.hotel.model.Room;
import com.hotel.model.RoomType;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/** The home page: the search bar, the four room types and how many rooms are free tonight. "" = the site's root. */
@WebServlet("")
public class HomeServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();
    private final BookingService service = new BookingService();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        LocalDate today = LocalDate.now();
        try {
            List<Room> rooms = roomDAO.findAll();
            Set<Integer> taken = service.takenRooms(today, today.plusDays(1));

            // SINGLE -> [101, 102, 103], DOUBLE -> [...]: one card per room type.
            // An EnumMap keeps the types in the order they are declared in RoomType.
            Map<RoomType, List<Room>> byType = rooms.stream()
                    .collect(Collectors.groupingBy(Room::getType, () -> new EnumMap<>(RoomType.class), Collectors.toList()));

            // per type: the most guests any of its rooms takes, and the lowest price
            Map<RoomType, Integer> maxGuests = new EnumMap<>(RoomType.class);
            Map<RoomType, Double> fromPrice = new EnumMap<>(RoomType.class);
            for (Room r : rooms) {
                maxGuests.merge(r.getType(), r.getCapacity(), Math::max);
                fromPrice.merge(r.getType(), r.getPricePerNight(), Math::min);
            }

            req.setAttribute("byType", byType);
            req.setAttribute("maxGuests", maxGuests);
            req.setAttribute("fromPrice", fromPrice);
            req.setAttribute("freeTonight", rooms.size() - taken.size());
            req.setAttribute("roomCount", rooms.size());
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        req.setAttribute("today", today);
        req.setAttribute("tomorrow", today.plusDays(1));
        req.setAttribute("types", RoomType.values());
        show(req, resp, "home");
    }
}
