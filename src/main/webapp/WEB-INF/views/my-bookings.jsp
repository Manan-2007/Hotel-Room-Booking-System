<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="My bookings" />
<c:set var="nav" value="mine" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head">
        <h1>My bookings</h1>
        <p class="lead">${total} ${total == 1 ? 'booking' : 'bookings'} in your history.</p>
    </div>

    <c:choose>
        <c:when test="${total == 0}">
            <div class="panel empty">
                <p>You haven't booked a room yet. Pick your dates to see what's free.</p>
                <a class="btn" href="${ctx}/rooms">Find a room</a>
            </div>
        </c:when>
        <c:otherwise>
            <section>
                <div class="section-head">
                    <h2>Coming up and current</h2>
                    <a href="${ctx}/rooms">Book another room</a>
                </div>
                <c:choose>
                    <c:when test="${empty current}">
                        <div class="panel empty"><p>Nothing coming up.</p></div>
                    </c:when>
                    <c:otherwise>
                        <c:set var="list" value="${current}" />
                        <%@ include file="common/booking-table.jspf" %>
                    </c:otherwise>
                </c:choose>
            </section>

            <c:if test="${not empty past}">
                <section class="section">
                    <h2>Past and cancelled</h2>
                    <c:set var="list" value="${past}" />
                    <%@ include file="common/booking-table.jspf" %>
                </section>
            </c:if>
        </c:otherwise>
    </c:choose>
</div>

<%@ include file="common/footer.jspf" %>
