"""Måling: kan en browser kalde ruteberegnerne direkte (CORS), og hvad svarer 'table'-tjenesten?
Ikast (56.1387, 9.1577) -> tre ladere i nærheden. Skriver kun til loggen."""
import urllib.request, urllib.error, json
COORDS = "9.1577,56.1387;9.1622,56.1350;9.1879,56.1290;8.9731,56.1361"
URLS = [
    "https://router.project-osrm.org/table/v1/driving/" + COORDS + "?sources=0&annotations=distance,duration",
    "https://routing.openstreetmap.de/routed-car/table/v1/driving/" + COORDS + "?sources=0&annotations=distance,duration",
]
for u in URLS:
    h = {"User-Agent": "Mozilla/5.0", "Origin": "https://favetronics.github.io"}
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=30)
        code, hdr, body = r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        code, hdr, body = e.code, e.headers, e.read()
    except Exception as e:
        print(u, "FEJL", repr(e)); continue
    print(f"\n{u}\n  HTTP {code}  Access-Control-Allow-Origin: {hdr.get('Access-Control-Allow-Origin')}")
    try:
        d = json.loads(body); print("  code:", d.get("code"), " distances:", d.get("distances"), " durations:", d.get("durations"))
    except Exception:
        print("  body:", body[:300])
