# SWAP_ESY — Swap (Easy - Level 2) (SPOJ)

https://www.spoj.com/problems/SWAP_ESY/

## Problem

You have two sequences of `n` integers, each in `0 .. k - 1`, and you may swap `a[i]` with `b[i]` at any index `i`. Count how many ordered initial pairs `(a, b)` can be turned into two non-decreasing sequences, modulo `1,000,000,007`.

Input starts with `T`, followed by `T` lines each containing two space-separated integers `n` and `k`. Output prints one answer per line modulo `1,000,000,007`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | `0 < T <= 10^5` |
| Smaller dimension | `0 < min(n, k) <= 2` |
| Larger dimension | `0 < max(n, k) < 10^9` |
| Modulo | `1,000,000,007` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output follow verbatim.

```text
6
2 1
1 2
1 3
2 2
3 2
2 3
```

```text
1
4
9
11
26
46
```

## Idea

Sort each column of two numbers into `(small, large)` first, like stacking two cards at each seat with the smaller card on top. A pair of sequences is solvable if and only if both the top row and the bottom row are already non-decreasing.

Because `min(n, k) <= 2`, every input falls into one of four exact closed-form formulas. Each query runs in `O(1)` time using modular arithmetic and a two-table power-of-two lookup.

Enumerating initial sequences takes `O(k^(2n) 2^n)` time, which fails immediately for dimensions near `10^9`. Constant-time formulas answer all `10^5` queries in one linear pass over the input.

## Why It Works

1. Let `low[i] = min(a[i], b[i])` and `high[i] = max(a[i], b[i])`. Swapping seat `i` never changes `(low[i], high[i])`.
2. If both `low` and `high` are non-decreasing, putting `low[i]` in `a[i]` and `high[i]` in `b[i]` solves the pair.
3. Conversely, if some swap choice yields non-decreasing `u` and `v`, then `min(u[i], v[i]) <= min(u[j], v[j])` and `max(u[i], v[i]) <= max(u[j], v[j])` for all `i <= j`.
4. Each non-decreasing pair sequence `(low, high)` represents `2^c` ordered initial pairs, where `c` counts indices with `low[i] < high[i]`.
5. When `n = 1`, every single-element pair is non-decreasing, giving `k^2` pairs.
6. When `k = 1`, every element is `0`, giving `1` pair.
7. When `k = 2`, the three seat types `(0, 0)`, `(0, 1)`, and `(1, 1)` form a chain with weights `1`, `2`, and `1`. Summing `(n + 1 - j) * 2^j` over `0 <= j <= n` collapses to `2^(n + 2) - n - 3`.
8. When `n = 2`, counting equal and unequal seats gives `C(k + 1, 2) + 4 C(k + 1, 3) + 4 C(k + 1, 4) + 4 C(k + 2, 4)`. Setting `pairCount = k(k + 1) / 2` simplifies this sum to `pairCount * (4 * pairCount - 1) / 3`.
9. Because `1,000,000,007` is prime, dividing by `3` multiplies by `333,333,336`, and reducing exponents modulo `1,000,000,006` preserves `2^exponent`.

This table lists every formula branch used by the program.

| Branch | Condition | Closed Form |
| :--- | :--- | :--- |
| Single column | `n = 1` | `k^2 mod M` |
| Single value | `k = 1` | `1` |
| Two columns | `n = 2` | `p * (4p - 1) / 3 mod M`, where `p = k(k + 1) / 2` |
| Binary values | `k = 2` | `(2^(n + 2) - n - 3) mod M` |

All four branches agree on their overlaps (`n <= 2` and `k <= 2`).

This worked example traces the six sample pairs through the four branches.

| `(n, k)` | Branch | Calculation | Answer |
| :--- | :--- | :--- | :--- |
| `(2, 1)` | `k = 1` | `1` | `1` |
| `(1, 2)` | `n = 1` | `2^2` | `4` |
| `(1, 3)` | `n = 1` | `3^2` | `9` |
| `(2, 2)` | `n = 2` | `p = 3`, `3 * 11 / 3` | `11` |
| `(3, 2)` | `k = 2` | `2^5 - 3 - 3` | `26` |
| `(2, 3)` | `n = 2` | `p = 6`, `6 * 23 / 3` | `46` |

Every row matches the sample output byte for byte.

## Code

Role: precompute two `2^15`-entry tables for `O(1)` powers of two modulo `1,000,000,007`.

```nim
proc initPowTwoTables() =
  var current: int64 = 1
  for step in 0 ..< tableSize:
    powTwoLow[step] = int32(current)
    current = current + current
    if current >= modValue:
      current -= modValue
  let stepMultiplier = current
  var blockValue: int64 = 1
  for blockIndex in 0 .. tableSize:
    powTwoHigh[blockIndex] = int32(blockValue)
    blockValue = (blockValue * stepMultiplier) mod modValue
```

Splitting the `30`-bit exponent into two `15`-bit halves fits both tables in `256 KB`. Doubling with one subtract check avoids divisions during the low-table fill. Cost is `O(2^15)` once per run.

Role: return `2^exponent mod 1,000,000,007` using one table lookup pair.

```nim
proc powTwoMod(exponent: int64): int64 {.inline.} =
  var reduced = exponent
  if reduced >= phiMod:
    reduced = reduced mod phiMod
  let lowPart = int64(powTwoLow[int(reduced and tableMask)])
  let highPart = int64(powTwoHigh[int(reduced shr tableShift)])
  result = (lowPart * highPart) mod modValue
```

Reducing modulo `phiMod = 1,000,000,006` guarantees the shifted high index stays within `tableSize`. The two `int32` loads multiply safely inside signed `int64`. Cost is `O(1)`.

Role: evaluate the matching closed-form formula for one `(seqLength, valueCount)` pair.

```nim
proc solvePair(seqLength, valueCount: int64): int64 {.inline.} =
  if seqLength == 1:
    let kMod = valueCount mod modValue
    return (kMod * kMod) mod modValue
  if valueCount == 1:
    return 1
  if seqLength == 2:
    let kMod = valueCount mod modValue
    let pairCount = ((kMod * (kMod + 1)) shr 1) mod modValue
    var secondFactor = 4 * pairCount - 1
    while secondFactor >= modValue:
      secondFactor -= modValue
    if secondFactor < 0:
      secondFactor += modValue
    return (((pairCount * secondFactor) mod modValue) * invThree) mod modValue
  let lengthMod = seqLength mod modValue
  var count = powTwoMod(seqLength + 2) - lengthMod - 3
  while count < 0:
    count += modValue
  result = count
```

Because `kMod * (kMod + 1)` is always even and at most `1.01 x 10^18`, `shr 1` stays exact without overflow. The `while` loops handle negative differences when `powTwoMod(seqLength + 2)` is smaller than `lengthMod + 3`. Cost is `O(1)`.

## Complexity

This table summarizes time and space across each phase of execution.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Power-of-two table setup | `O(2^15)` | `O(2^15)` (`256 KB`) |
| Bulk input read and scan | `O(input bytes)` | `O(input bytes)` |
| Solving all `T` cases | `O(T)` | `O(1)` extra |
| Buffered block output | `O(output bytes)` | `O(2^18)` (`256 KB`) |
| Total | `O(T + 2^15)` | `O(input bytes + 2^18)` |

By contrast, checking all initial pairs and swap masks takes `O(T * k^(2n) * 2^n)` time, which grows past astronomical scales even at `n = 10, k = 10`.

Two small lookup tables and four exact formulas answer every query in constant time.
