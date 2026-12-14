package com.hotel.web;

import com.hotel.dao.RoomDAO;
import com.hotel.model.Room;
import com.hotel.model.RoomType;
import com.hotel.service.BookingException;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.time.temporal.ChronoUnit;
import java.util.Comparator;
import java.util.List;
import java.util.Set;

/** /rooms?checkIn=...&checkOut=...&type=DELUXE : search by category and check availability for the dates. */
@WebServlet("/rooms")
public class RoomsServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();
    private final BookingService service = new BookingService();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        LocalDate today = LocalDate.now();
        LocalDate in = dateParam(req, "checkIn", today);
        LocalDate out = dateParam(req, "checkOut", in.plusDays(1));
        RoomType type = parseType(req.getParameter("type")); // null means "any type"

        req.setAttribute("checkIn", in);
        req.setAttribute("checkOut", out);
        DateTimeFormatter shortDate = DateTimeFormatter.ofPattern("EEE, d MMM");
        req.setAttribute("checkInText", in.format(shortDate));
        req.setAttribute("checkOutText", out.format(shortDate));
        req.setAttribute("type", type == null ? "" : type.name());
        req.setAttribute("types", RoomType.values());
        req.setAttribute("today", today);

        try {
            BookingService.checkDates(in, out);

            List<Room> rooms = (type == null) ? roomDAO.findAll() : roomDAO.findByType(type);
            Set<Integer> taken = service.takenRooms(in, out);
            // free rooms first, then by room number
            rooms.sort(Comparator.comparing((Room r) -> taken.contains(r.getNumber()))
                                 .thenComparing(Room::getNumber));

            req.setAttribute("rooms", rooms);
            req.setAttribute("taken", taken);
            req.setAttribute("freeCount", rooms.stream().filter(r -> !taken.contains(r.getNumber())).count());
            req.setAttribute("nights", ChronoUnit.DAYS.between(in, out));
        } catch (BookingException e) {
            req.setAttribute("error", e.getMessage());
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        show(req, resp, "rooms");
    }

    /** "DELUXE" -> RoomType.DELUXE. Anything else (empty, a typo) -> null, which shows every type. */
    static RoomType parseType(String text) {
        for (RoomType t : RoomType.values())
            if (t.name().equals(text)) return t;
        return null;
    }
}
