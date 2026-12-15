<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Room ${room.number}, ${room.type.label}" />
<c:set var="nav" value="rooms" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="page-head" style="padding-bottom:22px">
        <a class="crumb" href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}"><svg class="i"><use href="${ico}#back"/></svg>All rooms</a>
        <div class="room-title">
            <h1>${room.type.label} room ${room.number}</h1>
        </div>
        <p class="room-sub">
            <span><svg class="i"><use href="${ico}#mountain"/></svg>${room.view} view</span>
            <span><svg class="i"><use href="${ico}#door"/></svg>Floor ${room.floor}</span>
            <span><svg class="i"><use href="${ico}#users"/></svg>Sleeps ${room.capacity}</span>
        </p>
    </div>

    <c:set var="gallery" value="${room.gallery}" />
    <div class="gallery">
        <img class="main" src="${ctx}/images/${gallery[0]}.jpg" alt="Room ${room.number}">
        <img class="g-side" src="${ctx}/images/${gallery[1]}-sm.jpg" alt="Another ${fn:toLowerCase(room.type.label)} room" loading="lazy">
        <img class="g-side" src="${ctx}/images/${gallery[2]}-sm.jpg" alt="A Sagewood bathroom" loading="lazy">
    </div>

    <div class="room-layout">
        <div>
            <p class="lead">${room.description}</p>

            <dl class="specs">
                <div class="spec"><svg class="i"><use href="${ico}#bed"/></svg><div><dt>Bed</dt><dd>${room.bedType}</dd></div></div>
                <div class="spec"><svg class="i"><use href="${ico}#users"/></svg><div><dt>Sleeps</dt><dd>Up to ${room.capacity}</dd></div></div>
                <div class="spec"><svg class="i"><use href="${ico}#size"/></svg><div><dt>Size</dt><dd>${room.sizeSqft} sq ft</dd></div></div>
                <div class="spec"><svg class="i"><use href="${ico}#rupee"/></svg><div><dt>GST</dt><dd><fmt:formatNumber value="${room.gstRate * 100}" pattern="0" />% of the rent</dd></div></div>
            </dl>

            <h2>In the room</h2>
            <ul class="amenity-grid">
                <c:forEach items="${room.amenityItems}" var="a">
                    <li><span class="ic"><svg class="i"><use href="${ico}#${a.icon}"/></svg></span>${a.label}</li>
                </c:forEach>
            </ul>

            <h2>Good to know</h2>
            <ul class="policy">
                <li><svg class="i"><use href="${ico}#clock"/></svg><span>Check-in from 12:00 noon, check-out by 11:00 am. The check-out day isn't charged.</span></li>
                <li><svg class="i"><use href="${ico}#calendar"/></svg><span>Change your dates or cancel for free until the day before check-in.</span></li>
                <li><svg class="i"><use href="${ico}#key"/></svg><span>Bring the ID you registered with. Only its last four characters appear on your bill.</span></li>
                <li><svg class="i"><use href="${ico}#rupee"/></svg><span>Nothing to pay now. You pay at the front desk when you check out.</span></li>
            </ul>
        </div>

        <aside class="book-col">
            <div class="card book-card">
                <div class="price-line">
                    <b>₹<fmt:formatNumber value="${room.pricePerNight}" pattern="#,##0" /></b><span>a night, before GST</span>
                </div>

                <form method="get" action="${ctx}/room" data-auto-submit>
                    <input type="hidden" name="no" value="${room.number}">
                    <div class="date-pair">
                        <div class="cell"><label for="checkIn">Check-in</label>
                            <input type="date" id="checkIn" name="checkIn" value="${checkIn}" min="${today}" required></div>
                        <div class="cell"><label for="checkOut">Check-out</label>
                            <input type="date" id="checkOut" name="checkOut" value="${checkOut}" min="${today}" required></div>
                    </div>
                    <button class="btn btn-secondary btn-block js-hide" type="submit" style="margin-top:10px">Check these dates</button>
                </form>

                <div aria-live="polite">
                    <c:choose>
                        <c:when test="${not empty dateError}">
                            <div class="avail avail-bad"><svg class="i"><use href="${ico}#alert"/></svg>
                                <div><strong>Check the dates</strong><span><c:out value="${dateError}" /></span></div></div>
                        </c:when>

                        <c:when test="${not available}">
                            <div class="avail avail-bad"><svg class="i"><use href="${ico}#x"/></svg>
                                <div><strong>Booked on some of these nights</strong><span>Try other dates, or another ${fn:toLowerCase(room.type.label)} room.</span></div></div>
                            <a class="btn btn-primary btn-block" href="${ctx}/rooms?checkIn=${checkIn}&amp;checkOut=${checkOut}&amp;type=${room.type.code}">See ${room.type.label} rooms free then</a>
                        </c:when>

                        <c:otherwise>
                            <div class="avail avail-ok"><svg class="i"><use href="${ico}#check"/></svg>
                                <div><strong>Free for your dates</strong><span>${preview.checkInShort} to ${preview.checkOutShort}, ${preview.nights} ${preview.nights == 1 ? 'night' : 'nights'}</span></div></div>

                            <table class="bill">
                                <tr><td>₹<fmt:formatNumber value="${preview.pricePerNight}" pattern="#,##0" /> × ${preview.nights} ${preview.nights == 1 ? 'night' : 'nights'}</td>
                                    <td>₹<fmt:formatNumber value="${preview.subtotal}" pattern="#,##0.00" /></td></tr>
                                <tr><td>GST ${preview.gstPercent}%</td>
                                    <td>₹<fmt:formatNumber value="${preview.gst}" pattern="#,##0.00" /></td></tr>
                                <tr class="total"><td>Total</td>
                                    <td>₹<fmt:formatNumber value="${preview.total}" pattern="#,##0.00" /></td></tr>
                            </table>

                            <c:choose>
                                <c:when test="${not empty me}">
                                    <form method="post" action="${ctx}/book" style="margin-top:16px">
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
                                        <button class="btn btn-primary btn-block" type="submit">Book room ${room.number} <svg class="i"><use href="${ico}#arrow"/></svg></button>
                                    </form>
                                    <p class="fine">Nothing to pay now. You pay when you check out.</p>
                                </c:when>
                                <c:otherwise>
                                    <c:url var="loginUrl" value="/login"><c:param name="next" value="${here}" /></c:url>
                                    <c:url var="registerUrl" value="/register"><c:param name="next" value="${here}" /></c:url>
                                    <a class="btn btn-primary btn-block" style="margin-top:16px" href="${loginUrl}">Log in to book</a>
                                    <p class="fine">New to Sagewood? <a href="${registerUrl}">Create an account</a></p>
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
