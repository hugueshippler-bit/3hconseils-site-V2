"""Signale à IndexNow (Bing, Yandex, Seznam, Naver…) les pages HTML modifiées par le dernier push."""
import json, subprocess, urllib.request, sys
KEY = "dbc5ad050c75116981e2f2924562217e"
HOST = "www.3hconseils.com"
def changed():
    try:
        out = subprocess.check_output(["git", "diff", "--name-only", "HEAD~1", "HEAD"], text=True)
    except Exception:
        return []
    urls = []
    for f in out.split():
        if f.endswith(".html") and "/" not in f:
            urls.append(f"https://{HOST}/" + ("" if f == "index.html" else f))
    return urls
urls = changed()
msg = subprocess.check_output(["git", "log", "-5", "--format=%s"], text=True)
if "indexnow-all" in msg:
    import re
    urls = sorted(set(re.findall(r"<loc>(https://www\.3hconseils\.com/[^<]*)</loc>", open("sitemap.xml", encoding="utf-8").read())))
if not urls:
    print("Aucune page à signaler."); sys.exit(0)
body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body, headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("IndexNow :", r.status, len(urls), "URL")
except Exception as e:
    print("IndexNow : échec non bloquant :", e)
