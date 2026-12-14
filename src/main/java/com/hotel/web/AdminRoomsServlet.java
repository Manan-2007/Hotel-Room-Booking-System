package com.hotel.web;

import com.hotel.dao.RoomDAO;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.util.Map;

/** /admin/rooms : the list of rooms (GET) and deleting one (POST). Adding and editing is RoomFormServlet. */
@WebServlet("/admin/rooms")
public class AdminRoomsServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        try {
            req.setAttribute("rooms", roomDAO.findAll());
            req.setAttribute("bookingCounts", roomDAO.bookingCounts());
            show(req, resp, "admin-rooms");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }

    /** Deletes a room, but only one that has never been booked, so no booking loses its room. */
    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        int number = intParam(req, "number");
        try {
            Map<Integer, Integer> counts = roomDAO.bookingCounts();
            if (!counts.containsKey(number)) {
                flashError(req, "There is no room " + number + ".");
            } else if (counts.get(number) > 0) {
                flashError(req, "Room " + number + " has " + counts.get(number)
                        + " booking(s) in its history, so it can't be deleted. Edit it instead.");
            } else {
                roomDAO.delete(number);
                flash(req, "Room " + number + " is deleted.");
            }
        } catch (SQLException e) {
            throw new ServletException(e);
        }
        redirect(req, resp, "/admin/rooms");
    }
}
