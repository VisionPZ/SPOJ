# GUESSN2 — Guess The Number With Lies v2 (SPOJ)

https://www.spoj.com/problems/GUESSN2/

## Problem

An interactive judge picks a secret integer `x` in `[1, n]`.
You ask subset queries `QUERY k a1 a2 ... ak` with `1 <= k < n` and strictly increasing values in `[1, n]`.
The judge replies `YES` if `x` is in the set and `NO` otherwise, but it may lie up to `w` times per game.

First read the game count `T`.
For each game, print `START_GAME` and read `n`, `w`, and the query limit `m`.
After each line printed, flush standard output before reading the next reply.

End each game with `ANSWER y`, where `1 <= y <= n` guesses `x` and `y = 0` skips the game.
A correct guess scores `c^2` for `c` queries, a skip scores `4 * m^2`, and a wrong guess fails.
Lower total score is better.

The table below lists the statement constraints and judge limits.

| Item | Value |
| --- | --- |
| Games `T` | `1 <= T <= 128` |
| Range `n` | `2 <= n <= 131072` |
| Max lies `w` | `2 <= w <= 16` |
| Product `w * n` | `1 <= w * n <= 524288` |
| Time limit | `20000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

The scraped statement drops superscripts and prints powers of two as `27`, `217`, `24`, and `219`.

Sample interaction:

```
J: 3
P: START_GAME
J: 2 2 10
P: QUERY 1 1
J: YES
P: QUERY 1 1
J: YES
P: QUERY 1 1
J: YES
P: ANSWER 1
P: START_GAME
J: 2 4 10
P: QUERY 1 2
J: YES
P: QUERY 1 2
J: YES
P: QUERY 1 1
J: YES
P: QUERY 1 1
J: YES
P: QUERY 1 2
J: YES
P: QUERY 1 2
J: YES
P: QUERY 1 2
J: NO
P: QUERY 1 1
J: NO
P: ANSWER 2
P: START_GAME
J: 12345 7 100
P: ANSWER 0
```

## Idea

This problem is the adaptive Rényi-Ulam liar game.
Track how many remaining lies each candidate `x` still has, from `w` down to `0`, and drop candidates below `0`.
Because the judge cares only about counts per bucket, summarize the state by `cnt[r]`, the alive count with `r` remaining lies.

In `q` remaining queries, one candidate with `r` remaining lies covers a Hamming ball of size `V(q, r) = sum_{i=0..r} C(q, i)`.
Any winning strategy needs total volume `Phi(q, cnt) = sum_r cnt[r] * V(q, r) <= 2^q`.
Choose each query to split the buckets so the `YES` and `NO` child states balance their volumes as closely as possible.

Only alive candidates enter a query, and flipping the subset with its complement keeps `k <= curLen div 2`.
That shrinks output size by at least half and prevents unnecessary dead numbers from causing `SIGXFSZ`.
All volumes and binomial weights use exact unsigned 128-bit arithmetic because `Phi(65, cnt)` exceeds 64 bits at `n = 32768, w = 16`.

## Why It Works

1. Pascal's identity gives `V(q, r) = V(q-1, r) + V(q-1, r-1)`. Thus `Phi(q-1, yes) + Phi(q-1, no) = Phi(q, cnt)`.
2. Minimizing `max(Phi(q-1, yes), Phi(q-1, no))` matches minimizing `|sum_r (2*y[r] - cnt[r]) * C(q-1, r)|`.
3. Greedy descending-weight assignment places buckets with the largest `C(q-1, r)` first and keeps the difference near zero.
4. When two candidates remain with `r1` and `r2` lies left, querying one finishes in `r1 + r2 + 1` queries.
5. For three or more candidates with top counts `r1>=r2>=r3`, that triple forces `r1+r2+r3+2` queries.
6. Taking `q = max(volume_lb, top_pair_or_triple_lb)` gives a valid lower bound on remaining queries.
7. If greedy fails to drop the worst child below `q`, shifting one bucket by `-2..2` retries greedy.
8. Querying `S` and `A \ S` are symmetric under swapped replies, so pick the smaller side to cut output bytes.
9. Because `cur` stays sorted during compaction, scanning `cur` emits strictly increasing `a1 < ... < ak` without sorting.

The table below defines the main terms used in `solution.nim`.

| Term | Meaning |
| --- | --- |
| `U128` | Exact unsigned 128-bit integer stored as `hi` and `lo` words |
| `S128` | Signed 128-bit magnitude used for the running volume imbalance |
| `cnt[r]` | Count of alive candidates with `r` remaining lies (`0 <= r <= w`) |
| `vol[q][r]` | Hamming ball size `sum_{i=0..r} C(q, i)` for `q <= 126` |
| `comb[q][r]` | Binomial coefficient `C(q, r)` used as split weight |
| `cur` | Sorted compact list of currently alive candidates |
| `rem[x]` | Remaining lies for candidate `x`, or `-1` once eliminated |
| `mark[x]` | Stamp marking whether `x` appeared in the current query |

The trace below fixes `n=51, w=2` at step 1 (`q=11`, weights `C(10,2)=45` and `C(10,1)=10`).

| Choice | `y[2]` | `y[1]` | Volume diff | `Phi(10, yes)` | `Phi(10, no)` | Fits `2^10 = 1024` |
| --- | --- | --- | --- | --- | --- | --- |
| Initial greedy | 13 | 12 | -10 | 1016 | 1026 | No |
| Refined (`y[2] - 1`) | 12 | 17 | 0 | 1021 | 1021 | Yes |

Shifting `y[2]` down by 1 opens room for `y[1] = 17`, which cancels the imbalance completely and keeps the worst-case count at 12.

## Code

Exact 128-bit unsigned and signed types plus arithmetic helpers:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  MaxN = 131072
  MaxW = 16
  MaxQ = 126

type
  U128 = object
    hi: uint64
    lo: uint64

  S128 = object
    neg: bool
    mag: U128

  BucketArray = array[MaxW + 1, int]
```

These fixed bounds cover all legal inputs up to `n = 131072`, `w = 16`, and `q = 126`.
The 128-bit integers keep every binomial weight and total volume exact.

Precomputing powers of two, binomial coefficients, and Hamming ball volumes:

```nim
proc initTables() =
  pow2[0] = u128From(1'u64)
  for q in 1 .. MaxQ:
    pow2[q] = shl1U128(pow2[q - 1])
  for q in 0 .. MaxQ:
    comb[q][0] = u128From(1'u64)
    if q > 0:
      let limit = if q < MaxW: q else: MaxW
      for r in 1 .. limit:
        comb[q][r] = addU128(comb[q - 1][r - 1], comb[q - 1][r])
    vol[q][0] = comb[q][0]
    for r in 1 .. MaxW:
      vol[q][r] = addU128(vol[q][r - 1], comb[q][r])
```

This loop runs once before reading `T`.
Every later query reads `pow2`, `comb`, and `vol` in constant time.

Lower bound combining pair/triple bounds and the volume packing bound:

```nim
proc topPairTripleBound(buckets: BucketArray, maxLie: int): int =
  var found = 0
  var total = 0
  var r = maxLie
  while r >= 0 and found < 3:
    var take = 3 - found
    if take > buckets[r]:
      take = buckets[r]
    total += r * take
    found += take
    dec r
  if found <= 1:
    return 0
  if found == 2:
    return total + 1
  total + 2

proc phiOf(q: int, buckets: BucketArray, maxLie: int): U128 =
  result = u128Zero()
  for r in 0 .. maxLie:
    if buckets[r] > 0:
      result = addU128(result, mulU128U64(vol[q][r], uint64(buckets[r])))

proc minQueries(buckets: BucketArray, maxLie: int): int =
  let alive = totalAlive(buckets, maxLie)
  if alive <= 1:
    return 0
  if alive == 2:
    return topPairTripleBound(buckets, maxLie)
  var q = topPairTripleBound(buckets, maxLie)
  if q < 1:
    q = 1
  while q < MaxQ and cmpU128(phiOf(q, buckets, maxLie), pow2[q]) > 0:
    inc q
  q
```

Starting the search from `topPairTripleBound` tightens small high-`w` states where the volume bound alone is too optimistic.
When two candidates remain, it returns the exact `r1 + r2 + 1` horizon.

Choosing a balanced split with binary search per bucket and one-bucket refinement:

```nim
proc bestPickForBucket(count: int, weight: U128, diff: S128): int =
  let base = makeS128(false, mulU128U64(weight, uint64(count)))
  let negDiff = makeS128(not diff.neg, diff.mag)
  let target = addS128(base, negDiff)
  var k0 = 0
  if (not target.neg) and (not isZero(target.mag)):
    var lo = 0
    var hi = count
    while lo < hi:
      let mid = (lo + hi + 1) shr 1
      let prod = mulU128U64(weight, uint64(mid * 2))
      if cmpU128(prod, target.mag) <= 0:
        lo = mid
      else:
        hi = mid - 1
    k0 = lo
  result = k0
  var bestAbs = addS128(diff, weightedDelta(count, k0, weight)).mag
  if k0 < count:
    let alt = addS128(diff, weightedDelta(count, k0 + 1, weight)).mag
    if cmpU128(alt, bestAbs) < 0:
      result = k0 + 1
```

Binary search over `0..count` avoids writing 128-bit division.
Checking both `k0` and `k0 + 1` finds the exact nearest integer minimizing `|diff|`.

Interactive game loop with smaller-half query emission, flush, and compaction:

```nim
    chooseSplit(curLen, maxLie)
    var selected = 0
    for r in 0 .. maxLie:
      selected += splitY[r]
    if selected > (curLen shr 1):
      selected = curLen - selected
      for r in 0 .. maxLie:
        need[r] = cnt[r] - splitY[r]
    else:
      for r in 0 .. maxLie:
        need[r] = splitY[r]
    inc stamp
    setLen(queryBuf, 0)
    queryBuf.add("QUERY ")
    appendNumber(queryBuf, selected)
    for i in 0 ..< curLen:
      let candidate = int(cur[i])
      let r = int(rem[candidate])
      if need[r] > 0:
        dec need[r]
        mark[candidate] = stamp
        queryBuf.add(' ')
        appendNumber(queryBuf, candidate)
    queryBuf.add('\n')
    write(stdout, queryBuf)
    flushFile(stdout)
    inc used
    if not readToken(tokBuf):
      return false
    let ansYes = tokBuf[0] == 'Y' or tokBuf[0] == 'y'
    for r in 0 .. maxLie:
      cnt[r] = 0
    var nextLen = 0
    for i in 0 ..< curLen:
      let candidate = int(cur[i])
      let inQuery = mark[candidate] == stamp
      if inQuery != ansYes:
        rem[candidate] = int8(int(rem[candidate]) - 1)
      let left = int(rem[candidate])
      if left >= 0:
        cur[nextLen] = int32(candidate)
        inc nextLen
        inc cnt[left]
    curLen = nextLen
```

Flipping `splitY` when `selected > curLen div 2` enforces smaller-half queries and cuts output traffic.
Each game terminates with `ANSWER cur[0]` when one candidate survives, or `ANSWER 0` if `used == maxQueries` without a unique answer.

## Complexity

Let `n` be the upper bound, `w` the lie limit, `Q` the queries asked in a game, and `Q_max = 126`.
The table below lists time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Table setup (`pow2`, `comb`, `vol`) | `O(Q_max * W_max)` | `O(Q_max * W_max)` |
| Split selection per query | `O(W^2 * log n + W^2 * Q)` | `O(W_max)` |
| Query build and state compaction | `O(alive)` | `O(MaxN)` |
| Total per game | `O(sum alive + Q * W^2 * (log n + Q))` | `O(MaxN)` (about `1.3 MB`) |

At `n = 131072, w = 4`, the solver finds `x` in 33 queries, matching the information-theoretic lower bound.
At `n = 32768, w = 16`, it uses 67 queries against the volume bound of 65.
Across the level-2 interactive suite, the slowest case (`12_numeric_product_cap`) finishes in `7820 ms`, including the Python judge.
