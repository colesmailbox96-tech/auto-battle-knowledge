"""Validate the published build guide mirror (standard library only)."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen

p = argparse.ArgumentParser()
p.add_argument("--site", action="store_true")
args = p.parse_args()
root = Path(__file__).resolve().parent
contents = (root / "build-guides.json").read_bytes()
m = json.loads((root / "build-guides-manifest.json").read_bytes())
f = m["files"]["build-guides.json"]
assert f["url"] == "https://auto-battle-codex.beautifulend535.chatgpt.site/build-guides.json"
assert f["bytes"] == len(contents)
assert f["sha256"] == hashlib.sha256(contents).hexdigest()
d = json.loads(contents)
assert d["release_version"] == m["release_version"]
assert len(d["entries"]) == len({v["id"] for v in d["entries"]}) == m["counts"]["build_guides"]
if args.site:
    with urlopen(f["url"], timeout=15) as response:
        assert response.geturl() == f["url"]
        assert response.read(len(contents) + 1) == contents
print(f"Verified {len(d['entries'])} build guides at release {d['release_version']}.")
