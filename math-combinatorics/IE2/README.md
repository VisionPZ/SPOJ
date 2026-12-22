# IE2 — Journey (SPOJ)

https://www.spoj.com/problems/IE2/

## Problem

An undirected simple graph has `n` cities and `m` roads. Count distinct walks of `d` cities (allowing revisits and any start or end city) that visit every city from `1` to `k` at least once, modulo `10^9 + 9`.

The first line holds four space-separated integers `n`, `m`, `k`, and `d`. The next `m` lines each hold two integers `a` and `b`, describing a bidirectional road between cities `a` and `b`.

Print one integer: the number of valid journeys modulo `10^9 + 9`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Cities (`n`) | `1 <= n <= 20` |
| Roads (`m`) | `0 <= m <= n(n - 1) / 2` |
| Special cities (`k`) | `1 <= k <= min(n, 7)` |
| Journey length (`d`) | `1 <= d <= 10^9` |
| Modulus | `10^9 + 9` |
| Time limit | `1.135 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
4 4 2 3
1 2
2 3
3 1
2 4
```

```text
10
```

## Idea

Think of counting journeys that miss forbidden cities like crossing out names on a guest list, then adding back double-counted lists. Inclusion-exclusion (alternating sums over subsets of forbidden cities) removes the need to track visited sets during the walk. For each forbidden subset `S`, fast matrix squaring counts walks of `d - 1` steps on the remaining graph in `O(r^3 log d)` time, where `r = n - |S|`.

A naive step-by-step walk DP takes `O(d * n * 2^k)` steps, which cannot finish when `d` reaches `10^9`.

Combining inclusion-exclusion with symmetric matrix exponentiation turns a billion-step walk problem into at most `128` small matrix powers.

## Why It Works

1. A sequence of `d` cities takes `steps = d - 1` road transitions.
2. Let `f(S)` be the number of walks of `steps` edges that never visit any city in `S`, where `S` is a subset of `{1, ..., k}`.
3. Removing `S` leaves `keptCount = n - |S|` cities with adjacency matrix `A_S`. The entry `(A_S^steps)[u][v]` counts walks of `steps` edges from `u` to `v` avoiding `S`.
4. Multiplying `A_S^steps` by the all-ones vector `1` and summing entries yields `f(S) = 1^T A_S^steps 1`.
5. When `steps = 0`, `A_S^0` is the identity matrix, so `f(S) = keptCount`.
6. By inclusion-exclusion, adding `f(S)` for even `|S|` and subtracting `f(S)` for odd `|S|` counts every walk that avoids no city in `{1, ..., k}`.
7. Because roads are bidirectional, `A_S` and every power `A_S^(2^t)` stay symmetric. Squaring computes only the upper triangle and reads rows sequentially.
8. Each product of two values below `10^9 + 9` fits under `1.01 * 10^18`. Subtracting `8 * (10^9 + 9)^2` whenever the running sum reaches it prevents `int64` overflow and avoids taking `mod` inside the inner loop.

This table defines the key terms in the formula.

| Term | Meaning |
| :--- | :--- |
| `steps = d - 1` | Number of road edges in a `d`-city journey |
| `forbiddenMask` | Bitmask of special cities excluded from the graph |
| `keptCount` | Number of remaining cities (`n - popcount(forbiddenMask)`) |
| `f(S)` | Walks of `steps` edges avoiding every city in `S` |
| `(-1)^|S|` | Sign in inclusion-exclusion (`+1` even, `-1` odd) |
| `reduceLimit` | `8 * modValue^2`, threshold for deferred reduction |

These terms reduce the whole count to `2^k` independent symmetric graph queries.

For the sample `4 4 2 3` with roads `(1,2)`, `(2,3)`, `(3,1)`, `(2,4)`, `k = 2` and `steps = 2`. This table evaluates all four forbidden subsets.

| Forbidden `S` | Remaining cities | Remaining edges | `f(S)` | Sign | Contribution |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `{}` | `{1, 2, 3, 4}` | `(1,2), (2,3), (3,1), (2,4)` | `18` | `+` | `+18` |
| `{1}` | `{2, 3, 4}` | `(2,3), (2,4)` | `6` | `-` | `-6` |
| `{2}` | `{1, 3, 4}` | `(1,3)` | `2` | `-` | `-2` |
| `{1, 2}` | `{3, 4}` | none | `0` | `+` | `+0` |

Summing the signed contributions gives `18 - 6 - 2 + 0 = 10`, matching the sample output.

## Code

Bulk input reads stdin into one string in `64 KiB` chunks and parses non-negative integers without allocations.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

This loop skips per-line stream overhead and handles arbitrary line endings. `readNextInt` ignores spaces, tabs, blank lines, and `\r\n`, and accepts leading zeros cleanly.

`squareSymmetric` squares a symmetric `size x size` matrix modulo `10^9 + 9` using row-by-row dot products.

```nim
proc squareSymmetric(source: Matrix, dest: var Matrix, size: int) =
  for rowIdx in 0..<size:
    for colIdx in rowIdx..<size:
      var acc = 0'i64
      for midIdx in 0..<size:
        acc += source[rowIdx][midIdx] * source[colIdx][midIdx]
        if acc >= reduceLimit:
          acc -= reduceLimit
      let reduced = acc mod modValue
      dest[rowIdx][colIdx] = reduced
      dest[colIdx][rowIdx] = reduced
```

Computing only `colIdx >= rowIdx` cuts matrix-squaring work in half while keeping every inner read contiguous. Deferred subtraction keeps `acc` below `9 * modValue^2`, safely under `int64` max.

`applyMatrix` advances the column vector `walkCounts` when a bit of `remaining` is `1`.

```nim
proc applyMatrix(power: Matrix, vec: Vector, dest: var Vector, size: int) =
  for rowIdx in 0..<size:
    var acc = 0'i64
    for colIdx in 0..<size:
      acc += power[rowIdx][colIdx] * vec[colIdx]
      if acc >= reduceLimit:
        acc -= reduceLimit
    dest[rowIdx] = acc mod modValue
```

Multiplying a matrix by a vector costs `O(size^2)` instead of `O(size^3)`. That cuts total matrix-matrix multiplications roughly in half.

`countWalksAvoiding` builds the induced adjacency matrix for `forbiddenMask`, runs binary exponentiation on `steps`, and sums the final vector.

```nim
  var remaining = steps
  while true:
    if (remaining and 1) != 0:
      applyMatrix(power, walkCounts, nextCounts, keptCount)
      walkCounts = nextCounts
    remaining = remaining shr 1
    if remaining == 0:
      break
    squareSymmetric(power, nextPower, keptCount)
    power = nextPower
  var total = 0'i64
  for idx in 0..<keptCount:
    total += walkCounts[idx]
    if total >= modValue:
      total -= modValue
  result = total
```

Checking `remaining == 0` before squaring skips one unused `O(size^3)` matrix square on the last bit. Early returns handle `keptCount == 0` (`0`) and `steps == 0` (`keptCount`).

`solve` loops over all `2^k` forbidden masks, toggles the sign by mask parity, and flushes the buffered output.

```nim
  for forbiddenMask in 0..<maskLimit:
    let subsetWays = countWalksAvoiding(fullAdj, cityCount, specialCount, forbiddenMask, steps)
    var parity = 0
    var bits = forbiddenMask
    while bits > 0:
      parity = parity xor (bits and 1)
      bits = bits shr 1
    if parity == 1:
      answer -= subsetWays
      if answer < 0'i64:
        answer += modValue
    else:
      answer += subsetWays
      if answer >= modValue:
        answer -= modValue
  appendLine(answer)
  flushOutput()
```

Computing parity with a tiny bit loop keeps the program dependency-free and portable. Adding `modValue` on underflow and subtracting on overflow keeps `answer` in `[0, modValue - 1]`.

## Complexity

This table summarizes time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read and graph build | `O(m)` | `O(n^2)` |
| Subset induced matrix build | `O(2^k * n^2)` | `O(n^2)` |
| Matrix squaring and vector steps | `O(2^k * n^3 * log d)` | `O(n^2)` |
| Output buffer flush | `O(1)` | `O(1)` |
| Total | `O(2^k * n^3 * log d)` | `O(n^2)` |

With `n <= 20`, `k <= 7`, and `d <= 10^9`, summing `C(k, j) * (n - j)^3` over `j = 0..k` yields about `5.86 * 10^5`, or roughly `8.5 * 10^6` inner multiply-adds with symmetry. A naive walk DP needs `O(d * n * 2^k) ≈ 2.56 * 10^12` transitions and times out.

Fixed `20 x 20` arrays keep memory tiny and cache-resident while binary exponentiation handles `d = 10^9` effortlessly.
