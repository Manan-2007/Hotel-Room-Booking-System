package com.hotel.web;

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

/** The "Confirm booking" form on the room page posts here. Only for logged-in users (see AuthFilter). */
@WebServlet("/book")
public class BookServlet extends BaseServlet {
    private final BookingService service = new BookingService();

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        User user = currentUser(req);
        int roomNumber = intParam(req, "room");
        LocalDate in = dateParam(req, "checkIn", null);
        LocalDate out = dateParam(req, "checkOut", null);
        int guests = intParam(req, "guests");

        try {
            if (in == null || out == null)
                throw new BookingException("Pick a check-in and a check-out date.");
            Booking booking = service.book(user, roomNumber, in, out, guests);
            flash(req, "Room " + roomNumber + " is booked. Your booking ID is " + booking.getId() + ".");
            redirect(req, resp, "/booking?id=" + booking.getId());
        } catch (BookingException e) {
            flashError(req, e.getMessage());
            redirect(req, resp, "/room?no=" + roomNumber
                    + (in != null ? "&checkIn=" + in : "") + (out != null ? "&checkOut=" + out : ""));
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
