package com.hotel.web;

import com.hotel.model.User;

import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

/** Ends the session, so the next visitor on this computer isn't logged in. */
@WebServlet("/logout")
public class LogoutServlet extends BaseServlet {

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws IOException {
        User user = currentUser(req);
        HttpSession session = req.getSession(false);
        if (session != null) session.invalidate();
        flash(req, "You're logged out."); // goes into a new, empty session
        // the front desk goes back to its own login page, guests to the website
        redirect(req, resp, user != null && user.isAdmin() ? "/admin/login" : "/");
    }
}
