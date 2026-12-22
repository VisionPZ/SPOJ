# GSM — Game, Set and Match (SPOJ)

https://www.spoj.com/problems/GSM/

## Problem

Rafa wins every tennis point independently with probability `p`, whether serving or receiving.
Find his probability of winning a game, a set, and a best-of-three match.

Each input line contains one floating point number `p` with `0 <= p <= 1`.
A line containing `-1` ends the input.

For each test case, print three probabilities separated by single spaces on one line.
The values represent winning a game, a set, and a match, accurate within `10^-6`.

| Item | Value |
| --- | --- |
| Point probability `p` | Real value in `[0, 1]` |
| Sentinel | `-1` ends input |
| Required accuracy | Absolute error at most `10^-6` |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Sample input:

```
0.5
0.3
0.7
-1
```

Sample output:

```
0.50000000000 0.50000000000 0.50000000000
0.09921103448 0.00016770463 0.00000008437
0.90078896552 0.99983229537 0.99999991563
```

## Idea

Each scoring level in tennis depends only on the win probability of the level below it.
Points feed into games and tie-breaks, games and tie-breaks feed into sets, and sets feed into the match.

Every stage has a small closed-form polynomial plus one geometric series for deuce-like ties.
We compute all four formulas in constant time per test case with zero loops or recursion.

When `p > 0.5`, tennis symmetry lets us evaluate `lo = 1 - p` instead and subtract the scaled result from `1`.
Every term in the lower-half formulas is non-negative, which avoids floating-point cancellation near `0` and `1`.

## Why It Works

Let `q = 1 - p`.
A player wins a game before deuce with score `4-0`, `4-1`, or `4-2`.
Those outcomes contribute `p^4 * (1 + 4*q + 10*q^2)`.

Deuce (`3-3`) happens with probability `C(6, 3) * p^3 * q^3 = 20 * p^3 * q^3`.
From deuce, two wins end the game immediately and two losses end it against Rafa.
One win and one loss return to deuce, so the win probability from deuce is `p^2 / (p^2 + q^2)`.

A tie-break follows the same rule with target score `7` instead of `4`.
Scores `7-0` through `7-5` give `p^7 * (1 + 7*q + 28*q^2 + 84*q^3 + 210*q^4 + 462*q^5)`.
Score `6-6` occurs with probability `C(12, 6) * p^6 * q^6 = 924 * p^6 * q^6`, multiplied by `p^2 / (p^2 + q^2)`.

Let `g` be the game win probability, `h = 1 - g`, and `t` be the tie-break win probability.
A set won at `6-0` through `6-4` gives `g^6 * (1 + 6*h + 21*h^2 + 56*h^3 + 126*h^4)`.
Score `5-5` occurs with probability `C(10, 5) * g^5 * h^5 = 252 * g^5 * h^5`.

From `5-5`, Rafa wins `7-5` with probability `g^2`.
He reaches `6-6` with probability `2 * g * h` and then wins the tie-break with probability `t`.
Adding those terms gives the full set probability `s`.

The match goes to the first player to win two sets.
Rafa wins `2-0` with probability `s^2` and `2-1` with probability `2 * s^2 * (1 - s)`.
Their sum simplifies to `s^2 * (3 - 2*s)`.

| Stage | Deuce or tie-break state | Closed-form factor |
| --- | --- | --- |
| Game | `3-3` (`40-40`) | `20 * p^3 * q^3 * p^2 / (p^2 + q^2)` |
| Tie-break | `6-6` | `924 * p^6 * q^6 * p^2 / (p^2 + q^2)` |
| Set | `5-5` | `252 * g^5 * h^5 * (g^2 + 2*g*h*t)` |
| Match | `1-1` | `s^2 * (3 - 2*s)` |

Formatting rounds to `11` decimal places with round-half-to-even integer arithmetic on `ScaleInt = 100_000_000_000`.
Subtracting the rounded lower-half integer from `ScaleInt` preserves exact symmetry around `0.5`.

## Code

Game and tie-break probability formulas:

```nim
proc computeGameProb(p, q: float64): float64 {.inline.} =
  let p2 = p * p
  let q2 = q * q
  let p4 = p2 * p2
  let direct = p4 * (1.0 + q * (4.0 + 10.0 * q))
  let deuce = 20.0 * (p4 * p) * (q2 * q) / (p2 + q2)
  direct + deuce

proc computeTieBreakProb(p, q: float64): float64 {.inline.} =
  let p2 = p * p
  let q2 = q * q
  let p4 = p2 * p2
  let p6 = p4 * p2
  let p7 = p6 * p
  let q4 = q2 * q2
  let q6 = q4 * q2
  let poly = 1.0 + q * (7.0 + q * (28.0 + q * (84.0 + q * (210.0 + 462.0 * q))))
  let deuce = 924.0 * p6 * q6 * p2 / (p2 + q2)
  p7 * poly + deuce
```

Set and match probability formulas:

```nim
proc computeSetProb(g, h, t: float64): float64 {.inline.} =
  let g2 = g * g
  let g5 = g2 * g2 * g
  let g6 = g5 * g
  let h2 = h * h
  let h4 = h2 * h2
  let h5 = h4 * h
  let poly = 1.0 + h * (6.0 + h * (21.0 + h * (56.0 + 126.0 * h)))
  let fromFiveAll = 252.0 * g5 * h5 * (g2 + 2.0 * g * h * t)
  g6 * poly + fromFiveAll

proc computeMatchProb(s: float64): float64 {.inline.} =
  s * s * (3.0 - 2.0 * s)
```

Symmetric evaluation and fixed-point rounding inside `solve`:

```nim
    let flip = prob > 0.5
    let lo = if flip: 1.0 - prob else: prob
    let hi = 1.0 - lo
    let gameLo = computeGameProb(lo, hi)
    let tieLo = computeTieBreakProb(lo, hi)
    let setLo = computeSetProb(gameLo, 1.0 - gameLo, tieLo)
    let matchLo = computeMatchProb(setLo)
    var gameScaled = roundScaled(gameLo)
    var setScaled = roundScaled(setLo)
    var matchScaled = roundScaled(matchLo)
    if flip:
      gameScaled = ScaleInt - gameScaled
      setScaled = ScaleInt - setScaled
      matchScaled = ScaleInt - matchScaled
```

## Complexity

Let `T` be the number of test cases in the input and `L` be the total input length in bytes.

- Time per test case: `O(1)` floating-point and integer arithmetic operations.
- Total time: `O(L + T)` across buffered input parsing, evaluation, and buffered output.
- Extra space: `O(1)` using fixed `262144`-byte input and output buffers.
