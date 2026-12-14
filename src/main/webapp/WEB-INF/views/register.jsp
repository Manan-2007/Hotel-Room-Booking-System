<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:set var="pageTitle" value="Create an account" />
<c:set var="nav" value="register" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="card auth">
        <div class="auth-photo" style="background-image:url('${ctx}/images/detail.jpg')">
            <blockquote>
                <p>Your details go in the hotel register, the same way they would at the desk.</p>
                <span>Only the last four characters of your ID ever appear on a bill.</span>
            </blockquote>
        </div>
        <div class="auth-form">
            <h1>Create an account</h1>
            <p class="lead">One account for booking, changing dates and seeing your bills.</p>

            <c:if test="${not empty errors}">
                <div class="notice notice-error" role="alert" style="margin-bottom:20px">
                    <span class="notice-icon"><svg class="i"><use href="${ico}#alert"/></svg></span>
                    <div><strong>A few details need fixing</strong><span>See the notes under the highlighted boxes.</span></div>
                </div>
            </c:if>

            <form method="post" action="${ctx}/register" novalidate>
                <input type="hidden" name="next" value="${fn:escapeXml(param.next)}">

                <div class="field ${not empty errors.name ? 'has-error' : ''}">
                    <label for="name">Full name</label>
                    <input type="text" id="name" name="name" value="${fn:escapeXml(param.name)}" autocomplete="name" maxlength="60" required>
                    <c:if test="${not empty errors.name}"><span class="error-text">${errors.name}</span></c:if>
                </div>

                <div class="field ${not empty errors.email ? 'has-error' : ''}">
                    <label for="email">Email</label>
                    <input type="email" id="email" name="email" value="${fn:escapeXml(param.email)}" autocomplete="email" maxlength="100" required>
                    <c:if test="${not empty errors.email}"><span class="error-text">${errors.email}</span></c:if>
                </div>

                <div class="grid-2">
                    <div class="field ${not empty errors.phone ? 'has-error' : ''}">
                        <label for="phone">Mobile number</label>
                        <input type="tel" id="phone" name="phone" value="${fn:escapeXml(param.phone)}" autocomplete="tel-national"
                               inputmode="numeric" maxlength="10" placeholder="10 digits" required>
                        <c:if test="${not empty errors.phone}"><span class="error-text">${errors.phone}</span></c:if>
                    </div>
                    <div class="field ${not empty errors.idProof ? 'has-error' : ''}">
                        <label for="idProof">ID proof number</label>
                        <input type="text" id="idProof" name="idProof" value="${fn:escapeXml(param.idProof)}" maxlength="20" required>
                        <c:choose>
                            <c:when test="${not empty errors.idProof}"><span class="error-text">${errors.idProof}</span></c:when>
                            <c:otherwise><span class="hint">Aadhaar, passport or licence</span></c:otherwise>
                        </c:choose>
                    </div>
                </div>

                <div class="grid-2">
                    <div class="field ${not empty errors.password ? 'has-error' : ''}">
                        <label for="password">Password</label>
                        <input type="password" id="password" name="password" autocomplete="new-password" required>
                        <c:choose>
                            <c:when test="${not empty errors.password}"><span class="error-text">${errors.password}</span></c:when>
                            <c:otherwise><span class="hint">At least 6 characters</span></c:otherwise>
                        </c:choose>
                    </div>
                    <div class="field ${not empty errors.confirm ? 'has-error' : ''}">
                        <label for="confirm">Type it again</label>
                        <input type="password" id="confirm" name="confirm" autocomplete="new-password" required>
                        <c:if test="${not empty errors.confirm}"><span class="error-text">${errors.confirm}</span></c:if>
                    </div>
                </div>

                <button class="btn btn-primary btn-block" type="submit">Create account <svg class="i"><use href="${ico}#arrow"/></svg></button>
            </form>

            <c:url var="loginUrl" value="/login"><c:param name="next" value="${param.next}" /></c:url>
            <p class="auth-switch">Already have an account? <a href="${loginUrl}">Log in</a></p>
        </div>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
