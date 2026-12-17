"""Check the player-guide data mirror and optionally compare the canonical bytes."""
import argparse, hashlib, json
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
base = Path(__file__).resolve().parent
p = argparse.ArgumentParser()
p.add_argument("--site", action="store_true", help="Compare the canonical publicly served bytes.")
a = p.parse_args()
manifest = json.loads((base / "player-guide-manifest.json").read_bytes())
keys = {"campaign.json", "equipment-tiers.json", "bestiary-templates.json", "boons-index.json"}
assert set(manifest["files"]) == keys
for name, entry in manifest["files"].items():
    ref = urlsplit(entry["url"])
    assert ref.scheme == "https" and ref.netloc == "auto-battle-codex.beautifulend535.chatgpt.site"
    assert ref.path == "/" + name and not ref.query and not ref.fragment
    content = (base / name).read_bytes()
    assert len(content) == entry["bytes"]
    assert hashlib.sha256(content).hexdigest() == entry["sha256"], name
    assert json.loads(content)["release_version"] == manifest["release_version"]
    if a.site:
        with urlopen(entry["url"], timeout=20) as response:
            assert response.geturl() == entry["url"]
            assert response.read(entry["bytes"] + 1) == content, name
print(f"Verified {len(keys)} Codex supplement files at release {manifest['release_version']}.")
