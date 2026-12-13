"""Måling: hvorfor svarer circlek.dk/priser 403 fra GitHub Actions? Skriver kun til loggen."""
import urllib.request, urllib.error, json
URLS = ["https://www.circlek.dk/priser", "https://www.circlek.dk/", "https://www.circlek.dk/export/price/28"]
UAS = {
    "vores UA": "favetronics-ladepris (github.com/FAVetronics/Ladepris)",
    "browser UA": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
}
try:
    print("runner-IP:", urllib.request.urlopen("https://api.ipify.org", timeout=20).read().decode())
except Exception as e:
    print("IP ukendt", e)
for u in URLS:
    for name, ua in UAS.items():
        h = {"User-Agent": ua, "Accept": "text/html,application/xhtml+xml,*/*;q=0.8", "Accept-Language": "da-DK,da;q=0.9"}
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60)
            code, hdr, body = r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            code, hdr, body = e.code, e.headers, e.read()
        except Exception as e:
            print(f"{u} [{name}]: {e!r}"); continue
        keep = {k: v for k, v in hdr.items() if k.lower() in (
            "server", "cf-ray", "cf-mitigated", "akamai-grn", "x-iinfo", "x-cdn", "via", "x-cache", "content-type")}
        print(f"\n{u} [{name}] -> HTTP {code}, {len(body)} bytes")
        print("  headers:", json.dumps(keep)[:600])
        print("  body:", body[:300].decode("utf-8", "replace").replace("\n", " "))
