package com.hotel.web;

import com.hotel.dao.RoomDAO;
import com.hotel.model.Room;
import com.hotel.model.RoomType;
import com.hotel.util.Validator;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;
import java.sql.SQLIntegrityConstraintViolationException;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Front desk: add a room (/admin/rooms/new) or edit one (/admin/rooms/edit?no=301).
 * GET shows the form, POST checks every field and runs INSERT or UPDATE.
 */
@WebServlet({"/admin/rooms/new", "/admin/rooms/edit"})
public class RoomFormServlet extends BaseServlet {
    private final RoomDAO roomDAO = new RoomDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        Map<String, String> form = new LinkedHashMap<>();
        if (isEdit(req)) {
            try {
                Room room = roomDAO.findByNumber(intParam(req, "no"));
                if (room == null) {
                    resp.sendError(HttpServletResponse.SC_NOT_FOUND);
                    return;
                }
                form.put("number", String.valueOf(room.getNumber()));
                form.put("type", room.getType().name());
                form.put("price", String.valueOf((int) room.getPricePerNight()));
                form.put("capacity", String.valueOf(room.getCapacity()));
                form.put("bedType", room.getBedType());
                form.put("size", String.valueOf(room.getSizeSqft()));
                form.put("view", room.getView());
                form.put("amenities", room.getAmenities());
                form.put("description", room.getDescription());
                form.put("photo", room.getPhoto());
            } catch (SQLException e) {
                throw new ServletException(e);
            }
        } else {
            form.put("type", "DOUBLE");
            form.put("capacity", "2");
            form.put("amenities", "Wi-Fi, Air conditioning, Smart TV, Tea and coffee");
            form.put("photo", "double-1");
        }
        showForm(req, resp, form, new LinkedHashMap<>());
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        boolean edit = isEdit(req);
        Map<String, String> form = new LinkedHashMap<>();
        for (String field : new String[]{"number", "type", "price", "capacity", "bedType", "size",
                                         "view", "amenities", "description", "photo"})
            form.put(field, Validator.clean(req.getParameter(field)));

        Map<String, String> errors = new LinkedHashMap<>();
        int number = toInt(form.get("number"));
        RoomType type = RoomsServlet.parseType(form.get("type"));
        int price = toInt(form.get("price"));
        int capacity = toInt(form.get("capacity"));
        int size = toInt(form.get("size"));

        if (number < 101 || number > 999 || number % 100 == 0)
            errors.put("number", "Use 3 digits: the floor, then the room, like 205.");
        if (type == null)
            errors.put("type", "Pick a room type.");
        if (price < 500 || price > 100000)
            errors.put("price", "Between ₹500 and ₹1,00,000 a night.");
        if (capacity < 1 || capacity > 6)
            errors.put("capacity", "Between 1 and 6 guests.");
        if (size < 80 || size > 3000)
            errors.put("size", "Between 80 and 3,000 sq ft.");
        if (!lengthBetween(form.get("bedType"), 3, 40))
            errors.put("bedType", "3 to 40 characters, e.g. King bed.");
        if (!lengthBetween(form.get("view"), 3, 30))
            errors.put("view", "3 to 30 characters, e.g. Valley.");
        if (!lengthBetween(form.get("amenities"), 3, 200))
            errors.put("amenities", "List them with commas, up to 200 characters.");
        if (!lengthBetween(form.get("description"), 10, 300))
            errors.put("description", "10 to 300 characters.");
        if (!allPhotos().contains(form.get("photo")))
            errors.put("photo", "Pick one of the photos.");

        if (errors.isEmpty()) {
            Room room = new Room(number, type, price, capacity, form.get("bedType"), size, form.get("view"),
                    form.get("amenities"), form.get("description"), form.get("photo"));
            try {
                if (edit) {
                    if (!roomDAO.update(room)) {
                        resp.sendError(HttpServletResponse.SC_NOT_FOUND);
                        return;
                    }
                    flash(req, "Room " + number + " is saved. Existing bookings keep the price they were booked at.");
                } else {
                    roomDAO.insert(room);
                    flash(req, "Room " + number + " is added and can be booked now.");
                }
                redirect(req, resp, "/admin/rooms");
                return;
            } catch (SQLIntegrityConstraintViolationException e) {
                errors.put("number", "Room " + number + " already exists.");
            } catch (SQLException e) {
                throw new ServletException(e);
            }
        }
        showForm(req, resp, form, errors);
    }

    private void showForm(HttpServletRequest req, HttpServletResponse resp, Map<String, String> form,
                          Map<String, String> errors) throws ServletException, IOException {
        req.setAttribute("form", form);
        req.setAttribute("errors", errors);
        req.setAttribute("edit", isEdit(req));
        req.setAttribute("types", RoomType.values());
        req.setAttribute("photos", allPhotos());
        show(req, resp, "admin-room-form");
    }

    private boolean isEdit(HttpServletRequest req) {
        return req.getServletPath().endsWith("/edit");
    }

    /** Every room photo there is: single-1, single-2, double-1... */
    private static List<String> allPhotos() {
        List<String> photos = new ArrayList<>();
        for (RoomType t : RoomType.values())
            for (String p : t.getPhotos()) photos.add(p);
        return photos;
    }

    private static int toInt(String s) {
        try {
            return Integer.parseInt(s);
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    private static boolean lengthBetween(String s, int min, int max) {
        return s != null && s.length() >= min && s.length() <= max;
    }
}
