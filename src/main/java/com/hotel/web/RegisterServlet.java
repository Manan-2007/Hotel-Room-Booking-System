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
import java.sql.SQLIntegrityConstraintViolationException;
import java.util.LinkedHashMap;
import java.util.Map;

/** Customer registration. GET shows the form, POST checks every field and creates the account. */
@WebServlet("/register")
public class RegisterServlet extends BaseServlet {
    private final UserDAO userDAO = new UserDAO();

    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        if (currentUser(req) != null) {
            redirect(req, resp, "/");
            return;
        }
        show(req, resp, "register");
    }

    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        String name = Validator.clean(req.getParameter("name")).replaceAll("\\s+", " ");
        String email = Validator.clean(req.getParameter("email")).toLowerCase();
        String phone = Validator.clean(req.getParameter("phone"));
        String idProof = Validator.clean(req.getParameter("idProof")).toUpperCase();
        String password = req.getParameter("password");
        String confirm = req.getParameter("confirm");

        // field name -> what's wrong with it. The page shows each message under its own box.
        Map<String, String> errors = new LinkedHashMap<>();
        if (!Validator.isValidName(name))
            errors.put("name", "Use letters and spaces only, 2 to 60 characters.");
        if (!Validator.isValidEmail(email))
            errors.put("email", "Enter an email like name@example.com.");
        if (!Validator.isValidPhone(phone))
            errors.put("phone", "Enter a 10-digit mobile number starting with 6, 7, 8 or 9.");
        if (!Validator.isValidIdProof(idProof))
            errors.put("idProof", "Use 6 to 20 letters or digits, without spaces.");
        if (!Validator.isValidPassword(password))
            errors.put("password", "Use at least 6 characters.");
        else if (!password.equals(confirm))
            errors.put("confirm", "The two passwords are different.");

        try {
            if (!errors.containsKey("email") && userDAO.emailExists(email))
                errors.put("email", "There is already an account with this email. Log in instead.");

            if (errors.isEmpty()) {
                User user = new User(0, name, email, phone, idProof, User.Role.CUSTOMER);
                user.setPasswordHash(PasswordUtil.hash(password));
                user.setId(userDAO.insert(user));

                LoginServlet.logIn(req, user);
                flash(req, "Your account is ready, " + user.getFirstName() + ". Pick your dates to book a room.");
                String next = LoginServlet.safeNext(req.getParameter("next"));
                redirect(req, resp, next != null ? next : "/rooms");
                return;
            }
        } catch (SQLIntegrityConstraintViolationException e) {
            // two sign-ups with the same email at the same moment: the UNIQUE key on users.email stops the second
            errors.put("email", "There is already an account with this email. Log in instead.");
        } catch (SQLException e) {
            throw new ServletException(e);
        }

        req.setAttribute("errors", errors);
        show(req, resp, "register");
    }
}
