#!/usr/bin/env python3
"""Validate public evidence, relation closure, publication privacy, and formulas."""
import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

import jsonschema
import yaml

from sync import ROOT, KINDS, EVIDENCE, load_snapshots, make, safe_cite
sys.path.insert(0,str(ROOT/"simulations"))
import combat
import boon_comparison

def run():
    p=argparse.ArgumentParser()
    p.add_argument("--check-live",action="store_true",help="Also compare to current live canonical snapshots.")
    p.add_argument("--source-dir",type=Path,help="Also compare to an exact local source snapshot.")
    args=p.parse_args()
    data=json.loads((ROOT/"exports/catalog.json").read_text())
    schema=json.loads((ROOT/"schemas/catalog.schema.json").read_text())
    v=jsonschema.Draft202012Validator(schema,format_checker=jsonschema.FormatChecker())
    errors=list(v.iter_errors(data))
    assert not errors, "\n".join(f"{list(e.path)}: {e.message}" for e in errors[:8])
    ents=data["entities"]; ids={e["id"] for e in ents}; edges=data["relationships"]
    assert len(ids)==len(ents)
    assert len({x["id"] for x in edges})==len(edges)
    assert all(e["subject"] in ids and e["object"] in ids and e["subject"]!=e["object"] for e in edges)
    for e in ents:
        assert set(e["related_entity_ids"])<=ids and e["id"] not in e["related_entity_ids"]
        assert safe_cite(e["canonical_url"]), e["canonical_url"]
        assert e["game_version"]==data["game_version"] and e["last_verified"]==data["last_verified"]
        if e["kind"] in ("weapon","armor","ring","boon","curse","trait"):
            assert "icon" not in e and e["variants"], e["id"]
            for variant in e["variants"]:
                assert "effect" not in variant and safe_cite(variant["canonical_url"])
        if e["kind"] in ("monster","boss","summon"):
            for loc in e["locations"]:
                assert loc["stage"] in ids and loc["evidence"]["classification"] in EVIDENCE|{None}
            for f in e["facts"]:
                assert f["evidence"]["classification"] in EVIDENCE|{None}
    for edge in edges:
        assert safe_cite(edge["evidence"]["citation_url"]), edge
    for name in set(KINDS.values()):
        y=yaml.safe_load((ROOT/"data"/(name+".yaml")).read_text())
        assert y["entries"]==[e for e in ents if KINDS[e["kind"]]==name],name
    y=yaml.safe_load((ROOT/"data/relationships.yaml").read_text())
    assert y["relationships"]==edges
    g=json.loads((ROOT/"exports/knowledge-graph.jsonld").read_text())["@graph"]
    assert len(g)==1+len(ents)+len(edges)
    uris={n["@id"] for n in g}
    assert len(uris)==len(g) and all(n["subject"] in uris and n["object"] in uris for n in g if "subject" in n)
    assert all(node["canonical_url"]==e["canonical_url"] for node,e in zip(g[1:],ents))
    assert not any(e.get("evidence",{}).get("classification")=="developer_documented" and e["kind"]=="formula" and e["id"]=="formula/crit-chain" for e in ents)
    # Numeric oracle: every documented model fixture is independently executable.
    models=(
      (combat.expected_strike(.75,.2,100,1.5),82.5),
      (combat.crit_chain(.75,1)["attempts"],16/7),
      (combat.crit_chain(.75,1)["hits"],12/7),
      (combat.crit_chain(.75,1,max_extras=2)["attempts"],1.87890625),
      (combat.helper_broken_luck_atk(116,116),594),
      (combat.helper_dagger_atk(62,49,102),126),
      (combat.greed_eater(200,2),2),
      (combat.greed_eater(210,2),2),
      (combat.stat_reset(100,3),6000),
      (combat.vital_breath_break_even(500),200),
      (combat.chance_of_evade(.60,3),.936),
    )
    for a,b in models: assert math.isclose(a,b,abs_tol=1e-10),(a,b)
    sim=combat.simulated_chain(.75,1)
    assert abs(sim["attempts"]-16/7)<.018 and abs(sim["hits"]-12/7)<.018,sim
    secret=re.compile(r"libfile_|chatgpt\.com/library|/workspace/scratch/|/agent_notes/|sandbox:|"
                      r"github_pat_|ghp_[A-Za-z0-9]{12,}|BEGIN (?:[A-Z]+ )?PRIVATE KEY|"
                      r"[a-z0-9._+%-]+@(?:gmail|icloud|hotmail|outlook)\.com",re.I)
    for folder in ("exports","data","research"):
        for file in (ROOT/folder).rglob("*"):
            if file.is_file():
                assert file.suffix in (".json",".jsonld",".yaml",".md",".csv") or file.relative_to(ROOT).as_posix() in {"exports/player-guide/verify.py", "exports/build-guides/verify.py"},file
                assert not secret.search(file.read_text()),file
    manifest=json.loads((ROOT/"exports/manifest.json").read_text())
    assert manifest["sources"]==data["sources"]
    final=json.loads((ROOT/"exports/codex-manifest.json").read_bytes())
    for name,info in final["files"].items():
        source=(ROOT/info["mirror"]).resolve()
        assert source.is_relative_to(ROOT/"exports"), name
        raw=source.read_bytes()
        assert len(raw)==info["bytes"] and hashlib.sha256(raw).hexdigest()==info["sha256"],name
        if args.source_dir:
            assert (args.source_dir/name).read_bytes()==raw,name
    assert len(final["files"])==17
    if args.source_dir or args.check_live:
        snapshots, addresses=load_snapshots(args.source_dir)
        assert make(snapshots,addresses)==data,"canonical data changed; regenerate this release before publishing"
    study=boon_comparison.report()
    assert json.loads((ROOT/"research/boon-results.json").read_text())==study
    for entry in study["fits"].values():
        assert entry["fixed_increment"]["max_abs_error"] < 1
        assert entry["compounding"]["mean_abs_error"] > 100
    by_id={e["id"]:e for e in ents}
    scenario=next(x for x in study["first_attempt_count_with_mark_strictly_ahead"] if x["hit_probability"]==0.75)
    assert [scenario[k] for k in ("smash_attempts","smash_landed","smash_paired_actions")]==[7,8,10]
    model_values={
        "relentless-mark-total":boon_comparison.mark_total(6)*100,
        "opening-smash-total":boon_comparison.opening_total(6)*100,
        "relentless-mark-expectation":boon_comparison.outcomes(6,boon_comparison.F(3,4))["mark"]*100
    }
    for key,value in model_values.items():
        assert by_id["formula/"+key]["example"]["expected"]==value
    for gid in ("best-dagger","critical-damage","beginner-stats","damage-boons"):
        doc=by_id["mechanic/"+gid]
        assert doc["category"]=="Strategy" and doc["canonical_url"].endswith("/mechanics/"+gid)
    guide_urls={e["canonical_url"] for e in ents if e["kind"]=="mechanic"}
    item_urls={e["canonical_url"] for e in ents if e["kind"]=="boon"}
    rubric=json.loads((ROOT/"research/question-rubric.json").read_text())["questions"]
    assert len(rubric)==10 and all(q["reference"] in guide_urls|item_urls for q in rubric)
    counts=Counter(e["kind"] for e in ents)
    print(json.dumps({"entities":len(ents),"relationships":len(edges),"entity_counts":counts,"monte_carlo":sim,"model_fixtures":len(models)+len(model_values),"historical_fights":len(study["fits"])},indent=2))

if __name__=="__main__":
    run()
