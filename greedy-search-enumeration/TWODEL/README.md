# TWODEL — Delivery (SPOJ)

<https://www.spoj.com/problems/TWODEL/>

## Problem

Two delivery employees start at position `0` on a straight street. Positive house addresses lie to the right, and negative addresses lie to the left.

You receive `N` delivery orders in sequence. Each order goes to either employee, who visits their assigned orders in input order.

Find the minimum total distance traveled by both employees. Employees do not return to `0` at the end.

The bounds from the statement:

| Item | Bound |
|---|---|
| Orders `N` | `1 <= N <= 100,000` |
| Address `x_i` | `-10^8 <= x_i <= 10^8` |
| Answer | fits in signed 64-bit integer |
| Judge limit | 100 ms, 50000 B source, 1536 MB |

The statement warns that naive greedy fails.

The sample case:

```
5
1
-1
2
-2
3
```

```
5
```

In the sample, one employee takes `1, 2, 3` (distance `3`). The other employee takes `-1, -2` (distance `2`). The total distance is `5`.

## Idea

After handling order `i`, one employee always stands at `x_i`. The other employee stands at some earlier address `p` from `{0, x_1, ..., x_{i-1}}`.

Let `dp[p]` be the minimum total distance to finish orders `1..i` with the waiting employee at `p`. When the next order `cur` arrives after `prev`, there are two choices:

1. Move the employee from `prev` to `cur`. Every existing entry `dp[p]` increases by `step = |cur - prev|`.
2. Move the waiting employee from `p` to `cur`. That leaves one employee at `prev`, with cost `min_p (dp[p] + |cur - p|)`.

Adding `step` to every table entry is slow. Instead, keep a global `offset` and store shifted values `g[p] = dp[p] - offset`.

Choice 1 then updates `offset += step` in `O(1)` time. Choice 2 splits `|cur - p|` at `cur`:

- For `p <= cur`, `g[p] + cur - p = (g[p] - p) + cur`.
- For `p >= cur`, `g[p] + p - cur = (g[p] + p) - cur`.

Two Fenwick trees answer those prefix and suffix minimums in `O(log N)` time. Consecutive equal addresses cost `0` and are skipped during input reading.

## Why It Works

Four facts guarantee exactness.

1. **Shifted DP equivalence.** Storing `g[p] = dp[p] - offset` shifts every entry by the same value. Minimums and differences between entries stay unchanged, and adding `offset` restores the true distance.
2. **Idempotent point decrease.** Choice 2 updates `g[prev]` only to `min(g[prev], cand)`. Because `g[p]` only decreases, a Fenwick tree supports both updates and prefix or suffix minimums without lazy propagation.
3. **Early-break validity.** Every Fenwick update walks a fixed chain of ancestor indices. If an ancestor already holds a value `<= val`, an earlier update already pushed that smaller value to every later node on the chain.
4. **Consecutive duplicates.** When `cur == prev`, sending the employee already at `prev` costs `0`. Switching employees costs `|cur - p| >= 0` and cannot improve any state.

The main variables in the DP:

| Term | Meaning |
|---|---|
| `offset` | accumulated sum of `|cur - prev|` over processed steps |
| `bitPref[idx]` | prefix-min Fenwick tree storing `g[p] - p` |
| `bitSuff[idx]` | suffix-min Fenwick tree storing `g[p] + p` |
| `cand` | shifted cost `switchBest - step` for placing the idle employee at `prev` |
| `minShifted` | running minimum of `g[p]` across all visited coordinates |

Because `g[p]` only decreases through `cand`, tracking `minShifted = min(minShifted, cand)` gives the final minimum without scanning the tree.

Sample trace starting with `prev = 0`, `offset = 0`, `g = {0: 0}`, `minShifted = 0`:

```
cur =  1, step = 1: switchBest = 0 + |1 - 0| = 1,  cand = 0,   offset = 1,  g[0]  = 0
cur = -1, step = 2: switchBest = 0 + |-1 - 0| = 1, cand = -1,  offset = 3,  g[1]  = -1
cur =  2, step = 3: switchBest = min(2, 0) = 0,    cand = -3,  offset = 6,  g[-1] = -3
cur = -2, step = 4: switchBest = min(2, 2, -2) = -2, cand = -6, offset = 10, g[2]  = -6
cur =  3, step = 5: switchBest = min(3, 1, 1, -5) = -5, cand = -10, offset = 15, g[-2] = -10
answer = minShifted + offset = -10 + 15 = 5
```

Greedy rules fail on small cases. On `[11, 6, 2, 11]`, nearest-employee greedy spends `23`, while assigning `(11, 11)` and `(6, 2)` spends `21`. On `[10, 1, -1, 100]`, splitting by sign spends `119`, while assigning `(10, 100)` and `(1, -1)` spends `103`.

## Code

**Two-pass radix compression.** Coordinates lie in `[-10^8, 10^8]`, so adding `100_000_000` maps them into `[0, 200_000_000]`. Two 14-bit radix passes sort all packed `(shifted, index)` pairs in linear time.

```nim
proc radixPass(src: seq[uint64], dst: var seq[uint64], count: int, shift: int) =
  for b in 0 ..< radixSize:
    buckets[b] = 0
  for i in 0 ..< count:
    let key = int((src[i] shr shift) and uint64(radixMask))
    buckets[key] += 1
  var running: int32 = 0
  for b in 0 ..< radixSize:
    let c = buckets[b]
    buckets[b] = running
    running += c
  for i in 0 ..< count:
    let item = src[i]
    let key = int((item shr shift) and uint64(radixMask))
    let pos = int(buckets[key])
    dst[pos] = item
    buckets[key] = int32(pos + 1)
```

Shifting by `coordOffset` keeps every key within 28 bits. Packing the original index into the low 17 bits handles `orderCount + 1 <= 100,001`.

**Shifted DP with dual Fenwick trees.** Each order queries both trees, computes `cand`, and updates both trees at `prevRank`.

```nim
  for i in 0 ..< orderCount:
    let curPos = int64(orders[i])
    let curRank = ranks[i + 1]
    var step = curPos - prevPos
    if step < 0:
      step = -step

    var prefMin = infVal
    idx = curRank
    while idx > 0:
      let v = bitPref[idx]
      if v < prefMin:
        prefMin = v
      idx -= idx and -idx

    var suffMin = infVal
    idx = curRank
    while idx <= distinctCount:
      let v = bitSuff[idx]
      if v < suffMin:
        suffMin = v
      idx += idx and -idx

    let leftBest = prefMin + curPos
    let rightBest = suffMin - curPos
    let switchBest = if leftBest < rightBest: leftBest else: rightBest
    let cand = switchBest - step
    if cand < minShifted:
      minShifted = cand

    let prefVal = cand - prevPos
    idx = prevRank
    while idx <= distinctCount:
      if prefVal >= bitPref[idx]:
        break
      bitPref[idx] = prefVal
      idx += idx and -idx

    let suffVal = cand + prevPos
    idx = prevRank
    while idx > 0:
      if suffVal >= bitSuff[idx]:
        break
      bitSuff[idx] = suffVal
      idx -= idx and -idx

    offset += step
    prevPos = curPos
    prevRank = curRank
```

With `infVal = 4 * 10^18` and maximum total distance below `2 * 10^13`, every addition and subtraction stays far from `int64` overflow.

**Bulk input and buffered output.** Reading `stdin` in `256 KiB` chunks avoids per-line overhead under the 100 ms limit.

```nim
proc nextInt32(): int32 =
  while scanPos < inputLength and ord(inputData[scanPos]) <= 32:
    scanPos += 1
  var neg = false
  if scanPos < inputLength:
    let ch = inputData[scanPos]
    if ch == '-':
      neg = true
      scanPos += 1
    elif ch == '+':
      scanPos += 1
  var value: int32 = 0
  while scanPos < inputLength:
    let code = ord(inputData[scanPos])
    if code < 48 or code > 57:
      break
    value = value * 10'i32 + int32(code - 48)
    scanPos += 1
  if neg:
    return -value
  return value
```

The scanner accepts optional `+` or `-` signs, leading zeros, tabs, blank lines, and CRLF endings.

## Complexity

| Metric | Bound |
|---|---|
| Time | `O(N log N)` for `N <= 100,000` (radix sort `O(N)` plus two Fenwick ops per order) |
| Memory | `O(N)` (about 4.5 MB total for packed keys, ranks, and two Fenwick trees) |
| Source size | 5407 B (219 lines) against 50000 B cap |
| Measured gate | 5 ms best-of-3 on Nim 0.19.4 and 2.4.2 (100 ms limit, 60% safety margin) |

The 120-case level-2 suite covers all 20 classes (`16_recursion` and `18_precision` skipped with statement-grounded reasons) and 32 random seeds. Its largest input is `1,100,007 B` (100% of max input) and its largest output is `14 B` (`6666700000000\n`). Every case is verified against an independent segment-tree DP, dict DP, and memoized brute-force oracle in `gen.py`.
