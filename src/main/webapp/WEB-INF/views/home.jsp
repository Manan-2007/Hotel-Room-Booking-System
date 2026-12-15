<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="A ten-room hill retreat" />
<c:set var="nav" value="home" />
<%@ include file="common/header.jspf" %>

<section class="hero">
    <div class="hero-media">
        <img src="${ctx}/images/hero.jpg" alt="The Sagewood terrace at sunset, with pines and the valley beyond">
    </div>
    <div class="hero-copy">
        <span class="live-pill"><i></i>${freeTonight} of ${roomCount} rooms free tonight</span>
        <h1><span class="line"><span>Ten quiet</span></span><span class="line"><span>rooms above</span></span><span class="line"><span>the valley</span></span></h1>
        <p>Pick your dates, see what's free and the full price with GST, and book in a minute.</p>
    </div>

    <form class="dock" method="get" action="${ctx}/rooms">
        <div class="seg">
            <svg class="i"><use href="${ico}#calendar"/></svg>
            <div style="flex:1;min-width:0"><label for="checkIn">Check-in</label>
                <input type="date" id="checkIn" name="checkIn" value="${today}" min="${today}" required></div>
        </div>
        <div class="seg">
            <svg class="i"><use href="${ico}#calendar"/></svg>
            <div style="flex:1;min-width:0"><label for="checkOut">Check-out</label>
                <input type="date" id="checkOut" name="checkOut" value="${tomorrow}" min="${tomorrow}" required></div>
        </div>
        <div class="seg seg-type">
            <svg class="i"><use href="${ico}#bed"/></svg>
            <div style="flex:1;min-width:0"><label for="type">Room type</label>
                <select id="type" name="type">
                    <option value="">Any room</option>
                    <c:forEach items="${types}" var="t"><option value="${t.code}">${t.label}</option></c:forEach>
                </select></div>
        </div>
        <button class="btn btn-primary" type="submit"><svg class="i"><use href="${ico}#search"/></svg>Check availability</button>
    </form>
</section>

<section class="wrap section" id="house">
    <div class="intro">
        <div data-reveal>
            <h2>A small house in the pines</h2>
            <p class="lead">Ten rooms on four floors, a lounge with a fire, and a terrace where breakfast runs until eleven. Every room looks out at the garden, the pines or the valley.</p>
            <div class="facts-row">
                <div class="fact"><b data-count>${roomCount}</b><span>rooms</span></div>
                <div class="fact"><b>4</b><span>floors</span></div>
                <div class="fact"><b data-count>₹<fmt:formatNumber value="${fromPrice[types[0]]}" pattern="#,##0" /></b><span>a night, from</span></div>
            </div>
        </div>
        <div class="intro-photos">
            <img src="${ctx}/images/lounge-sm.jpg" alt="The lounge at Sagewood, with low sofas and a reception desk" loading="lazy">
            <img src="${ctx}/images/view-sm.jpg" alt="Open doors onto green hills" loading="lazy">
        </div>
    </div>
</section>

<section class="wrap section">
    <div class="section-head" data-reveal>
        <div>
            <h2>Rooms by type</h2>
            <p>From a quiet single to the top-floor suite. Prices are per night, before GST.</p>
        </div>
        <a class="btn btn-secondary" href="${ctx}/rooms">See every room <svg class="i"><use href="${ico}#arrow"/></svg></a>
    </div>
    <div class="type-grid">
        <c:forEach items="${byType}" var="e">
            <a class="type-card" href="${ctx}/rooms?type=${e.key.code}">
                <div class="photo"><img src="${ctx}/images/rooms/${e.key.coverPhoto}-sm.jpg" alt="A ${fn:toLowerCase(e.key.label)} room at Sagewood" loading="lazy"></div>
                <div class="body">
                    <h3>${e.key.label}</h3>
                    <div class="foot">
                        <span class="price-tag">₹<fmt:formatNumber value="${fromPrice[e.key]}" pattern="#,##0" /> <small>a night</small></span>
                        <span>Sleeps ${maxGuests[e.key]}</span>
                    </div>
                    <p>${e.key.summary}</p>
                </div>
            </a>
        </c:forEach>
    </div>
</section>

<section class="section">
    <div class="wrap section-head" data-reveal>
        <div>
            <h2>Slow mornings, early nights</h2>
            <p>What a day at Sagewood looks like, whichever room you choose.</p>
        </div>
    </div>
    <div class="strip">
        <div class="strip-track">
            <figure><img src="${ctx}/images/lounge.jpg" alt="The lounge, with low sofas, a reading table and plants" loading="lazy">
                <figcaption><b>The lounge</b>Books, a fire in the evenings, tea whenever you ask.</figcaption></figure>
            <figure><img src="${ctx}/images/breakfast-sm.jpg" alt="Breakfast table with bread, fruit and flowers" loading="lazy">
                <figcaption><b>Breakfast on the terrace</b>Fresh bread, fruit and chai, 7:30 to 11:00.</figcaption></figure>
            <figure><img src="${ctx}/images/window-sm.jpg" alt="Snowy mountains seen through a wooden window" loading="lazy">
                <figcaption><b>The snow line</b>Third-floor rooms face the peaks.</figcaption></figure>
            <figure><img src="${ctx}/images/bath-sm.jpg" alt="A bright bathroom with a freestanding bathtub" loading="lazy">
                <figcaption><b>Deep baths</b>In every Deluxe room and the Suite.</figcaption></figure>
            <figure><img src="${ctx}/images/view-sm.jpg" alt="Wooden doors open onto rolling green hills" loading="lazy">
                <figcaption><b>Doors onto the hills</b>Most rooms open to the garden or the valley.</figcaption></figure>
            <figure><img src="${ctx}/images/detail-sm.jpg" alt="A detail of a Sagewood room" loading="lazy">
                <figcaption><b>Small things</b>Linen, wood and wool, chosen to last.</figcaption></figure>
        </div>
    </div>
</section>

<section class="wrap section">
    <div class="section-head" data-reveal><div><h2>How booking works</h2></div></div>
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
            <h3>Arrive, and pay when you leave</h3>
            <p>Bring the ID you registered with. Move or cancel the booking until the day before.</p>
        </li>
    </ol>
</section>

<%@ include file="common/footer.jspf" %>
