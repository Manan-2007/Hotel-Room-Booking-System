"""
Turns the website's own line icons (src/main/webapp/images/icons.svg) into PNG badges for the slides.
    python3 make_icons.py && node shoot.mjs icons.json
"""
import json
import re

SPRITE = "../../../src/main/webapp/images/icons.svg"
NAMES = ["calendar", "rupee", "search", "list", "bed", "users", "key", "door", "grid", "check", "alert", "x",
         "leaf", "globe", "edit", "trash", "clock", "mountain", "sofa", "wifi", "print", "info", "login", "pin",
         "arrow", "plus", "logout", "size", "desk", "cup", "bath"]
symbols = re.findall(r'<symbol id="([^"]+)" viewBox="0 0 24 24">(.*?)</symbol>', open(SPRITE).read(), re.S)
paths = {k: v for k, v in symbols}

STYLES = {  # badge background, icon colour
    "dark": ("#5E7261", "#FFFFFF"),
    "light": ("#D9E1D9", "#4E6151"),
    "sand": ("#EADFD2", "#7A5F45"),
}
html = ["<!DOCTYPE html><html><head><meta charset='utf-8'><style>",
        "body{margin:0;background:transparent} .b{width:96px;height:96px;border-radius:50%;display:inline-grid;place-items:center;margin:4px}",
        "svg{width:50px;height:50px;fill:none;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}</style></head><body>"]
jobs = []
for style, (bg, fg) in STYLES.items():
    for n in NAMES:
        bid = f"{style}-{n}"
        html.append(f"<div class='b' id='{bid}' style='background:{bg}'><svg viewBox='0 0 24 24' stroke='{fg}'>{paths[n]}</svg></div>")
        jobs.append({"type": "png", "file": "icons.html", "out": f"icons/{bid}.png", "width": 800, "height": 1600,
                     "scale": 3, "selector": f"#{bid}"})
html.append("</body></html>")
open("icons.html", "w").write("\n".join(html))
json.dump({"base": "", "jobs": jobs}, open("icons.json", "w"), indent=1)
print(len(jobs), "icons")
