#!/usr/bin/env python3
"""Build public distribution files from a coherent canonical Codex snapshot."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

import yaml

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://auto-battle-codex.beautifulend535.chatgpt.site"
INPUTS = ("catalog.json", "bestiary.json", "mechanics.json", "knowledge.json")
SUPPLEMENTS = ("campaign.json", "build-guides.json", "bestiary-templates.json",
               "equipment-tiers.json", "boons-index.json", "traits-reference.json")
EVIDENCE = {
    "developer_documented", "direct_observation", "experimental_support",
    "mathematical_inference", "unverified_hypothesis",
}
KINDS = {"weapon": "weapons", "armor": "armor", "ring": "rings", "boon": "boons", "curse": "curses",
         "trait": "traits", "monster": "monsters", "summon": "monsters", "boss": "bosses",
         "stage": "stages", "mechanic": "mechanics", "formula": "formulas",
         "synergy": "synergies", "build": "builds", "terminology": "terminology"}
STAT = re.compile(
    r"(?i)\b(weapon damage|damage taken|crit(?:ical)? damage|crit(?:ical)? chance|max hp|max mp|"
    r"mdef|def|str|dex|int|atk|hp|mp|hit|eva|spd|luck)"
    r"\s*([+\u2212-])\s*(\d+(?:\.\d+)?)\s*(%p|pp|%)?"
)
ENEMY_EVIDENCE = {"observed": "direct_observation", "estimated": "mathematical_inference",
                  "roster": "developer_documented", "unverified": "unverified_hypothesis"}

def json_dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",",":"), allow_nan=False) + "\n"

def safe_cite(url):
    parsed = urlsplit(url)
    return parsed.scheme == "https" and parsed.netloc == urlsplit(ORIGIN).netloc

def load_snapshots(directory=None):
    blobs = {}
    for name in INPUTS + SUPPLEMENTS:
        if directory:
            raw = (directory / name).read_bytes()
        else:
            req = Request(ORIGIN + "/" + name, headers={"Accept": "application/json"})
            with urlopen(req, timeout=25) as response:
                assert safe_cite(response.url), "Unexpected source origin"
                raw = response.read()
        blobs[name] = raw
    return {k: json.loads(b) for k, b in blobs.items()}, {
        k: {"url": ORIGIN + "/" + k, "sha256": hashlib.sha256(b).hexdigest()}
        for k, b in blobs.items()
    }

def fact(classification, citation_url, scope, upstream=None):
    out = dict(classification=classification, citation_url=citation_url, scope=scope)
    if upstream is not None:
        out["upstream_class"] = upstream
    return out

def fields(obj, *keys):
    return {k: obj[k] for k in keys if k in obj}

def aliases(name):
    plain = name.replace("’", "'").replace("‘", "'")
    return [plain] if plain != name else []

def parse_stats(s):
    source = s or ""
    result = []
    for stat, sign, num, unit in STAT.findall(source):
        amount = float(num) if "." in num else int(num)
        result.append({"stat": stat.upper(), "amount": amount if sign == "+" else -amount,
                       "unit": {"%": "percent", "%p": "percentage_points", "pp": "percentage_points"}.get(unit, "points")})
    return result

def classify_enemy(raw):
    # Some upstream "confirmed" facts are composite. Do not infer the original
    # source modality from a generic confirmed flag or promote it to "developer".
    scope = raw.get("scope", "")
    evidence = raw.get("evidence")
    cls = ENEMY_EVIDENCE.get(evidence)
    if cls is None and evidence == "confirmed" and raw.get("source_type") == "in-game monster compendium":
        cls = "developer_documented"
    return fact(cls, raw.get("canonical_url") or raw.get("url"), scope, evidence)

def make(snap, manifest):
    catalog, best, mechanics, seed = (snap[x] for x in INPUTS)
    revisions = {x["codex_revision"] for x in (catalog, best, mechanics, seed)}
    versions = {x["game_version"] for x in (catalog, mechanics, seed)}
    assert len(revisions) == len(versions) == 1, "Mixed source revisions or game versions"
    assert seed["canonical_site"] == ORIGIN + "/", "Canonical source changed"
    version = versions.pop()
    revision = revisions.pop()
    date = seed["last_verified"]
    shared = {"game_version": version, "last_verified": date}
    out = {}
    all_edges = [dict(e) for e in seed["relationships"]]
    anns = dict(seed["entity_effect_annotations"])
    def push(entity):
        entity = {**shared, **entity}
        assert entity["id"] not in out, entity["id"]
        out[entity["id"]] = entity
    for e in catalog["entries"]:
        annotation = anns.get(e["id"], {})
        variants = []
        for roll in e["variants"]:
            typed = parse_stats(roll.get("stats"))
            r = {
                **fields(roll, "id", "tier", "rank", "rarity", "starred",
                         "highest_listed_card", "unlock_status", "effect_name"),
                "stats": typed if typed else None,
                "listed_stats": roll.get("stats"),
                "canonical_url": roll["citation_url"],
            }
            # Preserve observed card fields separately from the effect index.
            variants.append(r)
        push({
            "id": e["id"], "name": e["name"], "kind": e["kind"], "category": e["category"],
            "aliases": aliases(e["name"]), "description": annotation.get("description"), "base_stats": None,
            "variants": variants, "canonical_url": e["citation_url"],
            "evidence": annotation.get("evidence") or fact(
                None, e["citation_url"], "Catalogued name and listed rolls. Tooltip conditions on the linked Codex card are authoritative; no unqualified effect inference is made.",
                "catalog_snapshot"),
        })
    # Join by permanent page, preserving the original card IDs even for same-name variants.
    tiers, effects, traits = (snap[k] for k in SUPPLEMENTS[3:])
    assert all(x['game_version'] in version for x in (tiers,effects,traits))
    by_url = {e['canonical_url']: e for e in out.values() if e['kind'] in ('weapon','armor','ring','boon','trait')}
    def register(u, key, kind, name, category, scope):
        if u not in by_url:
            push(dict(id=key, kind=kind, name=name, category=category, canonical_url=u, aliases=aliases(name),
                      variants=[], evidence=fact(None,u,scope,'published_reference')))
            by_url[u] = out[key]
        assert by_url[u]['kind']==kind
        return by_url[u]
    for t in tiers['entries']:
        url=t['canonical_url']
        row=register(url,url.split('/entries/')[1],t['kind'],t['name'],t.get('weapon_class',t['kind'].title()),
                     'Base tiers and eligibility only. A tier does not guarantee a drop or a roll.')
        row.setdefault('templates',[]).append(fields(t,'id','rarity','effect_name','natural_drop_pool','unlock_clear_count'))
        if not row['variants']:
            row['variants']=[dict(id=t['id'],rarity=t['rarity'],canonical_url=url+'#tier-stats',source='tier table')]
    for e in effects['entries']:
        url=e['canonical_url']
        row=register(url,url.split('/entries/')[1],e['kind'],e['name'],e['category'],
                     'Game version 1.0.75. Passive eligibility is specific to Explorer lobby slots.')
        row.update(fields(e,'rarity','category','can_stack','passive','resonance'))
        row['effect_id']=e['id']
        row['description']=e['effect']
        if not row['variants']:
            row['variants']=[dict(id=e['id'],rarity=e['rarity'],canonical_url=url+'#roll-effect-1',source='effect index')]
    by_name={}
    for t in traits['entries']:
        url=t['url']
        row=register(url,t['id'],'trait',t['name'],t['tree'],'Named trait. Costs refer to individual ranks. Missing values are unknown.')
        row.update(fields(t,'tree','rank_costs','total_cost','effect_scope'))
        row['description']=t['effect']
        if not row['variants']:
            row['variants']=[dict(id=t['id'],canonical_url=url,source='trait tree')]
        by_name[t['name']]=row['id']
    for t in traits['entries']:
        for parent in t['incoming'] or ():
            if parent:
                all_edges.append(dict(subject=by_name[parent],object=by_name[t['name']],predicate='related_reference',
                                      evidence=fact(None,t['url'],'Incoming tree connection. A branch may have additional requirements.','trait_tree')))

    for st in best["stages"]:
        keyed = "stage/" + st["id"]
        stage_scope = "Zone roster, stage or mode identifier; not a claim about all floors."
        push({"id": keyed, "name": st["label"], "kind": "stage", "category": st["group"],
              "aliases": [st["id"]], "canonical_url": st["browse_url"],
              "evidence": fact(None, st["browse_url"], stage_scope, "stage_index")})
    campaign, guides, templates = (snap[name] for name in SUPPLEMENTS[:3])
    assert all(source["game_version"] in version for source in (campaign, guides, templates)), "Supplement game versions must match"
    routes = {st["id"]:st for st in campaign["stages"]}
    assert len(routes) == len(campaign["stages"])
    for key,st in routes.items():
        ident = "stage/" + key
        url = st["canonical_url"]
        guide = st.get("guide") or {}
        title = key.upper() + ": " + st["name"]
        is_boss = key.endswith("-5")
        scope = "Main campaign stage. The route is distinct from Boss Run; the clear plan is a recommendation."
        evidence = fact(None, url, scope, "campaign_stage_guide")
        fields_ = {"name":title,"category":"Boss stage" if is_boss else "Campaign stage",
                  "canonical_url":url,"aliases":[key],"evidence":evidence,"description":guide.get("answer")}
        if ident in out:
            prior = out[ident]
            prior.update(fields_)
        else:
            push({"id":ident,"kind":"stage",**fields_})
        for next_stage in st.get("opens", ()):
            assert next_stage in routes, (key,next_stage)
            all_edges.append({"subject":ident,"predicate":"unlocks","object":"stage/"+next_stage,
                              "evidence":fact(None,url,"Main campaign unlock route listed in the Codex.","campaign_route")})
    raw_by_slug = {e["id"]:e for e in best["entries"]}
    template_by_slug = {t["entity_id"].removeprefix("enemy/"):t for t in templates["entries"]}
    assert len(template_by_slug) == len(templates["entries"])
    for slug in sorted(set(raw_by_slug) | set(template_by_slug)):
        e = raw_by_slug.get(slug, {})
        t = template_by_slug.get(slug, {})
        eid = "enemy/" + slug
        citation = e.get("canonical_url") or t["canonical_url"]
        assert citation == ORIGIN + "/monsters/" + slug
        location_sources = list(e.get("locations", ()))
        if t.get("stage") and not any(x["stage"] == t["stage"] and x["evidence"] == "roster" for x in location_sources):
            location_sources.append({"stage":t["stage"],"mode":"boss","floors":None,
                                     "evidence":"template_roster","note":"Main campaign boss listed in the game template; combat observations may have narrower floor evidence."})
        entries = []
        locations = []
        for x in location_sources:
            y = fields(x, "stage", "floors", "mode", "note")
            y["stage"] = "stage/" + y["stage"]
            assert y["stage"] in out, (eid,y["stage"])
            mode = x["evidence"]
            scope = x.get("note") or "Only the listed stage, mode and floors."
            class_ = ENEMY_EVIDENCE.get(mode)
            y["evidence"] = fact(class_, citation + "#locations", scope, mode)
            locations.append(y)
            all_edges.append({
                "subject": eid,
                "predicate": "listed_in" if mode in ("roster","template_roster") else "observed_in",
                "object": y["stage"],
                "evidence": y["evidence"],
                "qualifiers": fields(y, "floors", "mode"),
            })
        for x in e.get("facts", ()):
            entries.append({**fields(x, "id", "kind", "label", "value", "quantity", "unit", "series"),
                            "evidence": classify_enemy(x)})
        node = {"id":eid,"name":e.get("name") or t["name"],"kind":e.get("kind") or t["kind"],
                "aliases":e.get("aliases",[]),"base_stats":t.get("template_stats"),"facts":entries,
                "locations":locations,"known_unknowns":[("Encounter max HP (after floor and variant scaling)" if t and x.casefold()=="max hp" else x)
                                  for x in e.get("unknown",[]) if not (t and re.fullmatch(r"(?i)base (?:hp|atk|attack|physical attack|stats)(?: and (?:hp|atk|attack))?",x))],"canonical_url":citation,
                "legacy_reference_url":e.get("legacy_reference_url") or t.get("legacy_reference_url"),
                "evidence":fact(None,citation,"Evidence and encounter scope are attached to each value.","bestiary_record")}
        if t:
            node.update({"template_id":t["id"],"template_flags":fields(t,"ranged","flying"),
                         "base_stats_evidence":fact(None,citation+"#base-stats","Base template only; not scaled encounter or damage-log stats.","game_template"),
                         **fields(t,"phase_layout")})
            gate = t.get("earliest_eligible_zone")
            if gate is not None:
                node["template_zone_gate"] = gate
                if isinstance(gate,int) and 1 <= gate <= 6:
                    node["earliest_eligible_zone"] = gate
            if t.get("stage"):
                node["strategy_url"] = routes[t["stage"]]["canonical_url"]
        push(node)
        for other in e.get("related", ()):
            if other != slug and other in (raw_by_slug.keys() | template_by_slug.keys()):
                all_edges.append({"subject":eid,"predicate":"related_reference","object":"enemy/"+other,
                                  "evidence":fact(None,citation,"Bestiary navigation link, not a causal combat relationship.","reference_link")})
    for entry in mechanics["entries"]:
        push({"id": "mechanic/" + entry["id"], "name": entry["question"], "kind": "mechanic",
              "category": entry["topic"], "description": entry["answer"], "scope": entry["scope"], "table": entry.get("table"),
              "canonical_url": entry["url"], "evidence": fact(None, entry["url"], entry["scope"], "codex_explanation")})
    for key in ("formulas", "terminology", "synergies", "builds"):
        for entry in seed[key]:
            push(entry)
            for other in entry.get("members", []):
                all_edges.append({"subject": entry["id"], "predicate": "applies_to", "object": other, "evidence": entry["evidence"]})
    # Several formulas and terms cite the same page. A navigation link
    # should resolve to the actual guide or item, independent of insertion order.
    ref_by_url = {}
    for v in out.values():
        ref_by_url.setdefault(v["canonical_url"], v["id"])
        if v["kind"] in ("mechanic","weapon","armor","ring","trait","boon"):
            ref_by_url[v["canonical_url"]] = v["id"]
    def reference_id(url):
        if url in ref_by_url:
            return ref_by_url[url]
        u = urlsplit(url)
        if u.fragment and u.path == "/bestiary-reference":
            key = "enemy/" + u.fragment
            return key if key in out else None
        if u.fragment and u.path.startswith(("/mechanics/","/monsters/")):
            return ref_by_url.get(url.split("#")[0])
        return None
    for b in guides["entries"]:
        ident, url = b["id"], b["canonical_url"]
        scope = b["scope"]
        push({"id":ident,"kind":"build","name":b["title"],"description":b["answer"],"scope":scope,
              "category":b["intent"],"canonical_url":url,"aliases":[b["short_name"]],
              "evidence":fact(None,url,scope,"published_build_recommendation")})
        ref_by_url[url] = ident
        for st in b.get("stages", ()):
            dest = reference_id(st if isinstance(st, str) else st["url"])
            if dest and dest != ident:
                all_edges.append({"subject":ident,"predicate":"recommended_for","object":dest,
                                  "evidence":fact(None,url,"The guide recommends this setup for the linked stage; it is not an exclusive or universal ranking.","build_recommendation")})
        for item in b.get("kit", ()):
            dest = reference_id(item.get("url") or "")
            if dest and out[dest]["kind"] in ("weapon","armor","ring","boon","trait"):
                all_edges.append({"subject":ident,"predicate":"lists_in_loadout","object":dest,
                                  "evidence":fact(None,url,"The guide lists this item or effect; availability and alternatives are described in the loadout.","published_build_kit")})
    for st in campaign["stages"]:
        ident = "stage/"+st["id"]
        for x in (st.get("guide") or {}).get("references", ()):
            to = reference_id(x["url"])
            if to and to != ident:
                all_edges.append({"subject":ident,"predicate":"related_reference","object":to,
                                  "evidence":fact(None,st["canonical_url"],"The stage guide links this mechanic or reference; this is navigation, not an unsupported combat result.","reference_link")})
    assert not set(anns) - set(out), "Unknown content annotation IDs"
    for x in mechanics["entries"]:
        key = "mechanic/" + x["id"]
        for r in x["references"]:
            dest = reference_id(r["url"])
            if dest and dest != key:
                all_edges.append({"subject": key, "predicate": "related_reference", "object": dest,
                                  "evidence": fact(None, x["url"], "Document navigation only, not a mechanical causal claim.", "reference_link")})
    keyset, edges = set(), []
    for edge in all_edges:
        a,b = edge["subject"],edge["object"]
        assert a in out and b in out and a != b, (edge, "dangling or self-edge")
        identity = [a,edge["predicate"],b,edge.get("qualifiers")]
        signature = json.dumps(identity, sort_keys=True, ensure_ascii=True)
        if signature not in keyset:
            keyset.add(signature)
            edge["id"] = "relationship/" + hashlib.sha256(signature.encode()).hexdigest()[:20]
            edges.append(edge)
    related = {k:set() for k in out}
    for edge in edges:
        related[edge["subject"]].add(edge["object"])
        related[edge["object"]].add(edge["subject"])
    for row in out.values():
        row["related_entity_ids"] = sorted(related[row["id"]])
    ds = {
        "schema_version": 1, "release_version": seed["analysis_version"], "codex_revision": revision, "game_version": version,
        "last_verified": date, "game": catalog["game"], "reference_type": "Unofficial independent player reference",
        "canonical_site": ORIGIN + "/", "sources": manifest,
        "entities": sorted(out.values(), key=lambda row:row["id"]), "relationships": sorted(edges, key=lambda e:e["id"]),
        "hypotheses": seed.get("hypotheses", []),
    }
    return ds

def graph(ds):
    ctx = {"@vocab": ORIGIN + "/knowledge#","schema": "https://schema.org/",
           "name": "schema:name", "description":"schema:description", "canonical_url":{"@id":"schema:url","@type":"@id"},
           "subject":{"@type":"@id"}, "object":{"@type":"@id"}, "related_entity_ids":{"@type":"@id"}}
    id_=lambda s:"urn:abt-codex:"+s
    nodes = [{"@id": id_(row["id"]), "@type": ["schema:Thing",row["kind"].capitalize()],
              **fields(row,"name","description","canonical_url","game_version","last_verified","evidence"),
              **({k:row[k] for k in ("base_stats","base_stats_evidence","template_id","strategy_url","locations","legacy_reference_url") if row.get(k) is not None} if row["kind"] in ("monster","boss","summon") else {}),
              "related_entity_ids":[id_(k) for k in row["related_entity_ids"]]} for row in ds["entities"]]
    nodes.extend({"@id": id_(edge["id"]),"@type":"Relationship",
                  "subject":id_(edge["subject"]),"predicate":edge["predicate"],"object":id_(edge["object"]),
                  "evidence":edge["evidence"],**fields(edge,"qualifiers")} for edge in ds["relationships"])
    manifest = {"@id": ORIGIN + "/knowledge/#dataset", "@type":"schema:Dataset",
                "name":"Auto-Battle Codex knowledge graph", "canonical_url": ORIGIN+"/knowledge/",
                "schema:version":ds["release_version"], "schema:dateModified": ds["last_verified"],
                "schema:license":"https://creativecommons.org/licenses/by/4.0/"}
    return {"@context": ctx, "@graph":[manifest,*nodes]}

def write(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(value,encoding="utf-8")

def export(ds,root=ROOT):
    metadata = {k:ds[k] for k in ("schema_version","release_version","codex_revision","game_version","last_verified","canonical_site")}
    grouped = {name:[] for name in KINDS.values()}
    for e in ds["entities"]:
        grouped[KINDS[e["kind"]]].append(e)
    for name,rows in sorted(grouped.items()):
        assert rows, name+" would be a placeholder"
        data = {**metadata,"entries":rows}
        write(root/"data"/(name+".yaml"),yaml.safe_dump(data,allow_unicode=True,sort_keys=False,width=100))
    write(root/"data"/"relationships.yaml",yaml.safe_dump({**metadata,"relationships":ds["relationships"]},
                                                           allow_unicode=True,sort_keys=False,width=100))
    write(root/"exports"/"catalog.json",json_dump(ds))
    write(root/"exports"/"knowledge-graph.jsonld",json_dump(graph(ds)))
    write(root/"exports"/"manifest.json",json_dump({**metadata,"sources":ds["sources"]}))
    print(f"{len(ds['entities'])} entities, {len(ds['relationships'])} scoped relationships, {len(grouped)+1} populated YAML files.")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source-dir",type=Path,help="Read the ten matching canonically generated JSON inputs locally.")
    p.add_argument("--output",type=Path,default=ROOT)
    args=p.parse_args()
    snap,m=load_snapshots(args.source_dir)
    export(make(snap,m),args.output)

if __name__ == "__main__":
    main()
