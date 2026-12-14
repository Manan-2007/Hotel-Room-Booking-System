package com.hotel.web;

import com.hotel.dao.BookingDAO;
import com.hotel.model.Booking;
import com.hotel.model.User;
import com.hotel.service.BookingException;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;

/** /booking/edit?id=1007 : change the dates or the number of guests of a booking that hasn't started. */
@WebServlet("/booking/edit")
public class EditBookingServlet extends BaseServlet {
    private final BookingDAO bookingDAO = new BookingDAO();
    private final BookingService service = new BookingService();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        User user = currentUser(req);
        try {
            Booking booking = bookingDAO.findById(intParam(req, "id"));
            if (booking == null || (!user.isAdmin() && booking.getGuest().getId() != user.getId())) {
                resp.sendError(HttpServletResponse.SC_NOT_FOUND);
                return;
            }
            if (!booking.canChange()) {
                flashError(req, "Bookings can be changed until the day before check-in.");
                redirect(req, resp, "/booking?id=" + booking.getId());
                return;
            }
            req.setAttribute("booking", booking);
            req.setAttribute("tomorrow", LocalDate.now().plusDays(1));
            show(req, resp, "booking-edit");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        int id = intParam(req, "id");
        LocalDate in = dateParam(req, "checkIn", null);
        LocalDate out = dateParam(req, "checkOut", null);
        try {
            if (in == null || out == null)
                throw new BookingException("Pick a check-in and a check-out date.");
            Booking changed = service.changeStay(id, currentUser(req), in, out, intParam(req, "guests"));
            flash(req, String.format("Booking %d now runs %s to %s. New total: ₹%,.2f.",
                    id, changed.getCheckInText(), changed.getCheckOutText(), changed.getTotal()));
            redirect(req, resp, "/booking?id=" + id);
        } catch (BookingException e) {
            flashError(req, e.getMessage());
            redirect(req, resp, "/booking/edit?id=" + id);
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
