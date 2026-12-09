package com.hotel.web;

import com.hotel.dao.BookingDAO;
import com.hotel.model.Booking;
import com.hotel.model.User;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** The logged-in customer's booking history, split into coming up and past. */
@WebServlet("/my-bookings")
public class MyBookingsServlet extends BaseServlet {
    private final BookingDAO bookingDAO = new BookingDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        User user = currentUser(req);
        LocalDate today = LocalDate.now();
        try {
            List<Booking> all = bookingDAO.findByUser(user.getId());

            // true -> stays that still hold a room and haven't ended; false -> everything else
            Map<Boolean, List<Booking>> parts = all.stream().collect(Collectors.partitioningBy(
                    b -> b.getStatus().holdsRoom() && b.getCheckOut().isAfter(today)));

            List<Booking> current = parts.get(true).stream()
                    .sorted(Comparator.comparing(Booking::getCheckIn)) // soonest first
                    .toList();

            req.setAttribute("current", current);
            req.setAttribute("past", parts.get(false));               // already newest first, from SQL
            req.setAttribute("total", all.size());
            show(req, resp, "my-bookings");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
