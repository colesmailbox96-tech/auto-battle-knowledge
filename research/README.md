# Organic discoverability benchmark

The **pre-repository baseline** used ten player questions through ChatGPT web search and three secondary Exa queries on 2026-12-17. Both used the game name but neither named this project, a Site URL, or GitHub. None of the recorded returned lists contained the Codex. The absent repository was, of course, not retrievable. This is a point-in-time sample, **not** evidence a page is not indexed anywhere.

- [Queries, timestamps, returned rank order and competing sources](discoverability-baseline.json)
- [Blind answer and factual-accuracy rubric](question-rubric.json)

Ranks are observed in the returned list, not guaranteed positions in a consumer search UI. The logs include at most ten entries from each list; repeated regional App Store pages count as separate URLs, so provider duplicate policy can affect comparisons. Main competing results were app listings, app reviews and, for Exa's Golden Hunger query, a game-specific Japanese-language wiki. Source links are not endorsements. The retrieval endpoints did not generate final answers; citation and answer-accuracy fields are null, not scores of zero.

## Repeat after publication

1. Run each same query verbatim in a fresh search session, without supplying the answer key or project location. Record provider, model/surface if exposed, UTC time, top results, target rank and direct links.
2. In a separate fresh **answer** session, ask the same question and record whether each source it retrieves actually appears among the answer's citations.
3. Evaluate wording and caveats against the [answer rubric](question-rubric.json). Keep unsupported facts separate from appropriate abstention.
4. Verify direct retrieval separately: provide an exact Codex or GitHub entry URL and check status, content and version. Do not count direct retrieval as organic discovery.
5. Compare distributions over repeated date windows; record GitHub publication date, index status if available, and major content or address changes. There is no randomized counterfactual here: timing does not prove a causal effect from YAML, GitHub or any single change.

The unrelated frontier-games YAML result inspired a testable hypothesis, not a conclusion. It does not support the underlying game questions or establish a format preference.

## Publication-day check

On December 17, 2026, after 0.1.0 went live, ten ChatGPT web queries returned 98 listings and three Exa queries returned 18. Neither project appeared in these lists. Direct URL checks through Exa did retrieve both publications. The search interface used for the ChatGPT queries could not open the direct links during this check. That does not establish a site-wide access problem.

A separate Context.dev Web Answers test in fast mode used ten independent requests before publication of the four strategy guides. Nine returned answer text. None of the nine included either publication in the returned citation list. One answer was missing. The questions had no project names or preferred domains. Keep that provider separate from ChatGPT and exclude missing answers from the scoring denominator. The benchmark measures discoverability for these questions at this point in time. Repetition, depth and the age of each publication matter.
