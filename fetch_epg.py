import json
import time
import requests

TELUGU_CHANNELS = {
    "1163": "Star Maa HD",
    "646": "Star Maa",
    "1164": "Star Maa Movies HD",
    "647": "Star Maa Movies",
    "648": "Star Maa Music",
    "649": "Star Maa Gold",
    "1147": "Zee Telugu HD",
    "652": "Zee Telugu",
    "1148": "Zee Cinemalu HD",
    "653": "Zee Cinemalu",
    "1205": "ETV HD",
    "650": "ETV Telugu",
    "1206": "ETV Plus HD",
    "1207": "ETV Cinema HD",
    "651": "ETV Abhiruchi",
    "1149": "Gemini TV HD",
    "654": "Gemini TV",
    "1150": "Gemini Movies HD",
    "655": "Gemini Movies",
    "656": "Gemini Music",
    "658": "TV9 Telugu",
    "659": "NTV Telugu",
    "660": "Sakshi TV",
    "661": "TV5 News",
}

EPG_SOURCE_MAP = {
    "1163": "1138",  # Star Maa HD -> 1138
    "1164": "647",   # Star Maa Movies HD -> Star Maa Movies
    "1147": "652",   # Zee Telugu HD -> Zee Telugu
    "1149": "654",   # Gemini TV HD -> Gemini TV
    "1150": "655",   # Gemini Movies HD -> Gemini Movies
}

HEADERS = {
    "User-Agent": "okhttp/4.2.2",
    "Accept-Encoding": "gzip",
    "appkey": "NzNiMDhlYzQyNjJj",
    "os": "android",
    "devicetype": "phone",
    "versionCode": "315",
}

all_epg = {}

for cid, name in TELUGU_CHANNELS.items():
    src_cid = EPG_SOURCE_MAP.get(cid, cid)
    url = f"https://jiotvapi.cdn.jio.com/apis/v1.3/getepg/get?channel_id={src_cid}&offset=0"
    try:
        res = requests.get(url, headers=HEADERS, timeout=15)
        if res.status_code == 200:
            raw = res.json().get("epg", [])
            if raw:
                all_epg[cid] = {
                    "name": name,
                    "epg": [
                        {
                            "title": s.get("showname", ""),
                            "start": s.get("startEpoch", 0),
                            "end": s.get("endEpoch", 0),
                            "startTime": s.get("showtime", ""),
                            "endTime": s.get("endtime", ""),
                        }
                        for s in raw
                    ],
                }
                print(f"OK {cid} ({name}) <- {src_cid}: {len(raw)} shows")
    except Exception as e:
        print(f"ERR {cid}: {e}")
    time.sleep(0.15)

with open("epg.json", "w", encoding="utf-8") as f:
    json.dump(all_epg, f, ensure_ascii=False, indent=2)

print("Saved epg.json:", len(all_epg))
