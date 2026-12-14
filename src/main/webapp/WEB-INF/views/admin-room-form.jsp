<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="${edit ? 'Edit room '.concat(form.number) : 'Add a room'}" />
<c:set var="adminNav" value="rooms" />
<%@ include file="common/admin-header.jspf" %>

<div class="admin-top">
    <div>
        <a class="crumb" href="${ctx}/admin/rooms" style="margin-bottom:6px"><svg class="i"><use href="${ico}#back"/></svg>Rooms</a>
        <h1>${edit ? 'Edit room '.concat(form.number) : 'Add a room'}</h1>
        <p>${edit ? 'Changes show on the website straight away.' : 'The new room can be booked as soon as you save it.'}</p>
    </div>
</div>

<section class="panel form-panel">
    <form class="panel-body" style="padding-top:22px" method="post" action="${ctx}${edit ? '/admin/rooms/edit' : '/admin/rooms/new'}" novalidate>
        <c:if test="${not empty errors}">
            <div class="notice notice-error" role="alert" style="margin-bottom:20px">
                <span class="notice-icon"><svg class="i"><use href="${ico}#alert"/></svg></span>
                <div><strong>A few details need fixing</strong><span>See the notes under the highlighted boxes.</span></div>
            </div>
        </c:if>

        <div class="grid-2">
            <div class="field ${not empty errors.number ? 'has-error' : ''}">
                <label for="number">Room number</label>
                <input type="text" id="number" name="number" inputmode="numeric" maxlength="3" value="${fn:escapeXml(form.number)}" ${edit ? 'readonly' : ''} required>
                <c:choose>
                    <c:when test="${not empty errors.number}"><span class="error-text">${errors.number}</span></c:when>
                    <c:otherwise><span class="hint">${edit ? "A room's number can't change." : 'The first digit is the floor, e.g. 205.'}</span></c:otherwise>
                </c:choose>
            </div>
            <div class="field ${not empty errors.type ? 'has-error' : ''}">
                <label for="type">Room type</label>
                <select id="type" name="type">
                    <c:forEach items="${types}" var="t">
                        <option value="${t.code}" ${t.code == form.type ? 'selected' : ''}>${t.label}</option>
                    </c:forEach>
                </select>
                <c:if test="${not empty errors.type}"><span class="error-text">${errors.type}</span></c:if>
            </div>
        </div>

        <div class="grid-2">
            <div class="field ${not empty errors.price ? 'has-error' : ''}">
                <label for="price">Price per night (₹)</label>
                <input type="text" id="price" name="price" inputmode="numeric" value="${fn:escapeXml(form.price)}" required>
                <c:choose>
                    <c:when test="${not empty errors.price}"><span class="error-text">${errors.price}</span></c:when>
                    <c:otherwise><span class="hint">GST is added on top: 5% up to ₹7,500, 18% above.</span></c:otherwise>
                </c:choose>
            </div>
            <div class="field ${not empty errors.capacity ? 'has-error' : ''}">
                <label for="capacity">Sleeps</label>
                <select id="capacity" name="capacity">
                    <c:forEach begin="1" end="6" var="n">
                        <option value="${n}" ${n.toString() == form.capacity ? 'selected' : ''}>${n} ${n == 1 ? 'guest' : 'guests'}</option>
                    </c:forEach>
                </select>
                <c:if test="${not empty errors.capacity}"><span class="error-text">${errors.capacity}</span></c:if>
            </div>
        </div>

        <div class="grid-2">
            <div class="field ${not empty errors.bedType ? 'has-error' : ''}">
                <label for="bedType">Bed</label>
                <input type="text" id="bedType" name="bedType" maxlength="40" value="${fn:escapeXml(form.bedType)}" placeholder="King bed" required>
                <c:if test="${not empty errors.bedType}"><span class="error-text">${errors.bedType}</span></c:if>
            </div>
            <div class="field ${not empty errors.size ? 'has-error' : ''}">
                <label for="size">Size (sq ft)</label>
                <input type="text" id="size" name="size" inputmode="numeric" value="${fn:escapeXml(form.size)}" required>
                <c:if test="${not empty errors.size}"><span class="error-text">${errors.size}</span></c:if>
            </div>
        </div>

        <div class="field ${not empty errors.view ? 'has-error' : ''}">
            <label for="view">View</label>
            <input type="text" id="view" name="view" maxlength="30" value="${fn:escapeXml(form.view)}" placeholder="Valley" required>
            <c:if test="${not empty errors.view}"><span class="error-text">${errors.view}</span></c:if>
        </div>

        <div class="field ${not empty errors.amenities ? 'has-error' : ''}">
            <label for="amenities">Amenities</label>
            <input type="text" id="amenities" name="amenities" maxlength="200" value="${fn:escapeXml(form.amenities)}" required>
            <c:choose>
                <c:when test="${not empty errors.amenities}"><span class="error-text">${errors.amenities}</span></c:when>
                <c:otherwise><span class="hint">Separate them with commas.</span></c:otherwise>
            </c:choose>
        </div>

        <div class="field ${not empty errors.description ? 'has-error' : ''}">
            <label for="description">Description</label>
            <textarea id="description" name="description" maxlength="300" required>${fn:escapeXml(form.description)}</textarea>
            <c:if test="${not empty errors.description}"><span class="error-text">${errors.description}</span></c:if>
        </div>

        <fieldset class="field ${not empty errors.photo ? 'has-error' : ''}" style="border:0;padding:0;margin:0 0 22px">
            <legend class="label" style="margin-bottom:8px">Photo</legend>
            <div class="photo-pick">
                <c:forEach items="${photos}" var="p">
                    <label>
                        <input type="radio" name="photo" value="${p}" ${p == form.photo ? 'checked' : ''}>
                        <img src="${ctx}/images/rooms/${p}-sm.jpg" alt="">
                        <span>${p}</span>
                    </label>
                </c:forEach>
            </div>
            <c:if test="${not empty errors.photo}"><span class="error-text">${errors.photo}</span></c:if>
        </fieldset>

        <div style="display:flex;gap:10px;flex-wrap:wrap">
            <button class="btn btn-primary" type="submit"><svg class="i"><use href="${ico}#check"/></svg>${edit ? 'Save changes' : 'Add room'}</button>
            <a class="btn btn-ghost" href="${ctx}/admin/rooms">Cancel</a>
        </div>
    </form>
</section>

<%@ include file="common/admin-footer.jspf" %>
