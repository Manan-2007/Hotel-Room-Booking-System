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
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/** The home page: the search form, tonight's key rack and the room rates. "" means the site's root address. */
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

            // room number -> "free" or "taken", for the key rack
            Map<Integer, String> roomState = new HashMap<>();
            for (Room r : rooms)
                roomState.put(r.getNumber(), taken.contains(r.getNumber()) ? "taken" : "free");

            // SINGLE -> [101, 102, 103], DOUBLE -> [...], for the rates table
            Map<RoomType, List<Room>> byType = rooms.stream()
                    .collect(Collectors.groupingBy(Room::getType, () -> new EnumMap<>(RoomType.class), Collectors.toList()));

            req.setAttribute("floors", byFloor(rooms));
            req.setAttribute("roomState", roomState);
            req.setAttribute("freeTonight", rooms.size() - taken.size());
            req.setAttribute("roomCount", rooms.size());
            req.setAttribute("byType", byType);
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        req.setAttribute("today", today);
        req.setAttribute("tomorrow", today.plusDays(1));
        req.setAttribute("types", RoomType.values());
        show(req, resp, "home");
    }
}
