<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Book a room" />
<c:set var="nav" value="home" />
<%@ include file="common/header.jspf" %>

<section class="hero">
    <div class="wrap hero-grid">
        <div>
            <h1>Ten rooms on four floors. Pick your dates.</h1>
            <p class="lead">Check which rooms are free, see the full price with GST before you book, and keep every booking in one place.</p>

            <form class="search" method="get" action="${ctx}/rooms">
                <div class="field">
                    <label for="checkIn">Check-in</label>
                    <input type="date" id="checkIn" name="checkIn" value="${today}" min="${today}" required>
                </div>
                <div class="field">
                    <label for="checkOut">Check-out</label>
                    <input type="date" id="checkOut" name="checkOut" value="${tomorrow}" min="${tomorrow}" required>
                </div>
                <div class="field field-type">
                    <label for="type">Room type</label>
                    <select id="type" name="type">
                        <option value="">Any type</option>
                        <c:forEach items="${types}" var="t">
                            <option value="${t.code}">${t.label}</option>
                        </c:forEach>
                    </select>
                </div>
                <div class="search-go">
                    <button class="btn btn-block" type="submit">Check availability</button>
                </div>
            </form>
            <p class="tonight">${freeTonight} of ${roomCount} rooms are free tonight.</p>
        </div>

        <div class="on-dark">
            <p class="rack-caption">Tonight at the front desk. Pick a key to see the room.</p>
            <%@ include file="common/rack.jspf" %>
            <ul class="rack-legend">
                <li><span class="legend-key"></span>Key on the hook: free tonight</li>
                <li><span class="legend-empty"></span>Empty hook: taken</li>
            </ul>
        </div>
    </div>
</section>

<section class="wrap section">
    <div class="section-head">
        <h2>Rooms and rates</h2>
        <a href="${ctx}/rooms">See every room</a>
    </div>
    <div class="table-wrap">
        <table class="data">
            <thead>
            <tr>
                <th scope="col">Room type</th>
                <th scope="col">What you get</th>
                <th scope="col" class="right">Sleeps</th>
                <th scope="col" class="right">Rooms</th>
                <th scope="col" class="right">Per night</th>
                <th scope="col" class="right">GST</th>
            </tr>
            </thead>
            <tbody>
            <c:forEach items="${byType}" var="entry">
                <c:set var="first" value="${entry.value[0]}" />
                <tr>
                    <th scope="row"><a href="${ctx}/rooms?type=${entry.key.code}">${entry.key.label}</a></th>
                    <td class="muted">${entry.key.summary}</td>
                    <td class="right num">up to ${first.capacity}</td>
                    <td class="right num">${entry.value.size()}</td>
                    <td class="right num">₹<fmt:formatNumber value="${first.pricePerNight}" pattern="#,##0" /></td>
                    <td class="right num"><fmt:formatNumber value="${first.gstRate * 100}" pattern="0" />%</td>
                </tr>
            </c:forEach>
            </tbody>
        </table>
    </div>
</section>

<section class="wrap section">
    <h2>How booking works</h2>
    <ol class="steps">
        <li>
            <h3>Choose dates and a room</h3>
            <p>Every room shows whether it's free for your dates, and the total with GST.</p>
        </li>
        <li>
            <h3>Confirm the booking</h3>
            <p>Log in or create an account, then confirm. You get a booking ID and the bill straight away.</p>
        </li>
        <li>
            <h3>Check in, then pay when you leave</h3>
            <p>Show the ID you registered with at the front desk. You can cancel until the day before check-in.</p>
        </li>
    </ol>
</section>

<%@ include file="common/footer.jspf" %>
