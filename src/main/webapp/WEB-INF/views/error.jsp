<%@ page contentType="text/html;charset=UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="code" value="${pageContext.errorData.statusCode}" />
<c:set var="pageTitle" value="${code == 404 ? 'Page not found' : (code == 403 ? 'Staff only' : 'Something went wrong')}" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="card error-page">
        <p class="error-code">${code}</p>
        <c:choose>
            <c:when test="${code == 404}">
                <h1>We couldn't find that page</h1>
                <p class="lead" style="margin:0 auto 22px">The room or booking may have a different number, or the link is old.</p>
            </c:when>
            <c:when test="${code == 403}">
                <h1>This page is for the front desk</h1>
                <p class="lead" style="margin:0 auto 22px">Log in with a front desk account to open it.</p>
            </c:when>
            <c:otherwise>
                <h1>Something went wrong on our side</h1>
                <p class="lead" style="margin:0 auto 14px">Your last action may not have been saved. Go back and try again.</p>
                <p class="small muted" style="margin:0 auto 22px">Running this project yourself? Check that MySQL is running and that
                    src/main/resources/db.properties has the right user and password. The full error is in the Tomcat console.</p>
            </c:otherwise>
        </c:choose>
        <a class="btn btn-primary" href="${ctx}/">Go to the home page</a>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
