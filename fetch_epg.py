import json
import requests

CHANNELS = ["144"]
OFFSET = 0

HEADERS = {
    "User-Agent": "okhttp/4.2.2",
    "Accept-Encoding": "gzip",
    "appkey": "NzNiMDhlYzQyNjJm",
    "os": "android",
    "devicetype": "phone",
    "versionCode": "315",
}

output = {}

for cid in CHANNELS:
    url = f"https://jiotvapi.cdn.jio.com/apis/v1.3/getepg/get?channel_id={cid}&offset={OFFSET}"
    res = requests.get(url, headers=HEADERS, timeout=15)
    if res.status_code == 200:
        output[cid] = res.json()
    else:
        output[cid] = {"error": res.status_code, "message": res.text[:200]}

with open("epg.json", "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, indent=2)

print("Saved epg.json")
