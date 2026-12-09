package com.hotel.web;

import com.hotel.dao.BookingDAO;
import com.hotel.dao.RoomDAO;
import com.hotel.model.Booking;
import com.hotel.model.BookingStatus;
import com.hotel.model.Room;
import com.hotel.service.Report;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * The front desk page (admins only, see AuthFilter): guests to check in today, guests staying now,
 * tonight's key rack, the revenue report and every booking with a status filter.
 */
@WebServlet("/admin")
public class AdminServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();
    private final BookingDAO bookingDAO = new BookingDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        LocalDate today = LocalDate.now();
        try {
            List<Room> rooms = roomDAO.findAll();
            List<Booking> all = bookingDAO.findAll();

            List<Booking> arrivals = all.stream()
                    .filter(Booking::canCheckIn)
                    .sorted(Comparator.comparing(Booking::getCheckIn))
                    .toList();
            List<Booking> inHouse = all.stream()
                    .filter(Booking::canCheckOut)
                    .sorted(Comparator.comparing(Booking::getCheckOut))
                    .toList();

            // tonight's key rack: every room starts "free", then bookings mark it reserved or occupied
            Map<Integer, String> roomState = new HashMap<>();
            for (Room r : rooms) roomState.put(r.getNumber(), "free");
            for (Booking b : all) {
                if (b.getStatus() == BookingStatus.BOOKED && b.overlaps(today, today.plusDays(1)))
                    roomState.put(b.getRoom().getNumber(), "reserved");
            }
            for (Booking b : inHouse) roomState.put(b.getRoom().getNumber(), "occupied");

            // the status filter above the bookings table: ?status=CHECKED_IN
            String status = req.getParameter("status");
            List<Booking> shown = all;
            if (status != null && !status.isEmpty())
                shown = all.stream().filter(b -> b.getStatus().name().equals(status)).toList();

            // BOOKED -> 2, CANCELLED -> 1... the numbers on the filter tabs
            Map<String, Long> counts = all.stream()
                    .collect(Collectors.groupingBy(b -> b.getStatus().name(), Collectors.counting()));

            req.setAttribute("arrivals", arrivals);
            req.setAttribute("inHouse", inHouse);
            req.setAttribute("dueOut", inHouse.stream().filter(b -> !b.getCheckOut().isAfter(today)).count());
            req.setAttribute("floors", byFloor(rooms));
            req.setAttribute("roomState", roomState);
            req.setAttribute("report", new Report(rooms, all));
            req.setAttribute("bookings", shown);
            req.setAttribute("status", status == null ? "" : status);
            req.setAttribute("counts", counts);
            req.setAttribute("statuses", BookingStatus.values());
            req.setAttribute("todayText", today.format(DateTimeFormatter.ofPattern("EEEE, d MMMM yyyy")));
            show(req, resp, "admin");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
