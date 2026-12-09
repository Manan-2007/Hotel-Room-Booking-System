<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Log in" />
<c:set var="nav" value="login" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="auth">
        <div class="panel">
            <h1>Log in</h1>
            <c:if test="${not empty param.next and empty error}">
                <p class="muted">Log in to carry on. You'll come straight back to where you were.</p>
            </c:if>
            <c:if test="${not empty error}">
                <p class="flash flash-error" role="alert"><c:out value="${error}" /></p>
            </c:if>

            <form method="post" action="${ctx}/login" style="margin-top:20px">
                <input type="hidden" name="next" value="<c:out value='${param.next}' />">
                <div class="field">
                    <label for="email">Email</label>
                    <input type="email" id="email" name="email" value="<c:out value='${param.email}' />"
                           autocomplete="email" required autofocus>
                </div>
                <div class="field">
                    <label for="password">Password</label>
                    <input type="password" id="password" name="password" autocomplete="current-password" required>
                </div>
                <button class="btn btn-block" type="submit">Log in</button>
            </form>
        </div>
        <div class="auth-foot">
            <c:url var="registerUrl" value="/register"><c:param name="next" value="${param.next}" /></c:url>
            <p>New here? <a href="${empty param.next ? ctx.concat('/register') : registerUrl}">Create an account</a></p>
        </div>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
