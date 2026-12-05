"""Lists character LoRAs on Civitai for each base model, most downloaded first: python -I civitai_characters.py <out.json> <base model> ...

Reads the public model list (no account, no key). Leaves out LoRAs of real people and ones marked nsfw. Nothing is downloaded here.
"""
import json
import sys
import time
import urllib.parse
import urllib.request

API = "https://civitai.com/api/v1/models"
found = {}
for base in sys.argv[2:]:
    url = API + "?" + urllib.parse.urlencode({"types": "LORA", "tag": "character", "limit": 40, "sort": "Most Downloaded", "baseModels": base, "nsfw": "false"})
    for attempt in range(3):
        try:
            items = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lora-structure-survey/1.0"}), timeout=60).read()).get("items", [])
            break
        except Exception as error:
            items = []
            time.sleep(5)
    rows = []
    for item in items:
        if item.get("poi") or item.get("nsfw"):
            continue
        for version in item.get("modelVersions", []):
            file = next((f for f in version.get("files", []) if f["name"].endswith(".safetensors")), None)
            if version.get("baseModel") == base and file:
                rows.append({"name": item["name"], "downloads": item.get("stats", {}).get("downloadCount", 0), "version": version["id"], "file": file["name"], "kb": round(file["sizeKB"]),
                             "sha256": file.get("hashes", {}).get("SHA256", "").lower(), "url": file["downloadUrl"], "words": version.get("trainedWords", [])[:4]})
                break
    found[base] = rows
    print(f"== {base}: {len(rows)}")
    for row in rows[:8]:
        print(f"   {row['downloads']:7d} {row['version']} {row['kb'] // 1024:5d}MB {row['name'][:60]} | {row['file'][:40]} | {', '.join(row['words'])[:70]}")
    time.sleep(1)
json.dump(found, open(sys.argv[1], "w"), indent=1)
