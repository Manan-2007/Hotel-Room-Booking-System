"""Crawls every link, image, stylesheet and script as a visitor, a guest and the front desk; prints any that fail. Run with the site on port 8081."""
import re, urllib.request, urllib.parse, http.cookiejar, sys
BASE="http://localhost:8081"
def session(email=None, pw=None, path="/hotel/login"):
    cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    if email: op.open(BASE+path, urllib.parse.urlencode({"email":email,"password":pw}).encode())
    return op
total=0; bad=[]
for who,op in [("visitor",session()),("guest",session("arshpreet@example.com","Guest@123")),("desk",session("frontdesk@sagewood.test","Sagewood@123","/hotel/admin/login"))]:
    seen=set(); todo=["/hotel/"]
    while todo:
        u=todo.pop()
        if u in seen or "logout" in u: continue
        seen.add(u)
        try: r=op.open(BASE+u); body=r.read().decode("utf-8","ignore"); ctype=r.headers.get("content-type","")
        except urllib.error.HTTPError as e:
            if e.code!=403: bad.append((who,u,e.code))
            continue
        if "html" not in ctype: continue
        for h in re.findall(r'(?:href|src)="([^"#]+)"', body):
            h=h.replace("&amp;","&")
            if h.startswith("/hotel") and h not in seen: todo.append(h)
    total+=len(seen); print(who, len(seen), "urls")
print("total", total, "broken", bad)
