# BTCODE_I — Permutation Game (SPOJ)

https://www.spoj.com/problems/BTCODE_I/

## Problem

You receive counts for digits `1` through `9` and form every distinct number using all those digits.
Every larger number has a directed edge to every smaller number, weighted by the sum of both endpoints.
For each query pair `(u, v)` with `u > v`, print the path count and total edge weight modulo `1000000007`.

Input gives nine counts on the first line, a query count `Q` on the second line, and `Q` pairs `u v` below it.
Output prints one line per query with the path count and the total weight separated by a single space.

This table lists the input bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Total digits `x` | `1 <= x <= 500` |
| Queries `Q` | `1 <= Q <= 20` |
| Digit counts | non-negative integers |
| Modulus | `1000000007` |
| Time limit | `1.711 s` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

Every digit is between `1` and `9`, so no number has a leading zero.

Sample input:

```text
2 0 1 0 0 0 0 0 0
1
311 113
```

Sample output:

```text
2 1110
```

## Idea

Pick a subset of stops along a strictly downhill trail; the stops fix the route order automatically.
Every larger permutation connects directly to every smaller one.
So a path from `u` to `v` corresponds to one subset of numbers strictly between `v` and `u`.
That observation turns path counting and weight summing into two prefix queries over digit counts, each costing `O(9 * x)` digit choices per query.

Instead of building the graph, compute each number's lexicographical rank (count of smaller permutations) and prefix sum (sum of smaller permutations).
The number of intermediate nodes is the gap between ranks, and the sum of all nodes from `v` through `u` comes from subtracting prefix sums.
A naive graph search explores up to `500!` nodes and fails immediately.

## Why It Works

1. Every subset of intermediate nodes `{w in S : v < w < u}` forms one unique descending path from `u` to `v`.
2. If `K` intermediate nodes exist between `v` and `u`, the total number of distinct paths equals `2^K`.
3. On any single path, `u` and `v` each appear in one edge, while every chosen intermediate node appears in two edges.
4. Each intermediate node belongs to `2^(K - 1)` subsets when `K >= 1`, so its total weight contribution equals `2 * 2^(K - 1) * w = 2^K * w`.
5. Combining endpoints and intermediate nodes gives `2^K * (u + v + sum of intermediate w)` for every `K >= 0`.
6. Because `1000000007` is prime, Fermat's Little Theorem lets us reduce the exponent `K` modulo `1000000006`.
7. The modulus `1000000006` is composite, so `multinomialPhi` builds permutation counts from Pascal's triangle using only addition.
8. For the prefix sum modulo `1000000007`, every remaining digit appears equally often at every suffix position, so multiplying by the repunit (all-ones number) sums the entire suffix at once.

This table maps each formula term to its meaning.

| Term | Formula | Role |
| :--- | :--- | :--- |
| `betweenPhi` | `(rank(u) - rank(v) - 1) mod 1000000006` | Exponent for `2^K` |
| `pathCount` | `2^betweenPhi mod 1000000007` | Distinct paths from `u` to `v` |
| `nodeSum` | `(prefixSum(u) - prefixSum(v) + u) mod 1000000007` | Sum of nodes in `[v, u]` |
| `totalWeight` | `(pathCount * nodeSum) mod 1000000007` | Total edge weight over all paths |
| `headContrib` | `ways * placedPrefix * 10^suffixLen` | Prefix contribution for a smaller digit |
| `tailContrib` | `ways * inv(suffixLen) * subDigitSum * ones(suffixLen)` | Suffix contribution for a smaller digit |

All intermediate subtractions add the modulus before taking `mod` so results never turn negative.

Worked example for counts `2 0 1 0 0 0 0 0 0` and query `311 113`:

The sorted permutation set is `{113, 131, 311}`.

- For `311`: `rank = 2` (two smaller numbers `113` and `131`), `prefixSum = 113 + 131 = 244`, and `numMod = 311`.
- For `113`: `rank = 0` (no smaller numbers), `prefixSum = 0`, and `numMod = 113`.
- `betweenPhi = 2 - 0 - 1 = 1`, so `pathCount = 2^1 = 2`.
- `nodeSum = 244 - 0 + 311 = 555`, so `totalWeight = 2 * 555 = 1110`.
- Checking the two paths directly gives `(311 + 131) + (131 + 113) = 686` and `311 + 113 = 424`, totaling `1110`.

## Code

Precompute Pascal's triangle modulo `1000000006`, factorials, modular inverses, powers of ten, and repunits once.

```nim
proc initTables() =
  for row in 0..maxLength:
    pascalPhi[row][0] = 1'i32
    pascalPhi[row][row] = 1'i32
    for col in 1..<row:
      var cell = pascalPhi[row - 1][col - 1] + pascalPhi[row - 1][col]
      if cell >= phiMod32:
        cell -= phiMod32
      pascalPhi[row][col] = cell

  factMod[0] = 1'i64
  powTen[0] = 1'i64
  repunitMod[0] = 0'i64
  for idx in 1..maxLength:
    factMod[idx] = (factMod[idx - 1] * int64(idx)) mod modValue
    powTen[idx] = (powTen[idx - 1] * 10'i64) mod modValue
    repunitMod[idx] = (repunitMod[idx - 1] * 10'i64 + 1'i64) mod modValue

  invFactMod[maxLength] = modPow(factMod[maxLength], modValue - 2'i64)
  for idx in countdown(maxLength - 1, 0):
    invFactMod[idx] = (invFactMod[idx + 1] * int64(idx + 1)) mod modValue

  for idx in 1..maxLength:
    invMod[idx] = (invFactMod[idx] * factMod[idx - 1]) mod modValue
```

`pascalPhi` uses `int32` because `2 * 1000000005` fits inside signed 32-bit storage without overflow.
`invFactMod` walks backward from `maxLength`, so table setup needs only one modular exponentiation.

Multiply up to nine binomial entries modulo `1000000006` without division.

```nim
proc multinomialPhi(remainingLen: int, counts: array[digitKinds + 1, int]): int64 =
  var ways = 1'i64
  var slotsLeft = remainingLen
  for digit in 1..digitKinds:
    let cnt = counts[digit]
    if cnt > 0:
      ways = (ways * int64(pascalPhi[slotsLeft][cnt])) mod phiMod
      slotsLeft -= cnt
  result = ways
```

This loop skips absent digits and multiplies at most nine entries in `O(9)` time.
Avoiding division prevents inverse errors under the composite modulus `1000000006`.

Scan one query number from left to right to accumulate rank, prefix sum, and value modulo `1000000007`.

```nim
    for lowerDigit in 1..<curDigit:
      let avail = counts[lowerDigit]
      if avail > 0:
        let waysMod = (((totalWaysMod * int64(avail)) mod modValue) * invRemLen) mod modValue
        var placedPrefix = basePrefixShift + int64(lowerDigit)
        if placedPrefix >= modValue:
          placedPrefix -= modValue
        let headContrib = (((waysMod * placedPrefix) mod modValue) * suffixPow) mod modValue
        prefixSumMod += headContrib
        if prefixSumMod >= modValue:
          prefixSumMod -= modValue
        if suffixLen > 0:
          let subDigitSum = remDigitSum - int64(lowerDigit)
          let tailPerPos = (((waysMod * invMod[suffixLen]) mod modValue) * subDigitSum) mod modValue
          let tailContrib = (tailPerPos * suffixOnes) mod modValue
          prefixSumMod += tailContrib
          if prefixSumMod >= modValue:
            prefixSumMod -= modValue
        counts[lowerDigit] = avail - 1
        rankPhi += multinomialPhi(suffixLen, counts)
        if rankPhi >= phiMod:
          rankPhi -= phiMod
        counts[lowerDigit] = avail
```

The `suffixLen > 0` guard prevents reading `invMod[0]` on the final digit position.
Restoring `counts[lowerDigit]` keeps the remaining multiset exact before moving to the next digit choice.

Combine the two endpoint statistics and buffer each output line in 256 KiB chunks.

```nim
    let betweenPhi = (upperStats.rankPhi - lowerStats.rankPhi - 1'i64 + 2'i64 * phiMod) mod phiMod
    let pathCount = modPow(2'i64, betweenPhi)
    var nodeSum = upperStats.prefixSumMod - lowerStats.prefixSumMod + upperStats.numMod
    nodeSum = ((nodeSum mod modValue) + modValue) mod modValue
    let totalWeight = (pathCount * nodeSum) mod modValue

    outputBuffer.add($pathCount)
    outputBuffer.add(' ')
    outputBuffer.add($totalWeight)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
```

Adding `2 * phiMod` guarantees a non-negative exponent even when `upperStats.rankPhi` wraps below `lowerStats.rankPhi`.
`outputBuffer` flushes once at the end for small outputs and in `flushBlockBytes` blocks for larger streams.

## Complexity

This table summarizes time and space cost for each phase and the complete program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Table precomputation | `O(x^2)` | `O(x^2)` |
| Input reading and parsing | `O(Q * x)` | `O(Q * x)` |
| Rank and prefix sum per query | `O(x * D^2)` | `O(D)` |
| Total (`x <= 500`, `D = 9`, `Q <= 20`) | `O(x^2 + Q * x * D^2)` | `O(x^2 + Q * x)` |

The Pascal table dominates memory at roughly `1 MB`, while the query loop executes under one million simple operations.
A naive graph traversal scales with `O(|S|^2)` where `|S|` can exceed `10^470`, which is infeasible even for `x = 20`.
