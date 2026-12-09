<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Room ${room.number}" />
<c:set var="nav" value="rooms" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head">
        <p class="crumb"><a href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}">All rooms</a></p>
        <div class="room-title">
            <span class="room-plate">${room.number}</span>
            <div>
                <h1>${room.type.label} room</h1>
                <p>Floor ${room.floor}, ${room.view} view</p>
            </div>
        </div>
    </div>

    <div class="split">
        <div>
            <p class="lead">${room.description}</p>

            <dl class="facts">
                <div><dt>Bed</dt><dd>${room.bedType}</dd></div>
                <div><dt>Sleeps</dt><dd>Up to ${room.capacity}</dd></div>
                <div><dt>Size</dt><dd>${room.sizeSqft} sq ft</dd></div>
                <div><dt>View</dt><dd>${room.view}</dd></div>
                <div><dt>Price</dt><dd class="num">₹<fmt:formatNumber value="${room.pricePerNight}" pattern="#,##0" /> a night</dd></div>
                <div><dt>GST</dt><dd><fmt:formatNumber value="${room.gstRate * 100}" pattern="0" />%</dd></div>
            </dl>

            <h2>In the room</h2>
            <ul class="amenities">
                <c:forEach items="${room.amenityList}" var="a">
                    <li>${a}</li>
                </c:forEach>
            </ul>
        </div>

        <aside class="aside">
            <div class="panel stay">
                <h2>Your stay</h2>
                <form method="get" action="${ctx}/room">
                    <input type="hidden" name="no" value="${room.number}">
                    <div class="dates">
                        <div class="field">
                            <label for="checkIn">Check-in</label>
                            <input type="date" id="checkIn" name="checkIn" value="${checkIn}" min="${today}" required>
                        </div>
                        <div class="field">
                            <label for="checkOut">Check-out</label>
                            <input type="date" id="checkOut" name="checkOut" value="${checkOut}" min="${today}" required>
                        </div>
                    </div>
                    <button class="btn btn-ghost btn-block" type="submit">Check these dates</button>
                </form>

                <div class="result" aria-live="polite">
                    <c:choose>
                        <c:when test="${not empty dateError}">
                            <p class="result-line bad"><c:out value="${dateError}" /></p>
                        </c:when>

                        <c:when test="${not available}">
                            <p class="result-line bad">Room ${room.number} is taken on some of these nights.</p>
                            <a class="btn btn-ghost btn-block" href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}&amp;type=${room.type.code}">See ${room.type.label} rooms free on these dates</a>
                        </c:when>

                        <c:otherwise>
                            <p class="result-line ok">Free for these dates</p>
                            <p class="small muted">${preview.checkInText} to ${preview.checkOutText}</p>
                            <table class="bill">
                                <tr>
                                    <td>Room ₹<fmt:formatNumber value="${preview.pricePerNight}" pattern="#,##0" /> × ${preview.nights} ${preview.nights == 1 ? 'night' : 'nights'}</td>
                                    <td>₹<fmt:formatNumber value="${preview.subtotal}" pattern="#,##0.00" /></td>
                                </tr>
                                <tr>
                                    <td>GST ${preview.gstPercent}%</td>
                                    <td>₹<fmt:formatNumber value="${preview.gst}" pattern="#,##0.00" /></td>
                                </tr>
                                <tr class="total">
                                    <td>Total</td>
                                    <td>₹<fmt:formatNumber value="${preview.total}" pattern="#,##0.00" /></td>
                                </tr>
                            </table>

                            <c:choose>
                                <c:when test="${not empty me}">
                                    <form method="post" action="${ctx}/book">
                                        <input type="hidden" name="room" value="${room.number}">
                                        <input type="hidden" name="checkIn" value="${checkIn}">
                                        <input type="hidden" name="checkOut" value="${checkOut}">
                                        <div class="field">
                                            <label for="guests">Guests</label>
                                            <select id="guests" name="guests">
                                                <c:forEach begin="1" end="${room.capacity}" var="g">
                                                    <option value="${g}">${g} ${g == 1 ? 'guest' : 'guests'}</option>
                                                </c:forEach>
                                            </select>
                                        </div>
                                        <button class="btn btn-block" type="submit">Book room ${room.number}</button>
                                    </form>
                                    <p class="or-line">You pay at the front desk when you check out.</p>
                                </c:when>
                                <c:otherwise>
                                    <c:url var="loginUrl" value="/login"><c:param name="next" value="${here}" /></c:url>
                                    <c:url var="registerUrl" value="/register"><c:param name="next" value="${here}" /></c:url>
                                    <a class="btn btn-block" href="${loginUrl}">Log in to book</a>
                                    <p class="or-line">New here? <a href="${registerUrl}">Create an account</a></p>
                                </c:otherwise>
                            </c:choose>
                        </c:otherwise>
                    </c:choose>
                </div>
            </div>
        </aside>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
