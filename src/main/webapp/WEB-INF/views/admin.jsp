<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Front desk" />
<c:set var="nav" value="admin" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head">
        <h1>Front desk</h1>
        <p class="lead">${todayText}: arrivals, guests staying now and every booking.</p>
    </div>

    <dl class="stats">
        <div class="stat"><dt>Staying tonight</dt><dd>${report.inHouse} <small>of ${report.roomCount} rooms</small></dd></div>
        <div class="stat"><dt>To check in</dt><dd>${arrivals.size()}</dd></div>
        <div class="stat"><dt>Due to check out</dt><dd>${dueOut}</dd></div>
        <div class="stat"><dt>Booked revenue</dt><dd>₹<fmt:formatNumber value="${report.bookedRevenue}" pattern="#,##0" /></dd></div>
        <div class="stat"><dt>Paid so far</dt><dd>₹<fmt:formatNumber value="${report.collected}" pattern="#,##0" /></dd></div>
    </dl>

    <div class="desk-grid section">
        <div>
            <section>
                <h2>To check in</h2>
                <c:choose>
                    <c:when test="${empty arrivals}">
                        <div class="panel empty"><p>No guests waiting to check in.</p></div>
                    </c:when>
                    <c:otherwise>
                        <div class="table-wrap">
                            <table class="data">
                                <thead><tr>
                                    <th scope="col">Booking</th><th scope="col">Guest</th><th scope="col">Room</th>
                                    <th scope="col">Stay</th><th scope="col"><span class="sr-only">Action</span></th>
                                </tr></thead>
                                <tbody>
                                <c:forEach items="${arrivals}" var="b">
                                    <tr>
                                        <td><a href="${ctx}/booking?id=${b.id}">${b.id}</a></td>
                                        <td><c:out value="${b.guest.name}" /><br><span class="muted small"><c:out value="${b.guest.phone}" /></span></td>
                                        <td><span class="room-cell">${b.room.number}</span></td>
                                        <td class="small nowrap">${b.checkInText}<br>to ${b.checkOutText}</td>
                                        <td class="right">
                                            <form class="inline" method="post" action="${ctx}/admin/check-in">
                                                <input type="hidden" name="id" value="${b.id}">
                                                <button class="btn btn-small" type="submit">Check in</button>
                                            </form>
                                        </td>
                                    </tr>
                                </c:forEach>
                                </tbody>
                            </table>
                        </div>
                    </c:otherwise>
                </c:choose>
            </section>

            <section class="section">
                <h2>Staying now</h2>
                <c:choose>
                    <c:when test="${empty inHouse}">
                        <div class="panel empty"><p>No guests are checked in.</p></div>
                    </c:when>
                    <c:otherwise>
                        <div class="table-wrap">
                            <table class="data">
                                <thead><tr>
                                    <th scope="col">Booking</th><th scope="col">Guest</th><th scope="col">Room</th>
                                    <th scope="col">Leaves</th><th scope="col" class="right">Bill</th>
                                    <th scope="col"><span class="sr-only">Action</span></th>
                                </tr></thead>
                                <tbody>
                                <c:forEach items="${inHouse}" var="b">
                                    <tr class="${b.dueOut ? 'due' : ''}">
                                        <td><a href="${ctx}/booking?id=${b.id}">${b.id}</a></td>
                                        <td><c:out value="${b.guest.name}" /></td>
                                        <td><span class="room-cell">${b.room.number}</span></td>
                                        <td class="small nowrap">${b.checkOutText}<c:if test="${b.dueOut}"><br><strong>Due today</strong></c:if></td>
                                        <td class="right num">₹<fmt:formatNumber value="${b.total}" pattern="#,##0.00" /></td>
                                        <td class="right">
                                            <form class="inline" method="post" action="${ctx}/admin/check-out">
                                                <input type="hidden" name="id" value="${b.id}">
                                                <button class="btn btn-small" type="submit">Check out</button>
                                            </form>
                                        </td>
                                    </tr>
                                </c:forEach>
                                </tbody>
                            </table>
                        </div>
                    </c:otherwise>
                </c:choose>
            </section>
        </div>

        <aside>
            <h2>Key rack tonight</h2>
            <%@ include file="common/rack.jspf" %>
            <ul class="rack-legend">
                <li><span class="legend-key"></span>Free</li>
                <li><span class="legend-slip"></span>Held for an arrival</li>
                <li><span class="legend-empty"></span>Guest has the key</li>
            </ul>
        </aside>
    </div>

    <section class="section">
        <h2>Revenue by room type</h2>
        <div class="table-wrap">
            <table class="data">
                <thead><tr>
                    <th scope="col">Room type</th>
                    <th scope="col" class="right">Rooms</th>
                    <th scope="col" class="right">Bookings</th>
                    <th scope="col" class="right">Nights sold</th>
                    <th scope="col" class="right">Revenue with GST</th>
                </tr></thead>
                <tbody>
                <c:forEach items="${report.byType}" var="t">
                    <tr>
                        <th scope="row">${t.type.label}</th>
                        <td class="right num">${t.rooms}</td>
                        <td class="right num">${t.bookings}</td>
                        <td class="right num">${t.nights}</td>
                        <td class="right num">₹<fmt:formatNumber value="${t.revenue}" pattern="#,##0.00" /></td>
                    </tr>
                </c:forEach>
                </tbody>
                <tfoot><tr>
                    <td>All rooms</td>
                    <td class="right num">${report.roomCount}</td>
                    <td class="right num">${report.totalBookings - report.cancelled}</td>
                    <td></td>
                    <td class="right num">₹<fmt:formatNumber value="${report.bookedRevenue}" pattern="#,##0.00" /></td>
                </tr></tfoot>
            </table>
        </div>
        <p class="small muted" style="margin-top:8px">Cancelled bookings are left out. ${report.cancelled} of ${report.totalBookings} bookings were cancelled.</p>
    </section>

    <section class="section">
        <h2>All bookings</h2>
        <nav class="tabs" aria-label="Filter by status">
            <a href="${ctx}/admin" ${empty status ? 'aria-current="page"' : ''}>All (${report.totalBookings})</a>
            <c:forEach items="${statuses}" var="s">
                <a href="${ctx}/admin?status=${s}" ${status == s.toString() ? 'aria-current="page"' : ''}>${s.label} (${empty counts[s.toString()] ? 0 : counts[s.toString()]})</a>
            </c:forEach>
        </nav>
        <c:choose>
            <c:when test="${empty bookings}">
                <div class="panel empty"><p>No bookings with this status.</p></div>
            </c:when>
            <c:otherwise>
                <c:set var="list" value="${bookings}" />
                <%@ include file="common/booking-table.jspf" %>
            </c:otherwise>
        </c:choose>
    </section>
</div>

<%@ include file="common/footer.jspf" %>
