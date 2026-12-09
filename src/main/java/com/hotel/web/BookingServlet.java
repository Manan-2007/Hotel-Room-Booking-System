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

/** /booking?id=1004 : one booking with its bill. Guests see only their own; the front desk sees all. */
@WebServlet("/booking")
public class BookingServlet extends BaseServlet {
    private final BookingDAO bookingDAO = new BookingDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        User user = currentUser(req);
        try {
            Booking booking = bookingDAO.findById(intParam(req, "id"));
            if (booking == null || (!user.isAdmin() && booking.getGuest().getId() != user.getId())) {
                resp.sendError(HttpServletResponse.SC_NOT_FOUND);
                return;
            }
            req.setAttribute("booking", booking);
            show(req, resp, "booking");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
