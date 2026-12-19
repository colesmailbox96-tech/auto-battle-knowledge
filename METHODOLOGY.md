# Methodology

The public Codex is authoritative. The generator requires the catalog, Bestiary, mechanics and public relationship registry to agree on the underlying Codex revision and game version. The release manifest records each source URL and SHA-256. Release version, Codex data revision and Site deployment version are different identifiers.

| Classification | Meaning |
| --- | --- |
| developer_documented | In-game Help, named item card, or Monster Compendium. A listed effect isn't proof that every target accepts it. |
| direct_observation | Visible behavior or quantity in a scoped encounter or character panel. |
| experimental_support | Matched or controlled comparisons support the particular conclusion. |
| mathematical_inference | A deduction given explicitly stated inputs and assumptions; exact arithmetic isn't engine verification. |
| unverified_hypothesis | A conjecture or candidate test, not a game rule. |
| null | Source modality isn't specified, or the connection is documentary only. Do not read null as zero. |

The ID is stable across exports. Game name, mode, tier, enhancement, grade, phase and floor limit where a value applies. A killing hit is not generally max HP. Only matched scope comparisons support ratios; an unknown global scaling rule stays unknown. The public data includes card descriptions and effect text from the versioned Codex. Rights to the game and its text remain with their owners. Only the independent annotations and organization are covered by the project’s open data license. The repository excludes game art, raw footage, private evidence and game binaries.

Relationships are first-class statements with subject and object IDs, a predicate, public source, and evidence. `related_reference` is a navigation edge, not a claim about cause. `multiplies` can have a narrow roll-specific condition. Stat and build recommendations depend on hit rate, target, mode, roll and combat duration.

The model uses separate strike attempts and conditional crit chance. Crit Chain calculations assume independent follow-ups. The base card lists three and the upgrade lists four. The uncapped model and the two-extra example are mathematical comparisons. A seeded Monte Carlo check reproduces that model, not the game's engine. For retrieval methodology and bias controls see [the benchmark](research/README.md).

## Strike and action comparisons

[Relentless Mark and Opening Smash](research/boon-comparison.md) distinguishes historical measurements from model-dependent totals. The observations use two prior normal-hit sequences. We estimate each base on its first three normal hits and report errors on the remainder. Earlier inspection influenced model selection, so this is a retrospective comparison. The current game's exact Opening Smash counter is unresolved. The three alternative counters are evaluated separately. A relationship marked `observed_in` between a boon and an enemy describes the recorded fight only.

Multiple definitions can cite one article. A navigation link targets the guide or item page itself. Formula and build relationships identify the underlying analytical claims separately.
