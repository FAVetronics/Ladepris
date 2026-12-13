"""Måling: hvor henter suc-tracker.eu sine Tesla-priser fra? Skriver kun til loggen."""
import re, urllib.request, urllib.error, urllib.parse
BASE = "https://suc-tracker.eu/"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0 Safari/537.36"}
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        return r.status, r.headers.get("content-type"), r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type"), e.read()
code, ct, html = get(BASE); html = html.decode("utf-8", "replace")
print("forside:", code, ct, len(html)); print(html[:1500])
scripts = set(re.findall(r'<script[^>]+src="([^"]+)"', html)) | set(re.findall(r'href="([^"]+\.js)"', html))
print("\nscripts:", scripts)
seen = set()
for s in scripts:
    u = urllib.parse.urljoin(BASE, s)
    code, ct, js = get(u); js = js.decode("utf-8", "replace")
    print(f"\n### {u} {code} {len(js)} bytes")
    for m in sorted(set(re.findall(r'["\'`](https?://[^"\'`\s]{6,200})["\'`]', js))): print("  url:", m)
    for m in sorted(set(re.findall(r'["\'`](/(?:api|data|v\d)[^"\'`\s]{0,150})["\'`]', js))): print("  path:", m)
    for kw in ("fetch(", "supabase", "firebase", "member", "nonMember", "non_member", "tou", "Denmark", "DK"):
        for m in list(re.finditer(re.escape(kw), js))[:3]:
            print(f"  [{kw}]", js[max(0, m.start()-150):m.end()+150].replace("\n", " "))
for p in ("robots.txt", "sitemap.xml", "api", "api/sites", "data.json", "prices.json"):
    code, ct, b = get(BASE + p); print(f"\n/{p}: {code} {ct} {b[:300]!r}")
