<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Dashboard" />
<c:set var="adminNav" value="dashboard" />
<%@ include file="common/admin-header.jspf" %>

<div class="admin-top">
    <div>
        <h1>Dashboard</h1>
        <p>Tonight's rooms, today's arrivals and departures, and how the house is doing.</p>
    </div>
    <div class="top-actions">
        <span class="date-chip"><svg class="i"><use href="${ico}#calendar"/></svg>${todayText}</span>
        <a class="btn btn-primary btn-sm" href="${ctx}/admin/bookings"><svg class="i"><use href="${ico}#list"/></svg>All bookings</a>
    </div>
</div>

<div class="stats">
    <div class="stat">
        <div class="stat-icon tint-sage"><svg class="i"><use href="${ico}#bed"/></svg></div>
        <b data-count>${busyTonight} <small>of ${report.roomCount}</small></b><span>Taken tonight, ${occupancy}%</span>
    </div>
    <div class="stat">
        <div class="stat-icon tint-moss"><svg class="i"><use href="${ico}#key"/></svg></div>
        <b data-count>${arrivals.size()}</b><span>To check in</span>
    </div>
    <div class="stat">
        <div class="stat-icon tint-sand"><svg class="i"><use href="${ico}#logout"/></svg></div>
        <b data-count>${dueOut}</b><span>Due to check out today</span>
    </div>
    <div class="stat">
        <div class="stat-icon tint-sage"><svg class="i"><use href="${ico}#rupee"/></svg></div>
        <b data-count>₹<fmt:formatNumber value="${report.bookedRevenue}" pattern="#,##0" /></b><span>Booked revenue, with GST</span>
    </div>
    <div class="stat">
        <div class="stat-icon tint-clay"><svg class="i"><use href="${ico}#check"/></svg></div>
        <b data-count>₹<fmt:formatNumber value="${report.collected}" pattern="#,##0" /></b><span>Paid at check-out</span>
    </div>
</div>

<div class="dash-grid">
    <section class="panel">
        <div class="panel-head">
            <div><h2>Room status tonight</h2><p>Click a room to open its page.</p></div>
        </div>
        <div class="panel-body">
            <div class="board">
                <c:forEach items="${floors}" var="floor">
                    <div class="board-row">
                        <span class="board-floor">Floor ${floor.key}</span>
                        <div class="board-tiles">
                            <c:forEach items="${floor.value}" var="r">
                                <c:set var="state" value="${roomState[r.number]}" />
                                <a class="rtile rtile-${state}" href="${ctx}/room?no=${r.number}">
                                    <b>${r.number}</b>
                                    <span>${state == 'free' ? 'Free' : (state == 'arriving' ? 'Arriving' : (state == 'leaving' ? 'Leaving today' : 'Occupied'))}</span>
                                </a>
                            </c:forEach>
                        </div>
                    </div>
                </c:forEach>
            </div>
            <ul class="legend">
                <li><i style="background:var(--white);border:1px solid var(--line)"></i>Free</li>
                <li><i style="background:var(--mist)"></i>Guest arriving</li>
                <li><i style="background:var(--sage-600)"></i>Occupied</li>
                <li><i style="background:var(--sand)"></i>Leaving today</li>
            </ul>
        </div>
    </section>

    <div style="display:grid;gap:18px;align-content:start">
        <section class="panel">
            <div class="panel-head"><h2>To check in</h2><span class="status status-booked">${arrivals.size()}</span></div>
            <div class="panel-body">
                <c:choose>
                    <c:when test="${empty arrivals}"><p class="muted small" style="margin:0">Nobody is waiting to check in.</p></c:when>
                    <c:otherwise>
                        <ul class="mini-list">
                            <c:forEach items="${arrivals}" var="b">
                                <li>
                                    <span class="tile tile-moss">${b.room.number}</span>
                                    <div class="who"><b><c:out value="${b.guest.name}" /></b><span>Until ${b.checkOutShort}, <a href="${ctx}/booking?id=${b.id}">#${b.id}</a></span></div>
                                    <form class="inline" method="post" action="${ctx}/admin/check-in">
                                        <input type="hidden" name="id" value="${b.id}">
                                        <button class="btn btn-primary btn-sm" type="submit">Check in</button>
                                    </form>
                                </li>
                            </c:forEach>
                        </ul>
                    </c:otherwise>
                </c:choose>
            </div>
        </section>

        <section class="panel">
            <div class="panel-head"><h2>Staying now</h2><span class="status status-checked_in">${inHouse.size()}</span></div>
            <div class="panel-body">
                <c:choose>
                    <c:when test="${empty inHouse}"><p class="muted small" style="margin:0">No guests are checked in.</p></c:when>
                    <c:otherwise>
                        <ul class="mini-list">
                            <c:forEach items="${inHouse}" var="b">
                                <li>
                                    <span class="tile ${b.dueOut ? 'tile-sand' : ''}">${b.room.number}</span>
                                    <div class="who"><b><c:out value="${b.guest.name}" /></b>
                                        <span>${b.dueOut ? 'Leaves today' : 'Leaves '.concat(b.checkOutShort)}, ₹<fmt:formatNumber value="${b.total}" pattern="#,##0" /></span></div>
                                    <form class="inline" method="post" action="${ctx}/admin/check-out">
                                        <input type="hidden" name="id" value="${b.id}">
                                        <button class="btn ${b.dueOut ? 'btn-primary' : 'btn-secondary'} btn-sm" type="submit">Check out</button>
                                    </form>
                                </li>
                            </c:forEach>
                        </ul>
                    </c:otherwise>
                </c:choose>
            </div>
        </section>
    </div>

    <section class="panel">
        <div class="panel-head"><h2>Latest bookings</h2><a class="small" href="${ctx}/admin/bookings">See all</a></div>
        <div class="table-wrap">
            <table class="table">
                <thead><tr><th scope="col">Guest</th><th scope="col">Room</th><th scope="col">Dates</th><th scope="col">Status</th></tr></thead>
                <tbody>
                <c:forEach items="${latest}" var="b">
                    <tr>
                        <td class="guest"><b><c:out value="${b.guest.name}" /></b><span><a href="${ctx}/booking?id=${b.id}">#${b.id}</a></span></td>
                        <td><span class="room-chip">${b.room.number}</span></td>
                        <td class="small nowrap">${b.checkInShort} to ${b.checkOutShort}</td>
                        <td><span class="status status-${b.statusLabel == 'No-show' ? 'noshow' : b.statusCss}">${b.statusLabel}</span></td>
                    </tr>
                </c:forEach>
                </tbody>
            </table>
        </div>
    </section>
    <section class="panel">
        <div class="panel-head"><div><h2>Revenue by room type</h2><p>Cancelled bookings are left out.</p></div></div>
        <div class="panel-body">
            <c:forEach items="${report.byType}" var="t">
                <div class="rev-row">
                    <span>${t.type.label}</span>
                    <div class="bar" role="img" aria-label="${t.percent}% of revenue"><span style="width:${t.percent}%"></span></div>
                    <b>₹<fmt:formatNumber value="${t.revenue}" pattern="#,##0" /></b>
                </div>
            </c:forEach>
            <p class="small muted" style="margin:12px 0 0">${report.totalBookings} bookings in all, ${report.cancelled} cancelled.</p>
        </div>
    </section>

</div>

<%@ include file="common/admin-footer.jspf" %>
