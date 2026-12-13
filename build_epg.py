import gzip
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

EPG_URLS = [
    "https://GaneshT2305.github.io/india-epg/epg.xml.gz",
    "https://avkb.short.gy/jioepg.xml.gz",
    "https://raw.githubusercontent.com/mitthu786/tvepg/main/jiotv/epg.xml.gz",
]

gz_file = "/tmp/fresh_epg.xml.gz"
out_file = "epg.json"

downloaded = False
for url in EPG_URLS:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw_bytes = resp.read()
        with open(gz_file, "wb") as f:
            f.write(raw_bytes)
        downloaded = True
        print("Downloaded from:", url)
        break
    except Exception as e:
        print("Failed:", url, "->", e)

if not downloaded:
    raise RuntimeError("No EPG source reachable")

telugu_keywords = [
    "telugu", "maa", "zee telugu", "zee cinemalu", "etv", "gemini",
    "tv9 telugu", "ntv", "sakshi", "tv5", "hmtv", "v6", "10tv",
    "k music", "svbc", "raj news telugu", "studio n", "teluguone"
]

exclude_items = [
    "885", "1605", "1426", "1958", "2947", "3320",
    "tv5 monde", "bangla bhakti", "santvani", "sidharth bhakti",
    "jeewan bhakti", "zb bhakti"
]

def is_telugu(ch_id, names):
    text = f"{ch_id} {' '.join(names)}".lower()
    if any(x in text for x in exclude_items):
        return False
    return any(k in text for k in telugu_keywords)

with gzip.open(gz_file, "rb") as f:
    root = ET.parse(f).getroot()

epg_map = {}
for ch in root.findall("channel"):
    ch_id = ch.attrib.get("id", "").strip()
    names = [d.text.strip() for d in ch.findall("display-name") if d.text and d.text.strip()]
    if ch_id and is_telugu(ch_id, names):
        epg_map[ch_id] = {
            "id": ch_id,
            "name": names[0] if names else ch_id,
            "shows": []
        }

starts = []
stops = []
for prog in root.findall("programme"):
    ch_id = prog.attrib.get("channel", "").strip()
    s = prog.attrib.get("start", "").strip()
    e = prog.attrib.get("stop", "").strip()
    if ch_id in epg_map:
        if s:
            starts.append(s)
        if e:
            stops.append(e)
        t_el = prog.find("title")
        c_el = prog.find("category")
        epg_map[ch_id]["shows"].append({
            "start": s,
            "stop": e,
            "title": t_el.text.strip() if t_el is not None and t_el.text else "",
            "category": c_el.text.strip() if c_el is not None and c_el.text else "",
        })

aliases = {
    "star maa hd": "1112", "star maa": "1112", "maa tv": "1112",
    "maa movies hd": "760", "star maa movies hd": "760",
    "maa gold": "1137", "maa music": "1129",
    "zee telugu hd": "1354", "zee telugu": "638",
    "zee cinemalu hd": "1363", "zee cinemalu": "413",
    "etv hd": "1973", "etv telugu": "629",
    "etv cinema hd": "1665", "etv cinema": "252",
    "etv plus hd": "2956", "etv plus": "692",
    "etv life": "570", "etv music": "565",
    "etv ap": "614", "etv andhra pradesh": "614",
    "etv ts": "630", "etv telangana": "630",
    "gemini hd": "897", "sun gemini hd": "897",
    "gemini movies hd": "899", "sun gemini movies hd": "899",
    "gemini music hd": "898", "sun gemini music hd": "898",
    "gemini comedy": "729", "sun gemini comedy": "729",
    "gemini life": "684", "sun gemini life": "684",
    "tv9 telugu": "618", "ntv": "646", "sakshi tv": "632",
    "v6 news": "769", "svbc": "1850",
    "star sports 2 telugu": "2852",
    "sony ten 4 hd telugu": "1773", "sony ten 4 telugu": "1775",
    "sony yay telugu": "874",
    "cartoon network telugu": "166", "cartoon network hd+ telugu": "1080",
    "pogo telugu": "1883", "nick telugu": "543",
    "discovery telugu": "576", "discovery hd telugu": "3446",
    "history tv18 hd telugu": "577",
}

final_epg = dict(epg_map)
for alias_k, src_id in aliases.items():
    if src_id in epg_map and alias_k not in final_epg:
        final_epg[alias_k] = {
            "id": src_id,
            "name": alias_k.upper(),
            "shows": epg_map[src_id]["shows"],
        }

with open(out_file, "w", encoding="utf-8") as out:
    json.dump(final_epg, out, separators=(",", ":"), ensure_ascii=False)

print("Channels:", len(epg_map), "| Total keys:", len(final_epg))
print("Min start:", min(starts) if starts else "NONE")
print("Max stop :", max(stops) if stops else "NONE")
      
