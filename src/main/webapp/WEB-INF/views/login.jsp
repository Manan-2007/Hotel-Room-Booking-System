<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Log in" />
<c:set var="nav" value="login" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="card auth">
        <div class="auth-photo" style="background-image:url('${ctx}/images/window.jpg')">
            <blockquote>
                <p>“We opened the window and the whole range was there.”</p>
                <span>A note in the Sagewood guest book</span>
            </blockquote>
        </div>
        <div class="auth-form">
            <h1>Guest login</h1>
            <p class="lead">
                <c:choose>
                    <c:when test="${not empty param.next}">Log in to carry on. You'll come straight back to where you were.</c:when>
                    <c:otherwise>Log in to book a room or see your bookings.</c:otherwise>
                </c:choose>
            </p>

            <c:if test="${not empty error}">
                <div class="notice notice-error" role="alert" style="margin-bottom:20px">
                    <span class="notice-icon"><svg class="i"><use href="${ico}#alert"/></svg></span>
                    <div><strong>Not logged in</strong><span><c:out value="${error}" />
                        <c:if test="${wrongPortal}"> <a href="${ctx}/admin/login">Go to the front desk login</a></c:if></span></div>
                </div>
            </c:if>

            <form method="post" action="${ctx}/login">
                <input type="hidden" name="next" value="${fn:escapeXml(param.next)}">
                <div class="field">
                    <label for="email">Email</label>
                    <input type="email" id="email" name="email" value="${fn:escapeXml(param.email)}"
                           autocomplete="email" required autofocus>
                </div>
                <div class="field">
                    <label for="password">Password</label>
                    <input type="password" id="password" name="password" autocomplete="current-password" required>
                </div>
                <button class="btn btn-primary btn-block" type="submit">Log in <svg class="i"><use href="${ico}#arrow"/></svg></button>
            </form>

            <c:url var="registerUrl" value="/register"><c:param name="next" value="${param.next}" /></c:url>
            <p class="auth-switch">New to Sagewood? <a href="${registerUrl}">Create an account</a></p>
            <p class="auth-switch" style="margin-top:6px">Hotel staff? <a href="${ctx}/admin/login">Front desk login</a></p>
        </div>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
