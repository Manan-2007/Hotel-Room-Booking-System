package com.hotel.web;

import com.hotel.dao.UserDAO;
import com.hotel.model.User;
import com.hotel.util.PasswordUtil;
import com.hotel.util.Validator;

import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.sql.SQLException;

/**
 * Two separate logins, one for each interface:
 *   /login        guests (CUSTOMER accounts) -> the booking website
 *   /admin/login  the front desk (ADMIN accounts) -> the dashboard with every booking
 * GET shows the form, POST checks the email and password and starts the session.
 */
@WebServlet({"/login", "/admin/login"})
public class LoginServlet extends BaseServlet {
    private final UserDAO userDAO = new UserDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        User user = currentUser(req);
        if (user != null) {
            redirect(req, resp, user.isAdmin() ? "/admin" : "/");
            return;
        }
        show(req, resp, isDesk(req) ? "admin-login" : "login");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        boolean desk = isDesk(req);
        String view = desk ? "admin-login" : "login";
        String email = Validator.clean(req.getParameter("email")).toLowerCase();
        String password = req.getParameter("password");

        try {
            User user = userDAO.findByEmail(email);
            if (user == null || password == null || !PasswordUtil.matches(password, user.getPasswordHash())) {
                // the same message either way, so nobody can find out which emails have accounts
                req.setAttribute("error", "That email and password don't match an account.");
                show(req, resp, view);
                return;
            }
            // each login is only for its own kind of account
            if (desk && !user.isAdmin()) {
                req.setAttribute("error", "This login is for front desk staff. Guests log in on the website.");
                req.setAttribute("wrongPortal", true);
                show(req, resp, view);
                return;
            }
            if (!desk && user.isAdmin()) {
                req.setAttribute("error", "Front desk accounts use the front desk login.");
                req.setAttribute("wrongPortal", true);
                show(req, resp, view);
                return;
            }
            logIn(req, user);
            flash(req, user.isAdmin() ? "Welcome back. Here is today at Sagewood." : "Welcome back, " + user.getFirstName() + ".");
            String next = safeNext(req.getParameter("next"));
            redirect(req, resp, next != null ? next : (user.isAdmin() ? "/admin" : "/"));
        } catch (SQLException e) {
            throw new ServletException(e);
        }
    }

    /** true for /admin/login, the front desk's own login page. */
    private static boolean isDesk(HttpServletRequest req) {
        return req.getServletPath().equals("/admin/login");
    }

    /** Puts the user in the session. A new session ID is given out at login, so an old one can't be reused. */
    static void logIn(HttpServletRequest req, User user) {
        req.getSession();
        req.changeSessionId();
        req.getSession().setAttribute("user", user);
    }

    /**
     * Only lets "next" point to a page of this site, like /room?no=301,
     * never to another website (//evil.com or https://...).
     */
    static String safeNext(String next) {
        if (next == null || !next.startsWith("/") || next.startsWith("//") || next.contains("\\")) return null;
        return next;
    }
}
