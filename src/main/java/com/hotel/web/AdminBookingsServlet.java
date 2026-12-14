package com.hotel.web;

import com.hotel.dao.BookingDAO;
import com.hotel.model.Booking;
import com.hotel.model.BookingStatus;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/** /admin/bookings?q=riya&status=BOOKED : every booking, with a search box and status tabs. */
@WebServlet("/admin/bookings")
public class AdminBookingsServlet extends BaseServlet {
    private final BookingDAO bookingDAO = new BookingDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String q = req.getParameter("q");
        BookingStatus status = parseStatus(req.getParameter("status"));
        try {
            List<Booking> results = bookingDAO.search(q, status);

            // numbers on the status tabs, for the same search text: {BOOKED=2, CANCELLED=1...}
            Map<String, Long> counts = bookingDAO.search(q, null).stream()
                    .collect(Collectors.groupingBy(b -> b.getStatus().name(), Collectors.counting()));
            long all = counts.values().stream().mapToLong(Long::longValue).sum();

            req.setAttribute("bookings", results);
            req.setAttribute("counts", counts);
            req.setAttribute("allCount", all);
            req.setAttribute("q", q == null ? "" : q.trim());
            req.setAttribute("status", status == null ? "" : status.name());
            req.setAttribute("statuses", BookingStatus.values());
            show(req, resp, "admin-bookings");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }

    /** "CHECKED_IN" -> BookingStatus.CHECKED_IN; anything else -> null (all statuses). */
    static BookingStatus parseStatus(String text) {
        for (BookingStatus s : BookingStatus.values())
            if (s.name().equals(text)) return s;
        return null;
    }
}
