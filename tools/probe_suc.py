"""Måling: struktur af suc-tracker.eu/data/europe.json + hvordan appen tolker felterne."""
import json, re, urllib.request
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/131.0 Safari/537.36", "Accept": "application/json"}
def get(u):
    r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60)
    print(u, r.status, dict(r.headers))
    return r.read()
b = get("https://suc-tracker.eu/data/europe.json"); print(len(b), "bytes, første bytes:", b[:16].hex())
import gzip, zlib
for name, f in (("rå", lambda x: x), ("gzip", gzip.decompress), ("zlib", zlib.decompress),
                ("brotli", lambda x: __import__("brotli").decompress(x))):
    try: d = json.loads(f(b)); print("dekodet som", name); break
    except Exception as e: print(name, "nej:", repr(e)[:80])
def shape(x, depth=0):
    if isinstance(x, dict): return {k: shape(v, depth+1) if depth < 2 else type(v).__name__ for k, v in list(x.items())[:25]}
    if isinstance(x, list): return [f"list[{len(x)}]", shape(x[0], depth+1) if x else None]
    return type(x).__name__
print("FORM:", json.dumps(shape(d), ensure_ascii=False)[:3000])
# find danske stationer
blob = json.dumps(d, ensure_ascii=False)
items = d if isinstance(d, list) else next((v for v in d.values() if isinstance(v, list) and len(v) > 100), [])
dk = [s for s in items if "Denmark" in json.dumps(s, ensure_ascii=False) or '"DK"' in json.dumps(s)]
print("stationer i alt:", len(items), " danske:", len(dk))
for s in [x for x in dk if "Ikast" in json.dumps(x, ensure_ascii=False)][:1] + dk[:2]:
    print("\nDANSK EKSEMPEL:", json.dumps(s, ensure_ascii=False)[:4000])
print("\nmeta (ikke-liste felter):", {k: v for k, v in (d.items() if isinstance(d, dict) else []) if not isinstance(v, list)})
js = urllib.request.urlopen(urllib.request.Request("https://suc-tracker.eu/assets/index-B8eC-q2B.js", headers=UA)).read().decode()
for kw in ("member", "Member", "nonTesla", "non-Tesla", "tou", "TOU", "idle", "congestion", "priceBook", "pricing", "kwh", "kWh"):
    for m in list(re.finditer(re.escape(kw), js))[:2]:
        print(f"\n[{kw}]", js[max(0, m.start()-200):m.end()+200].replace("\n", " "))
