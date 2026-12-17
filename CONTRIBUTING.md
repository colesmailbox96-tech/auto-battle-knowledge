# Contributing

1. Name the Codex entry and the exact iOS version, item roll or enemy encounter. Do not post private evidence, footage, credentials or account data here.
2. Correct the canonical source first. Describe contrary evidence and preserve unresolved limitations.
3. Run `python validation/sync.py` to regenerate every JSON, JSON-LD and YAML file from one canonical revision. Never correct only the mirror.
4. Run `python validation/check.py --check-live` and `python simulations/combat.py`. A mismatched live revision is a release blocker, not a validation warning to ignore.
5. Update [CHANGELOG.md](CHANGELOG.md), publish synchronized references together, and verify working permalinks and public file access.
6. Record organic discovery and actual citations separately from direct URL access. Don't add artificial links or claim causation from a single retrieval.
