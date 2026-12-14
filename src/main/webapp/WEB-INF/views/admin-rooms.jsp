<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Rooms" />
<c:set var="adminNav" value="rooms" />
<%@ include file="common/admin-header.jspf" %>

<div class="admin-top">
    <div>
        <h1>Rooms</h1>
        <p>${rooms.size()} rooms. Changing a price only affects new bookings; existing ones keep the price they were booked at.</p>
    </div>
    <div class="top-actions">
        <a class="btn btn-primary btn-sm" href="${ctx}/admin/rooms/new"><svg class="i"><use href="${ico}#plus"/></svg>Add a room</a>
    </div>
</div>

<section class="panel">
    <div class="table-wrap">
        <table class="table">
            <thead>
            <tr>
                <th scope="col">Room</th>
                <th scope="col">Type</th>
                <th scope="col" class="right">Per night</th>
                <th scope="col" class="right">Sleeps</th>
                <th scope="col">Bed</th>
                <th scope="col">View</th>
                <th scope="col" class="right">Bookings</th>
                <th scope="col" class="right"><span class="sr-only">Actions</span></th>
            </tr>
            </thead>
            <tbody>
            <c:forEach items="${rooms}" var="r">
                <c:set var="count" value="${bookingCounts[r.number]}" />
                <tr>
                    <td>
                        <div style="display:flex;align-items:center;gap:12px">
                            <img class="thumb" src="${ctx}/images/rooms/${r.photo}-sm.jpg" alt="">
                            <span class="room-chip">${r.number}</span>
                        </div>
                    </td>
                    <td>${r.type.label}</td>
                    <td class="right num">₹<fmt:formatNumber value="${r.pricePerNight}" pattern="#,##0" /></td>
                    <td class="right num">${r.capacity}</td>
                    <td class="small">${r.bedType}</td>
                    <td class="small">${r.view}</td>
                    <td class="right num">${count}</td>
                    <td>
                        <div class="row-actions">
                            <a class="icon-btn" href="${ctx}/room?no=${r.number}" title="See the guest page for room ${r.number}"><svg class="i"><use href="${ico}#globe"/></svg><span class="sr-only">See room ${r.number} on the website</span></a>
                            <a class="icon-btn" href="${ctx}/admin/rooms/edit?no=${r.number}" title="Edit room ${r.number}"><svg class="i"><use href="${ico}#edit"/></svg><span class="sr-only">Edit room ${r.number}</span></a>
                            <c:choose>
                                <c:when test="${count == 0}">
                                    <form class="inline" method="post" action="${ctx}/admin/rooms">
                                        <input type="hidden" name="number" value="${r.number}">
                                        <button class="icon-btn danger" type="submit" title="Delete room ${r.number}"><svg class="i"><use href="${ico}#trash"/></svg><span class="sr-only">Delete room ${r.number}</span></button>
                                    </form>
                                </c:when>
                                <c:otherwise>
                                    <span class="icon-btn" style="opacity:.4;cursor:not-allowed" title="Room ${r.number} has bookings, so it can't be deleted"><svg class="i"><use href="${ico}#trash"/></svg><span class="sr-only">Room ${r.number} has bookings and can't be deleted</span></span>
                                </c:otherwise>
                            </c:choose>
                        </div>
                    </td>
                </tr>
            </c:forEach>
            </tbody>
        </table>
    </div>
</section>

<%@ include file="common/admin-footer.jspf" %>
