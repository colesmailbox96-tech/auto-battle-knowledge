# Auto-Battle Codex structured knowledge

Unofficial knowledge snapshots for **Auto-Battle Got Me Killed!**, iOS v1.0.75. The [Auto-Battle Codex](https://auto-battle-codex.beautifulend535.chatgpt.site/) is canonical. Its [mechanics guides](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/), [Bestiary](https://auto-battle-codex.beautifulend535.chatgpt.site/bestiary-reference), [entry catalog](https://auto-battle-codex.beautifulend535.chatgpt.site/entries/), and [Build Calculator](https://auto-battle-codex.beautifulend535.chatgpt.site/#calculator) complement these machine-readable files.

- [Canonical data hub](https://auto-battle-codex.beautifulend535.chatgpt.site/knowledge/)
- [JSON catalog](exports/catalog.json) · [JSON-LD knowledge graph](exports/knowledge-graph.jsonld) · [Source manifest](exports/manifest.json)
- [Weapons](data/weapons.yaml) · [Armor](data/armor.yaml) · [Rings](data/rings.yaml) · [Boons](data/boons.yaml) · [Traits](data/traits.yaml)
- [Monsters](data/monsters.yaml) · [Bosses](data/bosses.yaml) · [Stages](data/stages.yaml) · [Mechanics](data/mechanics.yaml)
- [Formulas](data/formulas.yaml) · [Relationships](data/relationships.yaml) · [Synergies](data/synergies.yaml) · [Builds](data/builds.yaml) · [Terminology](data/terminology.yaml)
- [Methodology](METHODOLOGY.md) · [Discovery benchmark](research/README.md) · [Changelog](CHANGELOG.md)

For example, T2 **Golden Hunger** is connected to Luck, dagger strikes and an experimentally supported long-combat pairing with Emperor Armor. The +100% Final Damage at 200 Luck is a derived T2 fact, not a +100% increase in raw Weapon ATK. Follow each evidence link for the exact roll and scope.

## Run locally

```sh
python -m pip install -r requirements.txt
python validation/check.py
python simulations/combat.py
```

Use `python validation/check.py --check-live` to detect drift against the live Codex. Use `python validation/sync.py` to regenerate from the public website, or `--source-dir PATH` for a coherent offline snapshot of the four source JSON files. The repository doesn't maintain a competing copy of the research.
