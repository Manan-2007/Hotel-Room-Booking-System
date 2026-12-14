<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Change booking ${booking.id}" />
<c:set var="nav" value="mine" />
<c:set var="adminNav" value="bookings" />
<c:set var="staff" value="${sessionScope.user.admin}" />
<c:choose>
    <c:when test="${staff}"><%@ include file="common/admin-header.jspf" %></c:when>
    <c:otherwise><%@ include file="common/header.jspf" %><div class="wrap"></c:otherwise>
</c:choose>
<c:set var="b" value="${booking}" />

<div class="page-head" style="padding-bottom:20px">
    <a class="crumb" href="${ctx}/booking?id=${b.id}"><svg class="i"><use href="${ico}#back"/></svg>Booking ${b.id}</a>
    <h1 style="${staff ? 'font-family:var(--sans);font-size:26px;font-weight:600' : ''}">Change your dates</h1>
    <p>Same room, same price per night. We check the new dates are free before saving.</p>
</div>

<div class="split">
    <section class="card card-pad">
        <form method="post" action="${ctx}/booking/edit">
            <input type="hidden" name="id" value="${b.id}">
            <div class="date-pair" style="margin-bottom:18px">
                <div class="cell"><label for="checkIn">New check-in</label>
                    <input type="date" id="checkIn" name="checkIn" value="${b.checkIn}" min="${tomorrow}" required></div>
                <div class="cell"><label for="checkOut">New check-out</label>
                    <input type="date" id="checkOut" name="checkOut" value="${b.checkOut}" min="${tomorrow}" required></div>
            </div>
            <div class="field">
                <label for="guests">Guests</label>
                <select id="guests" name="guests">
                    <c:forEach begin="1" end="${b.room.capacity}" var="g">
                        <option value="${g}" ${g == b.guests ? 'selected' : ''}>${g} ${g == 1 ? 'guest' : 'guests'}</option>
                    </c:forEach>
                </select>
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap">
                <button class="btn btn-primary" type="submit"><svg class="i"><use href="${ico}#check"/></svg>Save new dates</button>
                <a class="btn btn-ghost" href="${ctx}/booking?id=${b.id}">Keep my dates</a>
            </div>
        </form>
    </section>

    <aside class="card card-pad">
        <h3>Booked now</h3>
        <div style="display:flex;gap:12px;align-items:center;margin:14px 0">
            <span class="tile">${b.room.number}</span>
            <div><b>${b.room.type.label} room</b><div class="small muted">${b.checkInShort} to ${b.checkOutShort}</div></div>
        </div>
        <table class="bill">
            <tr><td>₹<fmt:formatNumber value="${b.pricePerNight}" pattern="#,##0" /> × ${b.nights} ${b.nights == 1 ? 'night' : 'nights'}</td>
                <td>₹<fmt:formatNumber value="${b.subtotal}" pattern="#,##0.00" /></td></tr>
            <tr><td>GST ${b.gstPercent}%</td><td>₹<fmt:formatNumber value="${b.gst}" pattern="#,##0.00" /></td></tr>
            <tr class="total"><td>Total now</td><td>₹<fmt:formatNumber value="${b.total}" pattern="#,##0.00" /></td></tr>
        </table>
        <p class="fine" style="text-align:left">The new total is worked out at ₹<fmt:formatNumber value="${b.pricePerNight}" pattern="#,##0" /> a night plus ${b.gstPercent}% GST.</p>
    </aside>
</div>

<c:choose>
    <c:when test="${staff}"><%@ include file="common/admin-footer.jspf" %></c:when>
    <c:otherwise></div><%@ include file="common/footer.jspf" %></c:otherwise>
</c:choose>
