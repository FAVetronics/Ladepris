"""Måling: kan Teslas egne offentlige sider/endpoints levere Supercharger-priser for Ikast?"""
import json, re, urllib.request, urllib.error
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept": "text/html,application/json,*/*", "Accept-Language": "da-DK,da;q=0.9,en;q=0.8"}
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
        return r.status, dict(r.headers), r.read()
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), e.read()
    except Exception as e:
        return None, {}, repr(e).encode()

# 1) Teslas lokations-id for Ikast fra supercharge.info
sites = json.loads(get("https://supercharge.info/service/supercharge/allSites")[2])
ik = [s for s in sites if (s.get("address") or {}).get("country") == "Denmark" and "Ikast" in (s.get("name") or "")]
print("supercharge.info Ikast:", json.dumps(ik, ensure_ascii=False)[:1200])
slug = ik[0].get("locationId") if ik else None
print("slug:", slug)

# 2) robots.txt hos Tesla
c, h, b = get("https://www.tesla.com/robots.txt")
print("\nrobots.txt", c); txt = b.decode("utf-8", "replace")
print("\n".join(l for l in txt.splitlines() if "findus" in l.lower() or "api" in l.lower() or l.lower().startswith("user-agent"))[:2000])

# 3) offentlige sider/endpoints
for u in [f"https://www.tesla.com/da_DK/findus/location/supercharger/{slug}",
          f"https://www.tesla.com/findus/location/supercharger/{slug}",
          f"https://www.tesla.com/api/findus/get-location-details?locationSlug={slug}&functionTypes=supercharger&locale=da_DK&isInHkMoTw=false"]:
    c, h, b = get(u)
    t = b.decode("utf-8", "replace")
    print(f"\n### {u}\n  HTTP {c}  server={h.get('Server')}  type={h.get('Content-Type')}  {len(b)} bytes")
    for kw in ("kr/kWh", "kWh", "DKK", "pricing", "price", "Access Denied", "akamai", "captcha"):
        for m in list(re.finditer(re.escape(kw), t, re.I))[:2]:
            print(f"  [{kw}]", re.sub(r"\s+", " ", t[max(0, m.start()-200):m.end()+200]))
