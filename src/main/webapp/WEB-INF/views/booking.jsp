<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Booking ${booking.id}" />
<c:set var="nav" value="mine" />
<c:set var="adminNav" value="bookings" />
<c:set var="staff" value="${sessionScope.user.admin}" />
<%-- the front desk sees this page inside its sidebar layout, guests inside the website --%>
<c:choose>
    <c:when test="${staff}"><%@ include file="common/admin-header.jspf" %></c:when>
    <c:otherwise><%@ include file="common/header.jspf" %><div class="wrap"></c:otherwise>
</c:choose>
<c:set var="b" value="${booking}" />

<div class="page-head" style="padding-bottom:20px">
    <a class="crumb" href="${ctx}${staff ? '/admin/bookings' : '/my-bookings'}"><svg class="i"><use href="${ico}#back"/></svg>${staff ? 'All bookings' : 'My bookings'}</a>
    <h1 style="${staff ? 'font-family:var(--sans);font-size:26px;font-weight:600' : ''}">Booking ${b.id}</h1>
    <p>Booked ${b.bookedAtText}</p>
</div>

<div class="split">
    <article class="card order">
        <div class="order-head">
            <span class="tile">${b.room.number}</span>
            <div class="who">
                <h2>${b.room.type.label} room ${b.room.number}</h2>
                <p><c:out value="${b.guest.name}" />, ${b.guests} ${b.guests == 1 ? 'guest' : 'guests'}</p>
            </div>
            <span class="status status-${b.statusLabel == 'No-show' ? 'noshow' : b.statusCss}">${b.statusLabel}</span>
        </div>
        <div class="order-photo"><img src="${ctx}/images/rooms/${b.room.photo}.jpg" alt="Room ${b.room.number}"></div>

        <div class="order-body">
            <dl class="kv">
                <div><dt>Check-in</dt><dd>${b.checkInText}</dd></div>
                <div><dt>Check-out</dt><dd>${b.checkOutText}</dd></div>
                <div><dt>Nights</dt><dd>${b.nights}</dd></div>
                <div><dt>Mobile</dt><dd><c:out value="${b.guest.phone}" /></dd></div>
                <div><dt>Email</dt><dd><c:out value="${b.guest.email}" /></dd></div>
                <div><dt>ID proof</dt><dd><c:out value="${b.guest.maskedIdProof}" /></dd></div>
            </dl>

            <div class="bill-box">
                <div class="items-head"><span>Item</span><span>Amount</span></div>
                <table class="bill">
                    <tr><td>Room rent, ₹<fmt:formatNumber value="${b.pricePerNight}" pattern="#,##0" /> × ${b.nights} ${b.nights == 1 ? 'night' : 'nights'}</td>
                        <td>₹<fmt:formatNumber value="${b.subtotal}" pattern="#,##0.00" /></td></tr>
                    <tr><td>GST ${b.gstPercent}%</td>
                        <td>₹<fmt:formatNumber value="${b.gst}" pattern="#,##0.00" /></td></tr>
                    <tr class="total">
                        <td>${b.status == 'CHECKED_OUT' ? 'Paid' : (b.status == 'CANCELLED' ? 'Total (not charged)' : 'To pay at check-out')}</td>
                        <td>₹<fmt:formatNumber value="${b.total}" pattern="#,##0.00" /></td>
                    </tr>
                </table>
            </div>
        </div>

        <c:if test="${b.canChange() or (staff and (b.canCheckIn() or b.canCheckOut()))}">
            <div class="order-foot">
                <c:if test="${staff and b.canCheckIn()}">
                    <form method="post" action="${ctx}/admin/check-in" style="flex:1 1 160px;display:flex">
                        <input type="hidden" name="id" value="${b.id}"><input type="hidden" name="back" value="booking">
                        <button class="btn btn-primary btn-block" type="submit"><svg class="i"><use href="${ico}#key"/></svg>Check in</button>
                    </form>
                </c:if>
                <c:if test="${staff and b.canCheckOut()}">
                    <form method="post" action="${ctx}/admin/check-out" style="flex:1 1 160px;display:flex">
                        <input type="hidden" name="id" value="${b.id}"><input type="hidden" name="back" value="booking">
                        <button class="btn btn-primary btn-block" type="submit"><svg class="i"><use href="${ico}#rupee"/></svg>Check out and take payment</button>
                    </form>
                </c:if>
                <c:if test="${b.canChange()}">
                    <a class="btn btn-secondary" href="${ctx}/booking/edit?id=${b.id}"><svg class="i"><use href="${ico}#calendar"/></svg>Change dates</a>
                    <form method="post" action="${ctx}/cancel" style="flex:1 1 160px;display:flex">
                        <input type="hidden" name="id" value="${b.id}">
                        <button class="btn btn-danger btn-block" type="submit"><svg class="i"><use href="${ico}#x"/></svg>Cancel booking</button>
                    </form>
                </c:if>
            </div>
        </c:if>
    </article>

    <div class="aside-stack">
        <section class="card card-pad">
            <h3 style="margin-bottom:16px">History</h3>
            <ol class="timeline">
                <li><b>Booked</b><span>${b.bookedAtText}</span></li>
                <c:if test="${not empty b.checkedInAt}"><li><b>Checked in</b><span>${b.checkedInAtText}</span></li></c:if>
                <c:if test="${not empty b.checkedOutAt}"><li><b>Checked out and paid</b><span>${b.checkedOutAtText}</span></li></c:if>
                <c:if test="${not empty b.cancelledAt}"><li class="cancelled"><b>Cancelled</b><span>${b.cancelledAtText}</span></li></c:if>
            </ol>
        </section>
        <section class="card card-pad">
            <h3 style="margin-bottom:12px">Good to know</h3>
            <ul class="policy">
                <li><svg class="i"><use href="${ico}#clock"/></svg><span class="small">Check-in from 12:00 noon, check-out by 11:00 am.</span></li>
                <c:if test="${b.canChange()}">
                    <li><svg class="i"><use href="${ico}#calendar"/></svg><span class="small">You can change the dates or cancel until the day before check-in.</span></li>
                </c:if>
                <li><svg class="i"><use href="${ico}#print"/></svg><span class="small">To keep a copy, print this page (Ctrl+P or Cmd+P). Only the bill is printed.</span></li>
            </ul>
        </section>
    </div>
</div>

<c:choose>
    <c:when test="${staff}"><%@ include file="common/admin-footer.jspf" %></c:when>
    <c:otherwise></div><%@ include file="common/footer.jspf" %></c:otherwise>
</c:choose>
