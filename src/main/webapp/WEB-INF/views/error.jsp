<%@ page contentType="text/html;charset=UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="code" value="${pageContext.errorData.statusCode}" />
<c:set var="pageTitle" value="${code == 404 ? 'Page not found' : (code == 403 ? 'Staff only' : 'Something went wrong')}" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="error-page">
        <p class="error-code">${code}</p>
        <c:choose>
            <c:when test="${code == 404}">
                <h1>This page doesn't exist</h1>
                <p class="lead">The room or booking may have a different number, or the link is old.</p>
            </c:when>
            <c:when test="${code == 403}">
                <h1>This page is for front desk staff</h1>
                <p class="lead">Log in with a front desk account to open it.</p>
            </c:when>
            <c:otherwise>
                <h1>Something went wrong on our side</h1>
                <p class="lead">Your last action may not have been saved. Go back and try again.</p>
                <p class="small muted">Running this project yourself? Check that MySQL is running and that
                    src/main/resources/db.properties has the right user and password. The full error is in the Tomcat console.</p>
            </c:otherwise>
        </c:choose>
        <p style="margin-top:24px"><a class="btn" href="${ctx}/">Go to the home page</a></p>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
