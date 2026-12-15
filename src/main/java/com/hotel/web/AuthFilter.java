package com.hotel.web;

import com.hotel.model.User;

import jakarta.servlet.Filter;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.ServletRequest;
import jakarta.servlet.ServletResponse;
import jakarta.servlet.annotation.WebFilter;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;

/**
 * Runs before the servlets of the pages below. Not logged in -> sent to the right login page
 * (and brought back afterwards): /admin/login for front desk pages, /login for guest pages.
 * /admin pages also need an ADMIN account.
 *
 * Filter is an interface: we implement its doFilter() method, and Tomcat calls it.
 */
@WebFilter(urlPatterns = {"/book", "/booking", "/booking/*", "/my-bookings", "/cancel", "/admin", "/admin/*"})
public class AuthFilter implements Filter {

    @Override
    public void doFilter(ServletRequest request, ServletResponse response, FilterChain chain)
            throws IOException, ServletException {
        HttpServletRequest req = (HttpServletRequest) request;
        HttpServletResponse resp = (HttpServletResponse) response;

        String path = req.getServletPath();
        if (path.equals("/admin/login")) {     // the front desk's login page must stay open
            chain.doFilter(request, response);
            return;
        }

        HttpSession session = req.getSession(false);
        User user = (session == null) ? null : (User) session.getAttribute("user");
        boolean deskPage = path.equals("/admin") || path.startsWith("/admin/");

        if (user == null) {
            // front desk pages go to the front desk login, guest pages to the guest login
            String login = req.getContextPath() + (deskPage ? "/admin/login" : "/login");
            if ("GET".equals(req.getMethod())) {
                String page = req.getServletPath() + (req.getQueryString() == null ? "" : "?" + req.getQueryString());
                login += "?next=" + URLEncoder.encode(page, StandardCharsets.UTF_8);
            }
            resp.sendRedirect(login);
            return;
        }
        if (deskPage && !user.isAdmin()) {
            resp.sendError(HttpServletResponse.SC_FORBIDDEN);
            return;
        }

        // pages with personal details: don't let the browser keep a copy after logout
        resp.setHeader("Cache-Control", "no-store");
        chain.doFilter(request, response); // logged in: carry on to the servlet
    }
}
