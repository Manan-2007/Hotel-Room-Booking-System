package com.hotel.web;

import com.hotel.dao.RoomDAO;
import com.hotel.model.Booking;
import com.hotel.model.Room;
import com.hotel.service.BookingException;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;

/**
 * /room?no=301&checkIn=...&checkOut=... : the room's details, whether it is free on those dates,
 * and what the stay would cost. The "Confirm booking" form on this page posts to /book.
 */
@WebServlet("/room")
public class RoomServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();
    private final BookingService service = new BookingService();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        LocalDate today = LocalDate.now();
        LocalDate in = dateParam(req, "checkIn", today);
        LocalDate out = dateParam(req, "checkOut", in.plusDays(1));

        try {
            Room room = roomDAO.findByNumber(intParam(req, "no"));
            if (room == null) {
                resp.sendError(HttpServletResponse.SC_NOT_FOUND);
                return;
            }
            req.setAttribute("room", room);
            // where to come back to after logging in
            req.setAttribute("here", "/room?no=" + room.getNumber() + "&checkIn=" + in + "&checkOut=" + out);

            try {
                BookingService.checkDates(in, out);
                boolean free = !service.takenRooms(in, out).contains(room.getNumber());
                req.setAttribute("available", free);
                // a Booking that is never saved, just to show the bill before confirming
                if (free) req.setAttribute("preview", new Booking(currentUser(req), room, in, out, 1));
            } catch (BookingException e) {
                req.setAttribute("dateError", e.getMessage());
            }
        } catch (SQLException e) {
            throw new ServletException(e);
        }

        req.setAttribute("checkIn", in);
        req.setAttribute("checkOut", out);
        req.setAttribute("today", today);
        show(req, resp, "room");
    }
}
