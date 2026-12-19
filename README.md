# Auto-Battle Codex structured knowledge

Unofficial knowledge snapshots for **Auto-Battle Got Me Killed!**, iOS v1.0.75. The [Auto-Battle Codex](https://auto-battle-codex.beautifulend535.chatgpt.site/) is canonical. Its [mechanics guides](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/), [Bestiary](https://auto-battle-codex.beautifulend535.chatgpt.site/bestiary-reference), [entry catalog](https://auto-battle-codex.beautifulend535.chatgpt.site/entries/), and [Build Lab](https://auto-battle-codex.beautifulend535.chatgpt.site/build-lab/) complement these machine-readable files.

## Final edition · 18 December 2026

Download the [complete data ZIP](https://auto-battle-codex.beautifulend535.chatgpt.site/downloads/auto-battle-codex-1.0.75.zip) or use the [manifest](exports/codex-manifest.json) to locate all 17 files and check their bytes against this repository. The game baseline is iOS 1.0.75. Each component keeps its own version.

- [41 stage plans](exports/player-guide/campaign.json) and [11 builds](exports/build-guides/build-guides.json) cover all six campaign bosses.
- [Equipment](exports/player-guide/equipment-tiers.json) lists 205 variants across 203 names and 2,050 tier rows. Iron Armor and Silver Plate each occur in two rarities. The [card catalog](exports/sources/catalog.json) keeps recorded rolls separate.
- [282 boons and 41 curses](exports/player-guide/boons-index.json) include effect text and Explorer slot eligibility. The [trait index](exports/traits-reference.json) includes 64 tree records and a separate Polar Edge card. Four named traits lack confirmed effects.
- [47 enemy templates](exports/player-guide/bestiary-templates.json) give base stats. [Encounter records](exports/sources/bestiary.json) cover particular sightings, including Vampire Lord’s bats. [Progression](exports/progression-reference.json) describes the scaling inputs.

The graph contains 769 entities and 570 relationships. Its stage category also contains zone and mode records. The build category includes five archetypes alongside the eleven individual guides.

## Strategy guides

- [Choose a dagger for the encounter](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/best-dagger)
- [Calculate critical damage](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/critical-damage)
- [Allocate beginner stats](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/beginner-stats)
- [Compare damage boons](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/damage-boons)

## Earlier combat research

[Relentless Mark versus Opening Smash](research/boon-comparison.md) compares two archived fights and three possible ways of counting strikes. A fixed increment per landed hit fit both traces within one point on all nine later hits. The comparison between boons remains conditional on how Opening Smash counts attacks.

## Download the data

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
python exports/player-guide/verify.py
python exports/build-guides/verify.py
python simulations/combat.py
python simulations/boon_comparison.py --check
```

Use `python validation/check.py --check-live` to detect drift against the live Codex. Use `python validation/sync.py` to regenerate from the public website, or `--source-dir PATH` for a coherent offline snapshot of the ten graph inputs. The extracted ZIP can also be passed to `python validation/check.py --source-dir PATH` to check every release file against this mirror.

[Advanced reference JSON](exports/advanced-reference.json) mirrors the [Codex release](https://auto-battle-codex.beautifulend535.chatgpt.site/advanced-reference.json): boss configuration, Boss Run cards and rewards, named Trait records, Special Potions, and base monster rewards and behavior. Configuration values are not final encounter outcomes.

## Official game links

- [Developer website (kgameboys)](https://kgameboys.com/)
- [App Store](https://apps.apple.com/us/app/auto-battle-got-me-killed/id6786484095)
- [Google Play](https://play.google.com/store/apps/details?id=com.kgameboys.abgmk)
