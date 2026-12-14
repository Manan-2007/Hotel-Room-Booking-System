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
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The front desk dashboard (admins only, see AuthFilter): tonight's room board, guests to check in,
 * guests staying now, the revenue report and the latest bookings.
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

            // tonight's room board: every room starts "free", then bookings mark it.
            // LinkedHashMap keeps the rooms in number order for the grid.
            Map<Integer, String> roomState = new LinkedHashMap<>();
            for (Room r : rooms) roomState.put(r.getNumber(), "free");
            for (Booking b : all) {
                if (b.getStatus() == BookingStatus.BOOKED && b.overlaps(today, today.plusDays(1)))
                    roomState.put(b.getRoom().getNumber(), "arriving");
            }
            for (Booking b : inHouse)
                roomState.put(b.getRoom().getNumber(), b.isDueOut() ? "leaving" : "occupied");

            long busy = roomState.values().stream().filter(s -> !s.equals("free")).count();

            List<Booking> latest = all.stream()
                    .sorted(Comparator.comparing(Booking::getBookedAt, Comparator.nullsLast(Comparator.reverseOrder())))
                    .limit(6)
                    .toList();

            req.setAttribute("rooms", rooms);
            req.setAttribute("floors", byFloor(rooms));
            req.setAttribute("roomState", roomState);
            req.setAttribute("busyTonight", busy);
            req.setAttribute("occupancy", rooms.isEmpty() ? 0 : Math.round(busy * 100.0 / rooms.size()));
            req.setAttribute("arrivals", arrivals);
            req.setAttribute("inHouse", inHouse);
            req.setAttribute("dueOut", inHouse.stream().filter(Booking::isDueOut).count());
            req.setAttribute("report", new Report(rooms, all));
            req.setAttribute("latest", latest);
            req.setAttribute("todayText", today.format(DateTimeFormatter.ofPattern("EEEE, d MMMM yyyy")));
            show(req, resp, "admin");
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }
}
