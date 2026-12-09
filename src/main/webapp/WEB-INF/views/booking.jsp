<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Booking ${booking.id}" />
<c:set var="nav" value="${sessionScope.user.admin ? 'admin' : 'mine'}" />
<%@ include file="common/header.jspf" %>
<c:set var="b" value="${booking}" />

<div class="wrap">
    <div class="page-head">
        <p class="crumb">
            <c:choose>
                <c:when test="${me.admin}"><a href="${ctx}/admin">Front desk</a></c:when>
                <c:otherwise><a href="${ctx}/my-bookings">My bookings</a></c:otherwise>
            </c:choose>
        </p>
    </div>

    <div class="split">
        <article class="folio">
            <div class="folio-head">
                <div>
                    <h1>Booking ${b.id}</h1>
                    <p>Booked ${b.bookedAtText}</p>
                </div>
                <span class="badge badge-${b.statusCss}">${b.statusLabel}</span>
            </div>

            <div class="folio-cols">
                <section>
                    <h3>Guest</h3>
                    <dl>
                        <div><dt>Name</dt><dd><c:out value="${b.guest.name}" /></dd></div>
                        <div><dt>Mobile</dt><dd><c:out value="${b.guest.phone}" /></dd></div>
                        <div><dt>Email</dt><dd><c:out value="${b.guest.email}" /></dd></div>
                        <div><dt>ID proof</dt><dd><c:out value="${b.guest.maskedIdProof}" /></dd></div>
                    </dl>
                </section>
                <section>
                    <h3>Stay</h3>
                    <dl>
                        <div><dt>Room</dt><dd>${b.room.number}, ${b.room.type.label}</dd></div>
                        <div><dt>Check-in</dt><dd>${b.checkInText}</dd></div>
                        <div><dt>Check-out</dt><dd>${b.checkOutText}</dd></div>
                        <div><dt>Guests</dt><dd>${b.guests}</dd></div>
                    </dl>
                </section>
            </div>

            <table class="bill">
                <tr>
                    <td>Room rent, ₹<fmt:formatNumber value="${b.pricePerNight}" pattern="#,##0" /> × ${b.nights} ${b.nights == 1 ? 'night' : 'nights'}</td>
                    <td>₹<fmt:formatNumber value="${b.subtotal}" pattern="#,##0.00" /></td>
                </tr>
                <tr>
                    <td>GST ${b.gstPercent}%</td>
                    <td>₹<fmt:formatNumber value="${b.gst}" pattern="#,##0.00" /></td>
                </tr>
                <tr class="total">
                    <td>${b.status == 'CHECKED_OUT' ? 'Total paid' : (b.status == 'CANCELLED' ? 'Total (not charged)' : 'Total to pay at check-out')}</td>
                    <td>₹<fmt:formatNumber value="${b.total}" pattern="#,##0.00" /></td>
                </tr>
            </table>
            <p class="small muted">Check-in from 12:00 noon, check-out by 11:00 am. Press Ctrl+P (or Cmd+P) to print this bill.</p>
        </article>

        <aside class="aside">
            <c:if test="${b.canCancel() or (me.admin and (b.canCheckIn() or b.canCheckOut()))}">
                <div class="panel">
                    <h2>What next</h2>
                    <c:if test="${b.status == 'BOOKED' and not me.admin}">
                        <p class="small">Check in from 12:00 noon on ${b.checkInText}. Bring the ID you registered with (<c:out value="${b.guest.maskedIdProof}" />).</p>
                    </c:if>
                    <div class="actions">
                        <c:if test="${me.admin and b.canCheckIn()}">
                            <form method="post" action="${ctx}/admin/check-in">
                                <input type="hidden" name="id" value="${b.id}">
                                <input type="hidden" name="back" value="booking">
                                <button class="btn btn-block" type="submit">Check in</button>
                            </form>
                        </c:if>
                        <c:if test="${me.admin and b.canCheckOut()}">
                            <form method="post" action="${ctx}/admin/check-out">
                                <input type="hidden" name="id" value="${b.id}">
                                <input type="hidden" name="back" value="booking">
                                <button class="btn btn-block" type="submit">Check out and take payment</button>
                            </form>
                        </c:if>
                        <c:if test="${b.canCancel()}">
                            <form method="post" action="${ctx}/cancel">
                                <input type="hidden" name="id" value="${b.id}">
                                <button class="btn btn-danger btn-block" type="submit">Cancel booking</button>
                            </form>
                            <p class="small muted" style="margin:0">Free to cancel until the day before check-in.</p>
                        </c:if>
                    </div>
                </div>
            </c:if>

            <div class="panel">
                <h2>History</h2>
                <ol class="timeline">
                    <li>Booked<span class="when">${b.bookedAtText}</span></li>
                    <c:if test="${not empty b.checkedInAt}"><li>Checked in<span class="when">${b.checkedInAtText}</span></li></c:if>
                    <c:if test="${not empty b.checkedOutAt}"><li>Checked out and paid<span class="when">${b.checkedOutAtText}</span></li></c:if>
                    <c:if test="${not empty b.cancelledAt}"><li class="cancelled">Cancelled<span class="when">${b.cancelledAtText}</span></li></c:if>
                </ol>
            </div>
        </aside>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
