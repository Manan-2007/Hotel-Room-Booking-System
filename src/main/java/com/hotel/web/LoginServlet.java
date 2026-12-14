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

/** GET shows the login form. POST checks the email and password and starts the session. */
@WebServlet("/login")
public class LoginServlet extends BaseServlet {
    private final UserDAO userDAO = new UserDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        if (currentUser(req) != null) {
            redirect(req, resp, "/");
            return;
        }
        show(req, resp, "login");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String email = Validator.clean(req.getParameter("email")).toLowerCase();
        String password = req.getParameter("password");

        try {
            User user = userDAO.findByEmail(email);
            if (user == null || password == null || !PasswordUtil.matches(password, user.getPasswordHash())) {
                // the same message either way, so nobody can find out which emails have accounts
                req.setAttribute("error", "That email and password don't match an account.");
                show(req, resp, "login");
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
