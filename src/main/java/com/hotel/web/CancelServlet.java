package com.hotel.web;

import com.hotel.service.BookingException;
import com.hotel.service.BookingService;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;

/** The "Cancel booking" button on the booking page posts here. */
@WebServlet("/cancel")
public class CancelServlet extends BaseServlet {
    private final BookingService service = new BookingService();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        int id = intParam(req, "id");
        try {
            service.cancel(id, currentUser(req));
            flash(req, "Booking " + id + " is cancelled. You won't be charged for it.");
        } catch (BookingException e) {
            flashError(req, e.getMessage());
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        redirect(req, resp, "/booking?id=" + id);
    }
}
