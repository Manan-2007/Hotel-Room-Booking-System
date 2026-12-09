<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<c:set var="pageTitle" value="Create account" />
<c:set var="nav" value="register" />
<%@ include file="common/header.jspf" %>

<div class="wrap">
    <div class="auth">
        <div class="panel">
            <h1>Create account</h1>
            <p class="muted">We need these details for the hotel register. Your ID number is shown only as its last 4 characters.</p>
            <c:if test="${not empty errors}">
                <p class="flash flash-error" role="alert">Some details need fixing. See the notes under each box.</p>
            </c:if>

            <form method="post" action="${ctx}/register" style="margin-top:20px" novalidate>
                <input type="hidden" name="next" value="<c:out value='${param.next}' />">

                <div class="field ${not empty errors.name ? 'has-error' : ''}">
                    <label for="name">Full name</label>
                    <input type="text" id="name" name="name" value="<c:out value='${param.name}' />"
                           autocomplete="name" maxlength="60" required>
                    <c:if test="${not empty errors.name}"><span class="field-error">${errors.name}</span></c:if>
                </div>

                <div class="field ${not empty errors.email ? 'has-error' : ''}">
                    <label for="email">Email</label>
                    <input type="email" id="email" name="email" value="<c:out value='${param.email}' />"
                           autocomplete="email" maxlength="100" required>
                    <c:if test="${not empty errors.email}"><span class="field-error">${errors.email}</span></c:if>
                </div>

                <div class="two">
                    <div class="field ${not empty errors.phone ? 'has-error' : ''}">
                        <label for="phone">Mobile number</label>
                        <input type="tel" id="phone" name="phone" value="<c:out value='${param.phone}' />"
                               autocomplete="tel-national" inputmode="numeric" maxlength="10" placeholder="10 digits" required>
                        <c:if test="${not empty errors.phone}"><span class="field-error">${errors.phone}</span></c:if>
                    </div>
                    <div class="field ${not empty errors.idProof ? 'has-error' : ''}">
                        <label for="idProof">ID proof number</label>
                        <input type="text" id="idProof" name="idProof" value="<c:out value='${param.idProof}' />"
                               maxlength="20" required>
                        <c:choose>
                            <c:when test="${not empty errors.idProof}"><span class="field-error">${errors.idProof}</span></c:when>
                            <c:otherwise><span class="hint">Aadhaar, passport or licence</span></c:otherwise>
                        </c:choose>
                    </div>
                </div>

                <div class="two">
                    <div class="field ${not empty errors.password ? 'has-error' : ''}">
                        <label for="password">Password</label>
                        <input type="password" id="password" name="password" autocomplete="new-password" required>
                        <c:choose>
                            <c:when test="${not empty errors.password}"><span class="field-error">${errors.password}</span></c:when>
                            <c:otherwise><span class="hint">At least 6 characters</span></c:otherwise>
                        </c:choose>
                    </div>
                    <div class="field ${not empty errors.confirm ? 'has-error' : ''}">
                        <label for="confirm">Type it again</label>
                        <input type="password" id="confirm" name="confirm" autocomplete="new-password" required>
                        <c:if test="${not empty errors.confirm}"><span class="field-error">${errors.confirm}</span></c:if>
                    </div>
                </div>

                <button class="btn btn-block" type="submit">Create account</button>
            </form>
        </div>
        <div class="auth-foot">
            <c:url var="loginUrl" value="/login"><c:param name="next" value="${param.next}" /></c:url>
            <p>Already have an account? <a href="${empty param.next ? ctx.concat('/login') : loginUrl}">Log in</a></p>
        </div>
    </div>
</div>

<%@ include file="common/footer.jspf" %>
