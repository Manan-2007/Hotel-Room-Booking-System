<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Bookings" />
<c:set var="adminNav" value="bookings" />
<%@ include file="common/admin-header.jspf" %>

<div class="admin-top">
    <div>
        <h1>Bookings</h1>
        <p>Find any booking, check guests in and out, and open the bill.</p>
    </div>
</div>

<section class="panel">
    <div class="toolbar">
        <form class="search-pill" method="get" action="${ctx}/admin/bookings" role="search">
            <svg class="i"><use href="${ico}#search"/></svg>
            <label class="sr-only" for="q">Search bookings</label>
            <input type="search" id="q" name="q" value="${fn:escapeXml(q)}" placeholder="Name, email, booking or room">
            <c:if test="${not empty status}"><input type="hidden" name="status" value="${status}"></c:if>
            <button class="btn btn-primary" type="submit">Search</button>
        </form>
        <nav class="segmented" aria-label="Filter by status">
            <%-- c:url builds each tab's link and URL-encodes the search text --%>
            <c:url var="tabUrl" value="/admin/bookings"><c:if test="${not empty q}"><c:param name="q" value="${q}" /></c:if></c:url>
            <a href="${fn:escapeXml(tabUrl)}" ${empty status ? 'aria-current="page"' : ''}>All <span class="count">${allCount}</span></a>
            <c:forEach items="${statuses}" var="s">
                <c:url var="tabUrl" value="/admin/bookings"><c:param name="status" value="${s}" /><c:if test="${not empty q}"><c:param name="q" value="${q}" /></c:if></c:url>
                <a href="${fn:escapeXml(tabUrl)}" ${status == s.toString() ? 'aria-current="page"' : ''}>${s.label} <span class="count">${empty counts[s.toString()] ? 0 : counts[s.toString()]}</span></a>
            </c:forEach>
        </nav>
    </div>

    <c:choose>
        <c:when test="${empty bookings}">
            <div class="empty">
                <div class="empty-icon"><svg class="i i-lg"><use href="${ico}#search"/></svg></div>
                <h3>No bookings match</h3>
                <p>Try part of the guest's name, their email, a booking ID like 1005 or a room number like 302.</p>
                <a class="btn btn-secondary" href="${ctx}/admin/bookings">Show every booking</a>
            </div>
        </c:when>
        <c:otherwise>
            <div class="table-wrap">
                <table class="table">
                    <thead>
                    <tr>
                        <th scope="col">Booking</th>
                        <th scope="col">Guest</th>
                        <th scope="col">Room</th>
                        <th scope="col">Stay</th>
                        <th scope="col" class="right">Total</th>
                        <th scope="col">Status</th>
                        <th scope="col" class="right"><span class="sr-only">Actions</span></th>
                    </tr>
                    </thead>
                    <tbody>
                    <c:forEach items="${bookings}" var="b">
                        <tr>
                            <td><a href="${ctx}/booking?id=${b.id}">#${b.id}</a></td>
                            <td class="guest"><b><c:out value="${b.guest.name}" /></b><span><c:out value="${b.guest.email}" /></span></td>
                            <td class="nowrap"><span class="room-chip">${b.room.number}</span> <span class="small muted">${b.room.type.label}</span></td>
                            <td>
                                <div class="stay-cell"><span class="date-cell">${b.checkInShort}</span><svg class="i"><use href="${ico}#arrow"/></svg><span class="date-cell">${b.checkOutShort}</span></div>
                                <span class="tiny muted">${b.nights} ${b.nights == 1 ? 'night' : 'nights'}, ${b.guests} ${b.guests == 1 ? 'guest' : 'guests'}</span>
                            </td>
                            <td class="right num nowrap">₹<fmt:formatNumber value="${b.total}" pattern="#,##0.00" /></td>
                            <td><span class="status status-${b.statusLabel == 'No-show' ? 'noshow' : b.statusCss}">${b.statusLabel}</span></td>
                            <td>
                                <div class="row-actions">
                                    <c:if test="${b.canCheckIn()}">
                                        <form class="inline" method="post" action="${ctx}/admin/check-in">
                                            <input type="hidden" name="id" value="${b.id}"><input type="hidden" name="back" value="bookings">
                                            <button class="btn btn-primary btn-sm" type="submit">Check in</button>
                                        </form>
                                    </c:if>
                                    <c:if test="${b.canCheckOut()}">
                                        <form class="inline" method="post" action="${ctx}/admin/check-out">
                                            <input type="hidden" name="id" value="${b.id}"><input type="hidden" name="back" value="bookings">
                                            <button class="btn btn-secondary btn-sm" type="submit">Check out</button>
                                        </form>
                                    </c:if>
                                    <a class="icon-btn" href="${ctx}/booking?id=${b.id}" title="Open booking ${b.id}"><svg class="i"><use href="${ico}#arrow"/></svg><span class="sr-only">Open booking ${b.id}</span></a>
                                </div>
                            </td>
                        </tr>
                    </c:forEach>
                    </tbody>
                </table>
            </div>
        </c:otherwise>
    </c:choose>
</section>

<%@ include file="common/admin-footer.jspf" %>
