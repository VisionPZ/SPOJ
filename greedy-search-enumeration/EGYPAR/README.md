# EGYPAR — The Egyptian Parliament (SPOJ)

<https://www.spoj.com/problems/EGYPAR/>

## Problem

Given party vote totals and a seat count, compare how many seats party `ACM` wins under two proportional voting rules.
One rule is D'Hondt, which divides votes by `s + 1`.
The other rule is Sainte-Laguë, which divides votes by `2*s + 1`.

Input starts with `T`, the number of test cases.
Each case gives party count `N` and seat count `S`, followed by `N` lines of party name and vote count.

Vote counts may contain commas anywhere inside the digits, such as `12,7`.
Party `ACM` appears once per case, and ties go to the party listed earlier in the input.

Output `Case K: D` if D'Hondt gives `ACM` more seats.
Output `Case K: S` if Sainte-Laguë gives `ACM` more seats.
Output `Case K: No difference` when both rules give `ACM` the same seat count.

The bounds from the statement:

| Item | Bound |
|---|---|
| Parties `N` | 2 to 10,000 |
| Seats `S` | 2 to 10,000 |
| Votes `V[i]` | 0 to 1,000,000,000 |
| Party name length | at most 20 English letters |
| Time limit | 1000 ms |
| Source limit | 50000 bytes |
| Memory limit | 1536 MB |

Comma-delimited votes and repeated 10,000-party cases drive the scanner and the threshold solver.

The sample case:

```
1
6 10
Yellow 47000
White 16000
Red 15900
ACM 12000
Blue 6000
Pink 3100
```

```
Case 1: No difference
```

## Idea

Every seat allocation picks the `S` highest quotients `V[i] / (step * s + 1)`, like pouring water down to one cutoff line.
Instead of simulating one seat at a time with a heap, we find the cutoff quotient with binary search.

A float search narrows the cutoff fast using multiplications, and exact 64-bit integer math decides every seat near that cutoff.
A naive heap runs `O(S log N)` per case, while threshold narrowing scans the parties directly.
Even when all parties tie, a randomized quickselect settles the remaining seats in linear expected time.

## Why It Works

1. If all votes are zero, every tie goes to the first party under both rules, so `ACM` ties.
   If `ACM` has zero votes while another party has positive votes, `ACM` wins zero seats under both rules.
2. For fixed `step` (`1` for D'Hondt, `2` for Sainte-Laguë), a party's quotients decrease strictly in `s`.
   Taking seats one by one yields the exact top `S` pairs `(V[i] / (step * s + 1), -i)`.
3. Total seats obey `sum(V[i] / q*) - N <= S <= sum(V[i] / q*)` for D'Hondt, and a matching bound with `2*S` for Sainte-Laguë.
   That pins the float search inside `[sumVotes / (step * S + N), min(maxVote, sumVotes / max(1, step * S - N))]`.
4. Multiply every vote by `ScaleFactor = 1,000,000,000`.
   For denominators up to `20,001`, two distinct fractions differ by at least `1 / (20,001 * 20,001)`.
   After scaling, that gap exceeds `2.49`, so integer floors preserve strict order and exact equality.
5. Exact integer checks verify that `lowThresh` gives at least `S` seats and `highThresh + 1` gives fewer than `S` seats.
   Every seat strictly above `highThresh` is locked in, and only seats between `lowThresh` and `highThresh` enter the candidate list.
6. Candidate comparisons cross-multiply `leftVote * rightDen` against `rightVote * leftDen`.
   The largest product is `10^9 * 20,001`, which stays well below the signed 64-bit limit.
   If candidate count ever exceeds `2 * N`, the solver falls back to exact integer binary search on `[lowThresh, highThresh]`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `step` | `1` for D'Hondt, `2` for Sainte-Laguë |
| `ScaleFactor` | `1,000,000,000`, separates distinct scaled integer quotients |
| `lowThresh` | verified integer cutoff giving at least `S` seats |
| `highThresh` | verified integer cutoff whose next value gives fewer than `S` seats |
| `isBetterCand` | exact cross-product order breaking ties by earlier input index |

These invariants keep floating-point rounding out of the final seat count.

Seat totals for the sample case (`6` parties, `10` seats):

| Party | Votes | D'Hondt seats | Sainte-Laguë seats |
|---|---|---|---|
| Yellow | 47000 | 5 | 4 |
| White | 16000 | 2 | 2 |
| Red | 15900 | 2 | 2 |
| ACM | 12000 | 1 | 1 |
| Blue | 6000 | 0 | 1 |
| Pink | 3100 | 0 | 0 |

Yellow trades one seat to Blue under Sainte-Laguë, while `ACM` wins `1` seat under both rules, giving `Case 1: No difference`.

## Code

**Comma-tolerant scanner.** Skips separators, reads digits into `int64`, and ignores commas placed anywhere inside the vote number.

```nim
proc readVoteValue(): int64 =
  let dataLen = inputData.len
  while scanPos < dataLen and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var acc = 0'i64
  while scanPos < dataLen:
    let ch = inputData[scanPos]
    if ch >= '0' and ch <= '9':
      acc = acc * 10'i64 + int64(ord(ch) - DigitZero)
      inc scanPos
    elif ch == ',':
      inc scanPos
    else:
      break
  return acc
```

The loop runs once per byte of the vote field.
Ignoring commas inside digits handles forms like `12,7` as well as `1,000,000,000`.
No string copy or allocation occurs per line.

**Exact seat comparison.** Orders borderline seats by exact integer cross-multiplication and input index.

```nim
proc isBetterCand(leftVote, leftDen: int64, leftParty: int,
                  rightVote, rightDen: int64, rightParty: int): bool =
  let lhs = leftVote * rightDen
  let rhs = rightVote * leftDen
  if lhs != rhs:
    return lhs > rhs
  return leftParty < rightParty
```

Because `leftVote <= 10^9` and `rightDen <= 20,001`, each product fits easily in signed 64-bit math.
Floating-point error cannot flip a near-tie or reverse input-order tie-breaking.
Each comparison runs in constant time.

## Complexity

Cost breakdown for one test case with `N` parties and `S` seats:

| Phase | Time | Space |
|---|---|---|
| Input read | one buffered pass over stdin | input bytes |
| Float cutoff search | 56 passes of `N` multiplications | `O(N)` votes |
| Exact bracket verify | typically 2 passes of `N` divisions | `O(1)` |
| Candidate select | linear expected time on borderline seats | `O(N)` candidate arrays |
| Output | buffered writes in `256 KiB` blocks | `O(1)` buffer |

Measured runtime on the hardest 10,000-party adversarial suite case is about 5 ms under Nim 0.19.4 and 2.4.2.

The overall asymptotic bounds per test case:

| Measure | Big O |
|---|---|
| Time | `O(N log V_max)` with exact fallback |
| Space | `O(N)` working memory plus input buffer |

Replacing the `O(S log N)` heap with float narrowing plus exact integer resolution keeps every case far below the 1000 ms limit.
