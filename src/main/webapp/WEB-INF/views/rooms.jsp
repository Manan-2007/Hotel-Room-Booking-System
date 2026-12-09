<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Rooms" />
<c:set var="nav" value="rooms" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head">
        <h1>Rooms</h1>
        <p class="lead">Choose your dates and a room type. Free rooms are listed first.</p>
    </div>

    <form class="filters" method="get" action="${ctx}/rooms">
        <div class="field">
            <label for="checkIn">Check-in</label>
            <input type="date" id="checkIn" name="checkIn" value="${checkIn}" min="${today}" required>
        </div>
        <div class="field">
            <label for="checkOut">Check-out</label>
            <input type="date" id="checkOut" name="checkOut" value="${checkOut}" min="${today}" required>
        </div>
        <div class="field">
            <label for="type">Room type</label>
            <select id="type" name="type">
                <option value="">Any type</option>
                <c:forEach items="${types}" var="t">
                    <option value="${t.code}" ${t.code == type ? 'selected' : ''}>${t.label}</option>
                </c:forEach>
            </select>
        </div>
        <button class="btn" type="submit">Check availability</button>
    </form>

    <c:choose>
        <c:when test="${not empty error}">
            <p class="flash flash-error result-summary" role="alert"><c:out value="${error}" /></p>
        </c:when>
        <c:otherwise>
            <p class="result-summary">
                <strong>${freeCount} of ${rooms.size()}</strong>
                ${rooms.size() == 1 ? 'room is' : 'rooms are'} free for ${nights} ${nights == 1 ? 'night' : 'nights'}.
            </p>

            <ul class="register">
                <c:forEach items="${rooms}" var="r">
                    <c:set var="isTaken" value="${taken.contains(r.number)}" />
                    <li class="entry ${isTaken ? 'is-taken' : ''}">
                        <div class="entry-no">${r.number}</div>
                        <div class="entry-body">
                            <h3>${r.type.label} room
                                <span class="badge ${isTaken ? 'badge-taken' : 'badge-free'}">${isTaken ? 'Taken' : 'Free'}</span>
                            </h3>
                            <p class="entry-facts">${r.bedType}, sleeps ${r.capacity}, ${r.sizeSqft} sq ft, ${r.view} view</p>
                            <p>${r.description}</p>
                        </div>
                        <div class="entry-price">
                            <c:choose>
                                <c:when test="${isTaken}">
                                    <span class="muted small">Booked on some of these nights</span>
                                    <a class="btn btn-ghost btn-small" href="${ctx}/room?no=${r.number}&amp;checkIn=${checkIn}&amp;checkOut=${checkOut}">Room details</a>
                                </c:when>
                                <c:otherwise>
                                    <span class="price num">
                                        ₹<fmt:formatNumber value="${r.pricePerNight}" pattern="#,##0" /> <small>a night</small>
                                        <span class="price-total">₹<fmt:formatNumber value="${r.pricePerNight * nights * (1 + r.gstRate)}" pattern="#,##0.00" /> in all, with GST</span>
                                    </span>
                                    <a class="btn btn-small" href="${ctx}/room?no=${r.number}&amp;checkIn=${checkIn}&amp;checkOut=${checkOut}">View and book</a>
                                </c:otherwise>
                            </c:choose>
                        </div>
                    </li>
                </c:forEach>
            </ul>
        </c:otherwise>
    </c:choose>
</div>

<%@ include file="common/footer.jspf" %>
