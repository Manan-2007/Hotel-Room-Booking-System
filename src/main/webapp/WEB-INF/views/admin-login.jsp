<%@ page contentType="text/html;charset=UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<%-- The front desk's own login (/admin/login): a separate door from the guests' website. --%>
<c:set var="pageTitle" value="Front desk login" />
<%@ include file="common/head.jspf" %>
<body class="admin desk-login">
<main id="main" class="wrap">
    <div class="desk-login-top">
        <a class="brand" href="${ctx}/admin/login">
            <%@ include file="common/logo.jspf" %>
            <span><span class="brand-name">Sagewood</span><span class="brand-sub">Front desk</span></span>
        </a>
        <a class="btn btn-ghost btn-sm" href="${ctx}/"><svg class="i"><use href="${ico}#globe"/></svg>Guest website</a>
    </div>

    <%@ include file="common/notices.jspf" %>

    <div class="card auth">
        <div class="auth-photo" style="background-image:url('${ctx}/images/lounge.jpg')">
            <blockquote>
                <p>Every room, every guest and every booking, on one screen.</p>
                <span>Check guests in and out, search bookings, manage rooms and revenue.</span>
            </blockquote>
        </div>
        <div class="auth-form">
            <span class="status status-checked_in" style="margin-bottom:14px">Staff only</span>
            <h1>Front desk login</h1>
            <p class="lead">For hotel staff. Guests book and log in on the <a href="${ctx}/">website</a>.</p>

            <c:if test="${not empty error}">
                <div class="notice notice-error" role="alert" style="margin-bottom:20px">
                    <span class="notice-icon"><svg class="i"><use href="${ico}#alert"/></svg></span>
                    <div><strong>Not logged in</strong><span><c:out value="${error}" />
                        <c:if test="${wrongPortal}"> <a href="${ctx}/login">Go to the guest login</a></c:if></span></div>
                </div>
            </c:if>

            <form method="post" action="${ctx}/admin/login">
                <input type="hidden" name="next" value="${fn:escapeXml(param.next)}">
                <div class="field">
                    <label for="email">Staff email</label>
                    <input type="email" id="email" name="email" value="${fn:escapeXml(param.email)}" autocomplete="username" required autofocus>
                </div>
                <div class="field">
                    <label for="password">Password</label>
                    <input type="password" id="password" name="password" autocomplete="current-password" required>
                </div>
                <button class="btn btn-primary btn-block" type="submit"><svg class="i"><use href="${ico}#key"/></svg>Log in to the front desk</button>
            </form>
            <p class="auth-switch">Not staff? <a href="${ctx}/login">Guest login</a></p>
        </div>
    </div>
</main>
</body>
</html>
