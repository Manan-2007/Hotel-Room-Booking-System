package com.hotel.web;

import com.hotel.model.Room;
import com.hotel.model.User;

import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Parent class of every servlet in the project (inheritance): small helpers they all need,
 * so each servlet only contains its own page's logic.
 */
public abstract class BaseServlet extends HttpServlet {

    /** Shows /WEB-INF/views/NAME.jsp. Pages inside WEB-INF can't be opened directly, only through a servlet. */
    protected void show(HttpServletRequest req, HttpServletResponse resp, String name)
            throws ServletException, IOException {
        req.getRequestDispatcher("/WEB-INF/views/" + name + ".jsp").forward(req, resp);
    }

    /** Sends the browser to another page of the site. Used after every form POST (Post/Redirect/Get). */
    protected void redirect(HttpServletRequest req, HttpServletResponse resp, String path) throws IOException {
        resp.sendRedirect(req.getContextPath() + path);
    }

    /** The logged-in user, or null. */
    protected User currentUser(HttpServletRequest req) {
        HttpSession session = req.getSession(false);
        return session == null ? null : (User) session.getAttribute("user");
    }

    /** A message for the top of the next page. It's kept in the session because a redirect starts a new request. */
    protected void flash(HttpServletRequest req, String message) {
        req.getSession().setAttribute("flashSuccess", message);
    }

    protected void flashError(HttpServletRequest req, String message) {
        req.getSession().setAttribute("flashError", message);
    }

    /** Reads a date (yyyy-MM-dd, as sent by <input type="date">). Gives the fallback if it's missing or wrong. */
    protected LocalDate dateParam(HttpServletRequest req, String name, LocalDate fallback) {
        try {
            String value = req.getParameter(name);
            return (value == null || value.isBlank()) ? fallback : LocalDate.parse(value);
        } catch (DateTimeParseException e) {
            return fallback;
        }
    }

    /** Reads a whole number, or gives -1 if it's missing or not a number. */
    protected int intParam(HttpServletRequest req, String name) {
        try {
            return Integer.parseInt(req.getParameter(name));
        } catch (NumberFormatException e) { // also thrown for null
            return -1;
        }
    }

    /** Groups rooms by floor for the key rack, top floor first: {4=[401], 3=[301, 302], 2=[...], 1=[...]} */
    protected static Map<Integer, List<Room>> byFloor(List<Room> rooms) {
        Map<Integer, List<Room>> floors = new TreeMap<>(Comparator.reverseOrder());
        for (Room r : rooms)
            floors.computeIfAbsent(r.getFloor(), f -> new ArrayList<>()).add(r);
        return floors;
    }
}
