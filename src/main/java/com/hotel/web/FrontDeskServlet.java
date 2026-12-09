package com.hotel.web;

import com.hotel.model.Booking;
import com.hotel.service.BookingException;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;

/** The "Check in" and "Check out" buttons post here. One servlet handles both addresses. */
@WebServlet({"/admin/check-in", "/admin/check-out"})
public class FrontDeskServlet extends BaseServlet {
    private final BookingService service = new BookingService();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        int id = intParam(req, "id");
        try {
            if (req.getServletPath().equals("/admin/check-in")) {
                Booking b = service.checkIn(id);
                flash(req, b.getGuest().getName() + " is checked in to room " + b.getRoom().getNumber() + ".");
            } else {
                Booking b = service.checkOut(id);
                flash(req, String.format("%s is checked out of room %d. Bill paid: ₹%,.2f.",
                        b.getGuest().getName(), b.getRoom().getNumber(), b.getTotal()));
            }
        } catch (BookingException e) {
            flashError(req, e.getMessage());
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        // the buttons are on the front desk page and on the booking page; go back to the one used
        redirect(req, resp, "booking".equals(req.getParameter("back")) ? "/booking?id=" + id : "/admin");
    }
}
