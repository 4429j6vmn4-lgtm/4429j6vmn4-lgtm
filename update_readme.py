"""Refresh the 'Latest on YouTube' list in README.md from the channel's public RSS feed."""
import re, urllib.request, xml.etree.ElementTree as ET

FEED = "https://www.youtube.com/feeds/videos.xml?channel_id=UCtir422oAKYpvXyFPSHQoRA"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
DATE_ONLY = re.compile(r"^\d{1,2} \w+ \d{4}$")

root = ET.fromstring(urllib.request.urlopen(FEED, timeout=30).read())
lines = []
for e in root.findall("a:entry", NS):
    title = re.sub(r"\s*#\w+", "", e.find("a:title", NS).text.split("\n")[0]).strip()
    if not title or DATE_ONLY.match(title):
        continue
    vid = e.find("yt:videoId", NS).text
    day = e.find("a:published", NS).text[:10]
    lines.append(f"- [{title}](https://www.youtube.com/watch?v={vid}) · {day}")
    if len(lines) == 6:
        break

readme = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- LATEST:START -->\n).*?(<!-- LATEST:END -->)",
             lambda m: m.group(1) + "\n".join(lines) + "\n" + m.group(2), readme, flags=re.S)
if new != readme:
    open("README.md", "w", encoding="utf-8", newline="\n").write(new)
    print("README updated")
else:
    print("No change")
