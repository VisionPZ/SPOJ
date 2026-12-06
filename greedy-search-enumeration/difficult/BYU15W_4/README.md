# BYU15W_4 — Game Calculator (SPOJ)

<https://www.spoj.com/problems/BYU15W_4/>

## Problem

Two armies A and B fight in turns where each unit independently scores a hit with probability `H`. Each turn removes from each army the hits scored by the opposing army until at least one side has zero or fewer units left. Compute the probabilities that A wins, B wins, or both sides fall together in a draw.

Input starts with `T`, followed by `T` test cases of two lines: the decimal hit chance `H` and the two integer army sizes `A` and `B`. Print three probabilities per case, each rounded to five decimal places.

Constraints and limits for the task:

| item | bound |
|---|---|
| test cases | T positive integer |
| hit probability H | 0 < H ≤ 1 |
| army sizes A, B | 1 to 1000000 |
| output precision | 5 decimal places |
| judge limit | 1000 ms, 1536 MB |

Large army sizes prevent running exact per-unit dynamic programming directly up to one million.

Sample input and output:

```
2
0.3
2 1
0.854
8 8
```

```
0.86839 0.09213 0.03948
0.38532 0.38532 0.22936
```

The second sample case shows a symmetric starting point with a large draw chance.

## Idea

Solve small battles with exact two-dimensional dynamic programming up to `dpCutoff = 128`, and handle high-lethality battles that drop into `[0, dpCutoff]` in one turn via an exact single-turn Binomial transition. For truly massive battles that need multiple turns before reaching `dpCutoff`, track the scaled army gap on a martingale grid together with the exact variance and covariance of `(S, D)`, then hand off to the exact endgame table using 7-point Gauss-Hermite quadrature and 3-point quadratic interpolation.

Splitting into exact DP, exact one-turn Binomial handoff, and covariance-aware martingale propagation keeps every regime accurate to five decimal places while staying fast.

## Why It Works

1. If `H = 1`, every unit hits on turn one, so the larger army wins and equal armies draw.
2. When `A` and `B` are at most `dpCutoff`, conditioning out the mutual-miss `(0, 0)` turn divides each state transition by `1 - P(0, 0)`. States far from the diagonal (`|a - b| > 9σ + 12`) are already certain wins and skip the inner loop.
3. When `max(A, B) > dpCutoff` but `E[A'] + 8σ(A') ≤ dpCutoff` and `E[B'] + 8σ(B') ≤ dpCutoff`, one exact Binomial turn projects `(A, B)` directly onto the exact DP table, avoiding Gaussian error in Poisson-like high-`H` regimes.
4. For larger multi-turn battles, let `S = A + B` and `D = A - B`. In one turn, `E[S]` scales by `1 - H`, `E[D]` scales by `1 + H`, and `Cov(S', D') = (1 - H²) Cov(S, D) - H(1 - H) E[D]`.
5. Therefore `Z = D / (1 + H)^t` is a zero-drift martingale whose increment variance is `H(1 - H) S / (1 + H)^(2t)`.
6. At handoff, conditioning `S | D` via `Cov(S, D) / Var(D)`, integrating `S` with 7-point Gauss-Hermite quadrature, and interpolating the DP table with 3-point quadratic Lagrange weights removes bilinear curvature bias.

Formula terms and variables in the program:

| term | meaning |
|---|---|
| `dpCutoff` | exact dynamic programming boundary set to `128` |
| `gridPoints` | number of bins on the martingale grid (`601`) |
| `sumS`, `muD` | expected remaining total units `A + B` and gap `A - B` |
| `varS`, `varD`, `covSD` | variances and covariance of `(S, D)` |
| `ghNodes`, `ghWeights` | 7-point Gauss-Hermite quadrature nodes and weights |

Worked trace for the first sample `H = 0.3`, `A = 2`, `B = 1` using exact dynamic programming:

| state `(a, b)` | `P(A wins)` | `P(B wins)` | `P(draw)` |
|---|---|---|---|
| `(1, 1)` | 0.41176 | 0.41176 | 0.17647 |
| `(2, 1)` | 0.86839 | 0.09213 | 0.03948 |

At `(2, 1)`, army A deals 0, 1, or 2 hits with probabilities 0.49, 0.42, and 0.09, immediately resolving 51% of games in turn one.

## Code

**Exact banded endgame.** Computing each side's next-size distribution and skipping negligible tails keeps exact DP fast up to `128 × 128`.

```nim
      let stayProb = rows[armyA][0] * rows[armyB][0]
      let scale = 1.0 / (1.0 - stayProb)
      var totalA = 0.0
      var totalB = 0.0
      var totalD = 0.0
      for na in naMin .. naMax:
        let pa = nextProbA[na]
        if pa < 1e-16:
          continue
        let rowOffset = na * stride
        for nb in nbMin .. nbMax:
          if na == armyA and nb == armyB:
            continue
          let p = pa * nextProbB[nb]
          let idx = rowOffset + nb
          totalA += p * table.winA[idx]
          totalB += p * table.winB[idx]
          totalD += p * table.draw[idx]
      table.winA[outIdx] = totalA * scale
      table.winB[outIdx] = totalB * scale
      table.draw[outIdx] = totalD * scale
```

Skipping `(na == armyA and nb == armyB)` removes the mutual-miss self-loop cleanly before rescaling by `1 / (1 - stayProb)`.

**One-turn exact Binomial handoff.** High-`H` battles that drop into `[0, dpCutoff]` in one turn use the exact Binomial PMF around the mode.

```nim
  let muA1 = float64(armyA) - float64(armyB) * hitProb
  let sdA1 = sqrt(float64(armyB) * hitProb * (1.0 - hitProb))
  let muB1 = float64(armyB) - float64(armyA) * hitProb
  let sdB1 = sqrt(float64(armyA) * hitProb * (1.0 - hitProb))
  if muA1 + 8.0 * sdA1 <= float64(dpCutoff) and muB1 + 8.0 * sdB1 <= float64(dpCutoff):
    var maxA = int(ceil(muA1 + 8.0 * sdA1))
    var maxB = int(ceil(muB1 + 8.0 * sdB1))
    if maxA < 0: maxA = 0
    if maxB < 0: maxB = 0
    if maxA > dpCutoff: maxA = dpCutoff
    if maxB > dpCutoff: maxB = dpCutoff
    let distA = buildNextArmyDist(armyA, armyB, hitProb, maxA)
    let distB = buildNextArmyDist(armyB, armyA, hitProb, maxB)
    let table = buildExactDp(hitProb, maxA, maxB)
```

This handles even million-unit near-1 hit-probability battles (where remaining counts follow Poisson distributions) with full precision.

**Macro-stepped martingale propagation.** Tiny hit probabilities collapse many turns into one geometric-series update for `varZStep`, `varS`, `varD`, and `covSD`.

```nim
    var varZStep = 0.0
    if macroTurns == 1:
      scale *= growth
      varZStep = hitProb * decay * sumS / (scale * scale)
      covSD = (decay * growth) * covSD - hitProb * decay * muD
      varS = decay * decay * varS + hitProb * decay * sumS
      varD = growth * growth * varD + hitProb * decay * sumS
      sumS *= decay
      muD *= growth
    else:
      let decPow = pow(decay, float64(macroTurns))
      let groPow = pow(growth, float64(macroTurns))
      let ratioPow = pow(ratioZ, float64(macroTurns))
      let geoZ = (1.0 - ratioPow) / (1.0 - ratioZ)
      varZStep = hitProb * decay * sumS / (scale * scale * growth * growth) * geoZ
      let geoS = (1.0 - decPow) / hitProb
      covSD = (decPow * groPow) * covSD - hitProb * decay * muD * (groPow / growth) * geoS
      varS = decPow * decPow * varS + hitProb * decay * sumS * (decPow / decay) * geoS
      scale *= groPow
      varD = groPow * groPow * varD + scale * scale * varZStep
      sumS *= decPow
      muD *= groPow
```

Closed-form geometric sums `geoZ` and `geoS` compute exact multi-turn moments without an inner loop.

**Covariance-conditioned quadrature handoff.** Conditioning `S` on `D` and applying 3-point quadratic interpolation over the exact DP table preserves accuracy across the handoff boundary.

```nim
      let diffVal = (zMin + float64(idx) * stepDz) * scale
      let muSCond = sumS + slope * (diffVal - muD)
      for qIdx in 0 .. 6:
        let sumVal = muSCond + ghNodes[qIdx] * condStdS
        if sumVal <= 0.0:
          draw += mass * ghWeights[qIdx]
          continue
        let aFloat = 0.5 * (sumVal + diffVal)
        let bFloat = 0.5 * (sumVal - diffVal)
```

When `A == B`, symmetry sets both win chances to half of `1 - draw`.

## Complexity

Cost per test case across the execution regimes:

| phase | time | space |
|---|---|---|
| exact DP (`A, B ≤ dpCutoff`) | O(M² σ²) | O(M²) |
| 1-turn Binomial handoff | O(M² σ²) | O(M²) |
| martingale grid (`max > dpCutoff`) | O(steps · G · r) | O(G) |
| quadrature handoff | O(G + M² σ²) | O(M²) |

Here `M ≤ 128`, `σ ≤ 24`, `G = 601`, and `r ≤ 30` is the Gaussian kernel radius.

| item | Big O |
|---|---|
| time per case | O(M² σ² + G · log(S / M) / min(H, 0.01)) |
| space | O(M² + G) |

Direct per-unit dynamic programming would take O(A · B · √(AB)) time and fail on million-unit inputs.
