<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Rooms" />
<c:set var="nav" value="rooms" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head">
        <h1>Rooms</h1>
        <p>Choose your dates and a room type. Rooms that are free for those dates come first.</p>
    </div>

    <form class="filters" method="get" action="${ctx}/rooms">
        <div class="seg">
            <svg class="i"><use href="${ico}#calendar"/></svg>
            <div style="flex:1"><label for="checkIn">Check-in</label>
                <input type="date" id="checkIn" name="checkIn" value="${checkIn}" min="${today}" required></div>
        </div>
        <div class="seg">
            <svg class="i"><use href="${ico}#calendar"/></svg>
            <div style="flex:1"><label for="checkOut">Check-out</label>
                <input type="date" id="checkOut" name="checkOut" value="${checkOut}" min="${today}" required></div>
        </div>
        <div class="seg">
            <svg class="i"><use href="${ico}#bed"/></svg>
            <div style="flex:1"><label for="type">Room type</label>
                <select id="type" name="type">
                    <option value="">Any room</option>
                    <c:forEach items="${types}" var="t">
                        <option value="${t.code}" ${t.code == type ? 'selected' : ''}>${t.label}</option>
                    </c:forEach>
                </select></div>
        </div>
        <button class="btn btn-primary" type="submit"><svg class="i"><use href="${ico}#search"/></svg>Check availability</button>
    </form>

    <c:choose>
        <c:when test="${not empty error}">
            <div class="notices">
                <div class="notice notice-error" role="alert">
                    <span class="notice-icon"><svg class="i"><use href="${ico}#alert"/></svg></span>
                    <div><strong>Check the dates</strong><span><c:out value="${error}" /></span></div>
                </div>
            </div>
        </c:when>
        <c:otherwise>
            <div class="results-bar">
                <p><strong>${freeCount} of ${rooms.size()}</strong> ${rooms.size() == 1 ? 'room is' : 'rooms are'} free for
                    ${nights} ${nights == 1 ? 'night' : 'nights'}, ${checkInText} to ${checkOutText}.</p>
                <nav class="segmented" aria-label="Room type">
                    <a href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}" ${empty type ? 'aria-current="page"' : ''}>All</a>
                    <c:forEach items="${types}" var="t">
                        <a href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}&amp;type=${t.code}" ${t.code == type ? 'aria-current="page"' : ''}>${t.label}</a>
                    </c:forEach>
                </nav>
            </div>

            <div class="room-grid">
                <c:forEach items="${rooms}" var="r">
                    <c:set var="isTaken" value="${taken.contains(r.number)}" />
                    <c:set var="roomUrl" value="${ctx}/room?no=${r.number}&checkIn=${checkIn}&checkOut=${checkOut}" />
                    <article class="room-card ${isTaken ? 'is-taken' : ''}">
                        <a class="photo" href="${fn:escapeXml(roomUrl)}" tabindex="-1" aria-hidden="true">
                            <img src="${ctx}/images/rooms/${r.photo}-sm.jpg" alt="" loading="lazy">
                            <span class="status ${isTaken ? 'status-taken' : 'status-free'}">${isTaken ? 'Booked for these dates' : 'Free for your dates'}</span>
                            <span class="room-no">Room ${r.number}</span>
                        </a>
                        <div class="body">
                            <h3>${r.type.label} room, ${fn:toLowerCase(r.view)} view</h3>
                            <p class="desc">${r.description}</p>
                            <div class="chips">
                                <span class="chip"><svg class="i"><use href="${ico}#bed"/></svg>${r.bedType}</span>
                                <span class="chip"><svg class="i"><use href="${ico}#users"/></svg>Sleeps ${r.capacity}</span>
                                <span class="chip"><svg class="i"><use href="${ico}#size"/></svg>${r.sizeSqft} sq ft</span>
                            </div>
                            <div class="foot">
                                <div>
                                    <span class="price-tag">₹<fmt:formatNumber value="${r.pricePerNight}" pattern="#,##0" /> <small>a night</small></span>
                                    <span class="total">₹<fmt:formatNumber value="${r.pricePerNight * nights * (1 + r.gstRate)}" pattern="#,##0" /> for ${nights} ${nights == 1 ? 'night' : 'nights'}, with GST</span>
                                </div>
                                <a class="btn ${isTaken ? 'btn-ghost' : 'btn-primary'} btn-sm" href="${fn:escapeXml(roomUrl)}">${isTaken ? 'Details' : 'View room'}<span class="sr-only"> ${r.number}</span></a>
                            </div>
                        </div>
                    </article>
                </c:forEach>
            </div>
        </c:otherwise>
    </c:choose>
</div>

<%@ include file="common/footer.jspf" %>
