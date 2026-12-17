# When does Relentless Mark pass Opening Smash?

[Read the player guide](https://auto-battle-codex.beautifulend535.chatgpt.site/mechanics/damage-boons) · [Observations](mark-observations.json) · [Results](boon-results.json) · [Python model](../simulations/boon_comparison.py)

With one normal hit worth 100 and every strike landing, Opening Smash leads 740 to 700 after five hits. Relentless Mark leads 900 to 840 after six. This comparison assumes each strike advances both counters once. A shorter fight can end before Mark takes the lead.

## What the logs test

The two historical same-target sequences contain 15 normal hits. In the Orc Chieftain series the first recorded normal hit follows a critical hit. Count that crit as one prior hit and exclude its damage. Treat the first recorded Goblin King value as the opener. We have no matched Opening Smash sequence for those fights. The current Codex targets iOS v1.0.75. The precise build of each historical fight was not recorded here.

For each enemy, fit one base B to the first three normal values by least squares, B = Σ(xᵢDᵢ) / Σ(xᵢ²). Compare fixed increments with compounding. At j prior landed hits the factors are x = 1 + 0.2j and x = 1.2ʲ, respectively. All observations are below the Mark cap. Keep the base fixed when scoring the remaining hits.

| Enemy | Later hits | Fixed base | Mean absolute error, fixed increment | Mean absolute error, compounding |
| --- | ---: | ---: | ---: | ---: |
| Goblin King | 5 | 654.18 | 0.64 | 351.97 |
| Orc Chieftain | 4 | 281.21 | 0.46 | 157.98 |

All nine later fixed-increment predictions are within one point of the logs. This is a retrospective test. The series were already known when choosing the candidate models. They support a fixed increment in these fights. They cannot establish the exact rounding rule, the cap, target-switch behavior or the rule for every enemy.

## What the model predicts

In units of one ordinary hit, sum 1 + 0.2 min(j, 20) over prior hit counts j from 0 through k − 1. For k ≤ 21, Mark gives k + 0.1k(k − 1). Each hit after that adds 5. The +400% cap is from the [Mark card](https://auto-battle-codex.beautifulend535.chatgpt.site/entries/boon/relentless-mark).

The [Opening Smash card](https://auto-battle-codex.beautifulend535.chatgpt.site/entries/boon/opening-smash) gives a 4× opener, three 0.8× attacks and then ordinary damage. With four or more successful slots, its total is k + 2.4. At five hits, Mark has added 2.0. At six hits it has added 3.0.

For n independent attempts at hit probability p with no stack loss on misses, K follows a binomial distribution. Average Mark over all K. For n ≤ 21 the result simplifies to np + 0.1n(n − 1)p². If Smash counts attempts, multiply its total for n slots by p. If it counts landed hits, average over K. For two-strike actions that share the same multiplier and spend one slot even on a miss, compare complete actions only.

### First number of attempted strikes where Mark is strictly ahead

| Hit chance | Smash spends on attempt | Smash spends on hit | Both strikes share one action |
| --- | ---: | ---: | ---: |
| 50% | 8 | 11 | 12 |
| 75% | 7 | 8 | 10 |
| 90% | 6 | 6 | 8 |
| 95% | 6 | 6 | 8 |
| 100% scenario | 6 | 6 | 8 |

The final column counts strikes. Ten attempts are five full two-strike actions. The 100% row is a controlled all-hit scenario. Ordinary accuracy has its own cap. Each scenario assumes one target survives, identical base damage, and no crits, secondary effects, caps on final damage, healing, defense changes or overkill. This compares expected output at a fixed horizon. It does not estimate kill probability or turns saved. The alternative Smash counters are hypotheses.

## Reproduce and extend

Run `python simulations/boon_comparison.py --check` from the repository root. Run without the flag to print the full result. The calculation uses rational arithmetic and an independent enumeration of every hit/miss pattern through eight attempts at three hit rates. The saved numbers are rounded only for presentation.

To distinguish the hypotheses, record the first two attacks with a standard dagger against a fresh durable enemy. Remove strike-two bonuses, avoid other changing effects, and keep crits separate. With two landed strikes, look for 4× then 0.8× versus 4× then 4×. If the first strike misses, check whether the next hit still gets 4×. A separate single-strike weapon test on a missed opener helps isolate the miss rule. Repeat across targets and record the game version, weapon roll and raw turn sequence.
