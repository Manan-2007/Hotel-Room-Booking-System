<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="My bookings" />
<c:set var="nav" value="mine" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head" style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:16px">
        <div>
            <h1>My bookings</h1>
            <p>${total} ${total == 1 ? 'booking' : 'bookings'} in your history. Open one to see the bill, change the dates or cancel.</p>
        </div>
        <a class="btn btn-primary" href="${ctx}/rooms"><svg class="i"><use href="${ico}#plus"/></svg>Book another room</a>
    </div>

    <c:choose>
        <c:when test="${total == 0}">
            <div class="card empty">
                <div class="empty-icon"><svg class="i i-lg"><use href="${ico}#calendar"/></svg></div>
                <h3>No bookings yet</h3>
                <p>Pick your dates and we'll show you which rooms are free.</p>
                <a class="btn btn-primary" href="${ctx}/rooms">Find a room</a>
            </div>
        </c:when>
        <c:otherwise>
            <section>
                <h2 style="font-size:26px">Coming up and current</h2>
                <c:choose>
                    <c:when test="${empty current}">
                        <div class="card empty"><p>Nothing coming up. <a href="${ctx}/rooms">Book your next stay</a>.</p></div>
                    </c:when>
                    <c:otherwise>
                        <div class="booking-grid">
                            <c:forEach items="${current}" var="b"><%@ include file="common/booking-card.jspf" %></c:forEach>
                        </div>
                    </c:otherwise>
                </c:choose>
            </section>

            <c:if test="${not empty past}">
                <section class="section" style="padding-top:48px">
                    <h2 style="font-size:26px">Past and cancelled</h2>
                    <div class="booking-grid">
                        <c:forEach items="${past}" var="b"><%@ include file="common/booking-card.jspf" %></c:forEach>
                    </div>
                </section>
            </c:if>
        </c:otherwise>
    </c:choose>
</div>

<%@ include file="common/footer.jspf" %>
