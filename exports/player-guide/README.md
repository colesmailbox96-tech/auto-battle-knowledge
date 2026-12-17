# Codex campaign and gear supplement 0.3.0

The [Auto-Battle Codex](https://auto-battle-codex.beautifulend535.chatgpt.site/) remains the canonical player reference. These files mirror its published JSON for the [stage and boss guides](https://auto-battle-codex.beautifulend535.chatgpt.site/stages/), [equipment tiers](https://auto-battle-codex.beautifulend535.chatgpt.site/equipment-tiers/), [bestiary](https://auto-battle-codex.beautifulend535.chatgpt.site/bestiary-reference) and [boon and curse index](https://auto-battle-codex.beautifulend535.chatgpt.site/boons-and-curses/).

- `campaign.json`: 41 stages, six boss guides, routes, modifier labels and scoped scaling inputs.
- `equipment-tiers.json`: 205 listed gear IDs and T1–T10 base/roll tables. The Codex keeps exact observed cards and advanced enhancement entries separately.
- `bestiary-templates.json`: 47 templates, with observed/roster locations kept separate from eligibility and base values.
- `boons-index.json`: names, rarity, resonance and stack metadata; absent descriptions and translations are not invented.
- `player-guide-manifest.json`: SHA-256 checksums for the four distinct mirrored sources.

Run `python -B exports/player-guide/verify.py` from the repository root. Add `--site` to compare each file against the canonical public copy. Update the Codex and regenerate these files in the same release. The earlier `exports/catalog.json` and linked knowledge graph remain the 0.2 series rather than silently representing the supplement.

The files contain transformed game-reference facts and independently written strategy, not game assets or private evidence. This is an unofficial player resource; game IP remains with its owners.
