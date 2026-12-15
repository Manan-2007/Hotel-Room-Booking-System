/*
 * Sagewood: the small bit of JavaScript on top of the JSP pages.
 * Every page works without it; this only makes it nicer to use:
 *   1. a date range calendar in place of the two <input type="date"> boxes
 *   2. a + / - stepper for the guests list
 *   3. motion: first-visit loader, header that hides on scroll, scroll reveals,
 *      counting numbers, button ripples and spinners, progress bar, toasts
 * The forms still send the same fields (checkIn, checkOut, guests) to the servlets.
 */
(function () {
    "use strict";

    var root = document.documentElement;
    var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
    var SHORT_M = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
    var MAX_NIGHTS = 30;

    // ---- dates as local calendar days ("2026-12-15" <-> Date) ----
    function parse(s) {
        var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || "");
        return m ? new Date(+m[1], +m[2] - 1, +m[3]) : null;
    }
    function iso(d) {
        return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    }
    function addDays(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }
    function nightsBetween(a, b) { return Math.round((b - a) / 86400000); }
    function same(a, b) { return a && b && a.getTime() === b.getTime(); }
    function nice(d) { return d.getDate() + " " + SHORT_M[d.getMonth()]; }
    var today = parse(iso(new Date()));

    // =================================================================
    // 1. Date range calendar
    // =================================================================
    function initRange(form) {
        var ci = form.querySelector('input[type=date][name=checkIn]');
        var co = form.querySelector('input[type=date][name=checkOut]');
        if (!ci || !co) return;

        var min = parse(ci.min) || today;
        var start = parse(ci.value), end = parse(co.value);
        var saved = [start, end];
        var picking = "start";
        var view = new Date((start || min).getFullYear(), (start || min).getMonth(), 1);
        var autoSubmit = form.hasAttribute("data-auto-submit");

        // turn each date box into a button that opens the calendar; the hidden input keeps the value
        function makeButton(input, which) {
            var btn = document.createElement("button");
            btn.type = "button";
            btn.className = "date-btn";
            btn.id = input.id;
            input.removeAttribute("id");
            input.type = "hidden";
            input.parentNode.insertBefore(btn, input);
            btn.addEventListener("click", function (e) { e.preventDefault(); open(which); });
            return btn;
        }
        var btnIn = makeButton(ci, "start");
        var btnOut = makeButton(co, "end");

        var cal = document.createElement("div");
        cal.className = "cal";
        cal.hidden = true;
        cal.setAttribute("role", "dialog");
        cal.setAttribute("aria-label", "Choose your dates");
        form.classList.add("has-cal");
        form.appendChild(cal);

        function label(btn, d, empty) {
            btn.innerHTML = d ? nice(d) + "<small>" + DAYS[d.getDay()] + ", " + d.getFullYear() + "</small>"
                              : empty + "<small>Pick a date</small>";
        }
        function refreshButtons() {
            label(btnIn, start, "Add date");
            label(btnOut, end, "Add date");
            btnIn.classList.toggle("is-active", !cal.hidden && picking === "start");
            btnOut.classList.toggle("is-active", !cal.hidden && picking === "end");
        }

        function disabled(d) {
            if (d < min) return true;
            if (picking === "end" && start) return d <= start || nightsBetween(start, d) > MAX_NIGHTS;
            return false;
        }

        function monthHtml(first) {
            var y = first.getFullYear(), m = first.getMonth();
            var html = '<div class="cal-month"><h4>' + MONTHS[m] + " " + y + '</h4><div class="cal-grid">';
            ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"].forEach(function (w) { html += '<span class="wd">' + w + "</span>"; });
            var lead = (first.getDay() + 6) % 7;            // Monday first
            for (var i = 0; i < lead; i++) html += "<span></span>";
            var count = new Date(y, m + 1, 0).getDate();
            for (var day = 1; day <= count; day++) {
                var d = new Date(y, m, day), cls = "cal-day";
                if (same(d, today)) cls += " is-today";
                if (same(d, start)) cls += " is-start" + (end ? "" : " no-range");
                if (same(d, end)) cls += " is-end";
                if (start && end && d > start && d < end) cls += " in-range";
                html += '<button type="button" class="' + cls + '" data-d="' + iso(d) + '"' + (disabled(d) ? " disabled" : "") +
                        ' aria-label="' + DAYS[d.getDay()] + " " + day + " " + MONTHS[m] + '"><span>' + day + "</span></button>";
            }
            return html + "</div></div>";
        }

        function hint() {
            if (start && end) {
                var n = nightsBetween(start, end);
                return '<span class="nights-badge bump">' + n + (n === 1 ? " night" : " nights") + "</span>";
            }
            if (picking === "end") return '<span class="cal-hint">Check-in <b>' + nice(start) + "</b>. Now choose check-out.</span>";
            return '<span class="cal-hint">Choose your check-in day</span>';
        }

        function render(dir) {
            var second = new Date(view.getFullYear(), view.getMonth() + 1, 1);
            var minMonth = new Date(min.getFullYear(), min.getMonth(), 1);
            cal.innerHTML =
                '<div class="cal-head">' + hint() +
                '<div class="cal-nav"><button type="button" data-nav="-1" aria-label="Previous month"' + (view <= minMonth ? " disabled" : "") + '>&#8249;</button>' +
                '<button type="button" data-nav="1" aria-label="Next month">&#8250;</button></div></div>' +
                '<div class="cal-months' + (dir ? " slide-" + dir : "") + '">' + monthHtml(view) + monthHtml(second) + "</div>" +
                '<div class="cal-foot"><span class="cal-hint">' + (start && end ? nice(start) + " to " + nice(end) : "Up to " + MAX_NIGHTS + " nights") + "</span>" +
                '<button type="button" class="btn btn-ghost btn-sm" data-close>' + (start && end ? "Done" : "Close") + "</button></div>";
            refreshButtons();
        }

        function open(which) {
            picking = which === "end" && start ? "end" : "start";
            if (picking === "start") { saved = [start, end]; }
            var focus = picking === "end" && end ? end : (start || min);
            view = new Date(focus.getFullYear(), focus.getMonth(), 1);
            if (!cal.hidden) { render(); return; }
            document.querySelectorAll(".cal:not([hidden])").forEach(function (c) { if (c !== cal) c.hidden = true; });
            cal.classList.remove("is-closing");
            cal.hidden = false;
            render();
        }

        function close(commit) {
            if (cal.hidden) return;
            if (!commit || !(start && end)) { start = saved[0]; end = saved[1]; }
            cal.classList.add("is-closing");
            setTimeout(function () { cal.hidden = true; cal.classList.remove("is-closing"); refreshButtons(); }, reduced ? 0 : 220);
            refreshButtons();
        }

        cal.addEventListener("click", function (e) {
            e.stopPropagation();
            var nav = e.target.closest("[data-nav]");
            if (nav && !nav.disabled) {
                var step = +nav.getAttribute("data-nav");
                view = new Date(view.getFullYear(), view.getMonth() + step, 1);
                render(step > 0 ? "next" : "prev");
                return;
            }
            if (e.target.closest("[data-close]")) { close(true); return; }
            var day = e.target.closest(".cal-day");
            if (!day || day.disabled) return;
            var d = parse(day.getAttribute("data-d"));
            if (picking === "start") {
                start = d; end = null; picking = "end";
                render();
            } else {
                end = d;
                ci.value = iso(start); co.value = iso(end);
                saved = [start, end];
                render();
                setTimeout(function () {
                    close(true);
                    if (autoSubmit) { if (form.requestSubmit) form.requestSubmit(); else form.submit(); }
                }, reduced ? 0 : 450);
            }
        });

        // preview the range while hovering over a check-out day
        cal.addEventListener("mouseover", function (e) {
            if (picking !== "end" || !start) return;
            var day = e.target.closest(".cal-day");
            var hover = day && !day.disabled ? parse(day.getAttribute("data-d")) : null;
            cal.querySelectorAll(".cal-day").forEach(function (b) {
                var d = parse(b.getAttribute("data-d"));
                b.classList.toggle("in-preview", !!hover && d > start && d < hover);
            });
        });

        document.addEventListener("click", function (e) {
            if (!cal.hidden && !cal.contains(e.target) && e.target !== btnIn && e.target !== btnOut &&
                !btnIn.contains(e.target) && !btnOut.contains(e.target)) close(false);
        });
        document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !cal.hidden) { close(false); btnIn.focus(); } });

        // a calendar left half done: put the old dates back before sending
        form.addEventListener("submit", function () {
            if (!(start && end)) { start = saved[0]; end = saved[1]; }
            if (start) ci.value = iso(start);
            if (end) co.value = iso(end);
        });

        refreshButtons();
    }

    // =================================================================
    // 2. Guests stepper
    // =================================================================
    function initStepper(select) {
        if (select.options.length < 2) return;
        var box = document.createElement("div");
        box.className = "stepper";
        box.innerHTML = '<button type="button" aria-label="One guest fewer">&minus;</button><output aria-live="polite"></output><button type="button" aria-label="One more guest">+</button>';
        select.classList.add("sr-only");
        select.setAttribute("tabindex", "-1");
        select.parentNode.insertBefore(box, select.nextSibling);
        var minus = box.children[0], out = box.children[1], plus = box.children[2];
        function show() {
            out.textContent = select.options[select.selectedIndex].text;
            minus.disabled = select.selectedIndex === 0;
            plus.disabled = select.selectedIndex === select.options.length - 1;
            out.animate && !reduced && out.animate([{ transform: "scale(.8)", opacity: .4 }, { transform: "none", opacity: 1 }], { duration: 260, easing: "ease-out" });
        }
        minus.addEventListener("click", function () { if (select.selectedIndex > 0) { select.selectedIndex--; show(); } });
        plus.addEventListener("click", function () { if (select.selectedIndex < select.options.length - 1) { select.selectedIndex++; show(); } });
        var lbl = document.querySelector('label[for="' + select.id + '"]');
        if (lbl) lbl.addEventListener("click", function (e) { e.preventDefault(); plus.focus(); });
        show();
    }

    // =================================================================
    // 3. Motion
    // =================================================================

    // first visit in this tab: let the loader play, then remember it
    if (root.classList.contains("intro")) {
        try { sessionStorage.setItem("sagewood-intro", "1"); } catch (e) { /* private mode */ }
        setTimeout(function () { root.classList.remove("intro"); }, reduced ? 0 : 2600);
    }

    // header: frosted after scrolling, hides while scrolling down, comes back when scrolling up
    var header = document.querySelector(".site-header");
    if (header) {
        var lastY = window.scrollY, ticking = false;
        var onScroll = function () {
            var y = window.scrollY;
            header.classList.toggle("is-scrolled", y > 30);
            var calOpen = document.querySelector(".cal:not([hidden])");
            header.classList.toggle("is-hidden", y > 260 && y > lastY && !calOpen);
            lastY = y; ticking = false;
        };
        window.addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
        onScroll();
    }

    // cards in grids reveal one after another without extra markup in the JSPs
    document.querySelectorAll(".room-grid, .booking-grid, .type-grid, .stats, .specs, .amenity-grid, .intro-photos").forEach(function (g) {
        g.setAttribute("data-stagger", "");
        Array.prototype.forEach.call(g.children, function (c) { if (!c.hasAttribute("data-reveal")) c.setAttribute("data-reveal", ""); });
    });

    // scroll reveals; [data-stagger] gives its [data-reveal] children growing delays
    document.querySelectorAll("[data-stagger]").forEach(function (group) {
        group.querySelectorAll("[data-reveal]").forEach(function (el, i) { el.style.setProperty("--delay", (i * 0.09) + "s"); });
    });
    var revealables = document.querySelectorAll("[data-reveal], .steps");
    if ("IntersectionObserver" in window && !reduced) {
        var io = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
                if (en.isIntersecting) { en.target.classList.add("is-in"); io.unobserve(en.target); }
            });
        }, { rootMargin: "0px 0px -8% 0px", threshold: 0.12 });
        revealables.forEach(function (el) { io.observe(el); });
    } else {
        revealables.forEach(function (el) { el.classList.add("is-in"); });
    }

    // numbers that count up when they appear: <b data-count>₹1,23,450</b>
    function countUp(el) {
        var node = Array.prototype.find.call(el.childNodes, function (n) { return n.nodeType === 3 && /\d/.test(n.nodeValue); });
        if (!node) return;
        var text = node.nodeValue, m = /[\d,]+(\.\d+)?/.exec(text);
        if (!m) return;
        var target = parseFloat(m[0].replace(/,/g, "")), decimals = m[1] ? m[1].length - 1 : 0;
        // keep the grouping the server used: "1,23,450" (Indian), "123,450" or "450"
        var locale = /\d,\d\d,/.test(m[0]) ? "en-IN" : (m[0].indexOf(",") !== -1 ? "en-US" : null);
        var fmt = function (v) {
            return locale ? v.toLocaleString(locale, { minimumFractionDigits: decimals, maximumFractionDigits: decimals }) : v.toFixed(decimals);
        };
        var t0 = null, dur = 1300;
        function frame(t) {
            if (!t0) t0 = t;
            var p = Math.min(1, (t - t0) / dur), eased = 1 - Math.pow(1 - p, 4);
            node.nodeValue = text.slice(0, m.index) + fmt(target * eased) + text.slice(m.index + m[0].length);
            if (p < 1) requestAnimationFrame(frame);
        }
        requestAnimationFrame(frame);
    }
    if (!reduced && "IntersectionObserver" in window) {
        var cio = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) { if (en.isIntersecting) { countUp(en.target); cio.unobserve(en.target); } });
        }, { threshold: 0.5 });
        document.querySelectorAll("[data-count]").forEach(function (el) { cio.observe(el); });
    }

    // room board tiles pop in one after another
    document.querySelectorAll(".board .rtile").forEach(function (t, i) { t.style.setProperty("--i", i); });

    // the photo strip: double the photos so the loop never shows a gap
    document.querySelectorAll(".strip-track").forEach(function (track) {
        Array.prototype.slice.call(track.children).forEach(function (fig) {
            var copy = fig.cloneNode(true);
            copy.setAttribute("aria-hidden", "true");
            copy.querySelectorAll("img").forEach(function (img) { img.alt = ""; });
            track.appendChild(copy);
        });
    });

    // ripple where a button is pressed
    document.addEventListener("pointerdown", function (e) {
        var btn = e.target.closest(".btn");
        if (!btn || reduced) return;
        var r = btn.getBoundingClientRect(), size = Math.max(r.width, r.height) * 2.2;
        var s = document.createElement("span");
        s.className = "ripple";
        s.style.cssText = "width:" + size + "px;height:" + size + "px;left:" + (e.clientX - r.left - size / 2) + "px;top:" + (e.clientY - r.top - size / 2) + "px";
        btn.appendChild(s);
        setTimeout(function () { s.remove(); }, 700);
    });

    // leaving the page: progress bar, and a spinner on the button that sent a form
    function leaving() { root.classList.add("is-leaving"); }
    document.addEventListener("click", function (e) {
        var a = e.target.closest("a[href]");
        if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || a.target === "_blank") return;
        var url = new URL(a.href, location.href);
        if (url.origin !== location.origin || (url.pathname === location.pathname && url.search === location.search && url.hash)) return;
        leaving();
    });
    document.addEventListener("submit", function (e) {
        if (e.defaultPrevented) return;
        var btn = e.submitter || e.target.querySelector("button[type=submit], button:not([type])");
        if (btn && btn.classList.contains("btn")) btn.classList.add("is-loading");
        leaving();
    });
    window.addEventListener("pageshow", function () {
        root.classList.remove("is-leaving");
        document.querySelectorAll(".is-loading").forEach(function (b) { b.classList.remove("is-loading"); });
    });

    // toasts: a close button, and success messages leave by themselves
    document.querySelectorAll(".notices .notice").forEach(function (n) {
        var x = document.createElement("button");
        x.type = "button"; x.className = "notice-close"; x.setAttribute("aria-label", "Dismiss");
        x.innerHTML = '<svg class="i i-sm" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>';
        n.appendChild(x);
        var dismiss = function () { n.classList.add("is-leaving"); setTimeout(function () { n.remove(); }, 450); };
        x.addEventListener("click", dismiss);
        if (!n.classList.contains("notice-error")) setTimeout(dismiss, 7000);
    });

    // set up the calendars and steppers
    document.querySelectorAll("form").forEach(initRange);
    document.querySelectorAll("select[name=guests]").forEach(initStepper);
})();
