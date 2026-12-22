# YALOP — Trial of Doom (SPOJ)

Problem URL: https://www.spoj.com/problems/YALOP/

## Problem

You stand at cell `(1, 1)` of an `n` by `m` red-and-blue grid. You want to exit at `(n, m)` with every cell blue. Each step moves to one of eight adjacent cells. Stepping on a cell flips its color and its four orthogonal neighbors.

Input starts with `t`, the number of test cases. Each case gives `n`, `m`, and `k`, then `k` distinct red cells `(x, y)`. Rows run north to south and columns run west to east (1-indexed). Print `YES` if a valid walk clears the room, or `NO` otherwise.

The table below lists the statement bounds and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases `t` | `1 <= t <= 50` |
| Grid dimensions `n`, `m` | `1 <= n, m <= 10^9` |
| Smaller side `min(n, m)` | `< 40` |
| Red cells `k` | `0 <= k <= min(n * m, 10000)` |
| Time limit | `1278 ms` |
| Source limit | `50000 B` |
| Memory limit | `1536 MB` |

The smaller side never exceeds `39`, which lets polynomial math fit inside one 64-bit integer.

Sample input:

```text
3
2 2
0
2 2
4
1 1
1 2
2 1
2 2
4 4
1
1 1
```

Sample output:

```text
YES
YES
NO
```

## Idea

Think of each toggle as a light switch where pressing twice cancels out. Only the odd-or-even visit count of each cell matters. An eight-direction walk contains a triangle whenever both sides are at least `2`. So every solution to the Lights Out equation yields a valid walk.

We compress the grid (`H <= 39`, `W <= 10^9`) into one GF(2) (modulo 2) polynomial equation. That grid step takes `O(H log W + H^2)` time. Each red cell then needs only `O(1)` table lookups.

Solving the full `n * m` linear system would require up to `3.9 * 10^10` variables. One-dimensional paths (`H = 1`) are bipartite, so they also add a length-parity check.

In short, algebra replaces graph search and reduces a billion-column room to 64-bit bitmasks.

## Why It Works

1. **Order of steps vanishes.** Toggling cells is XOR over GF(2), which commutes and cancels pairs. Only the entry parity `p(r, c)` of each cell matters.
2. **Walk realizability splits at `min(n, m)`.** For `1 x 1`, no step exists, so `YES` requires `k = 0`. For `1 x W` (`W >= 2`), the graph is bipartite, so entry parity equals `(W - 1) mod 2`. For `H, W >= 2`, a triangle lets a detour flip one cell's parity alone.
3. **Columns satisfy a linear recurrence.** Transpose when `n > m` so `H <= 39`. Let `T_H` be the `H x H` tridiagonal matrix of `1`s. Kernel vectors obey `v_{c+1} = T_H v_c + v_{c-1}` with `v_{-1} = 0` and `v_W = 0`. Thus `v_c = P_c(T_H) v_0` where `P_0 = 1`, `P_1 = x`, and `P_{c+1} = x P_c + P_{c-1}`.
4. **Matrix algebra collapses to polynomials.** `T_H` has characteristic polynomial `f_H(x) = P_H(x + 1)` of degree `H <= 39`. Each row basis vector equals `f_r(T_H) e_0`. A grid is solvable iff `g(x) = gcd(f_H, P_W mod f_H)` divides the syndrome `sum P_{c_j}(x) * f_{r_j}(x)`.
5. **1D path parity follows period 3.** When `H = 1`, `P_d(1)` cycles `[1, 1, 0]`. Its prefix sum `S(d)` is `1` when `d mod 3 = 1`. The first-cell press fixes the parity check on `rhsParity` and `sumParity`.
6. **Three 10-bit tables evaluate any column.** Every column `colIdx < 10^9 < 2^30` splits into three 10-bit chunks. Matrix `[[x, 1], [1, 0]]` has determinant `1`, so squaring skips multiplication. Higher tables advance by a two-term trace recurrence.

The table below defines every term used in the polynomial check.

| Symbol | Meaning |
| :--- | :--- |
| `H`, `W` | Smaller and larger grid dimensions (`H <= 39`, `W <= 10^9`) |
| `f_k(x)` | Characteristic polynomial of `T_k`, with `f_0 = 1`, `f_1 = x + 1` |
| `P_k(x)` | Recurrence polynomial with `P_0 = 1`, `P_1 = x`, `P_{k+1} = x P_k + P_{k-1}` |
| `g(x)` | `gcd(f_H(x), P_W(x) mod f_H(x))`, stored as a 64-bit mask |
| `rowPolys[r]` | `f_r(x) mod g(x)` for 0-indexed row `r` |
| `syndrome` | XOR sum of `P_c(x) * f_r(x) mod g(x)` over all red cells |

A zero syndrome guarantees a valid walk whenever both dimensions are at least `2`.

The table below traces three small grids using the exact polynomial rules.

| Grid and Red Cells | `f_H(x)` | `P_W(x) mod f_H(x)` | `g(x)` | Per-cell Terms | Syndrome | Result |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2x2`, all 4 cells | `x^2` | `1` | `1` | skipped (`g = 1`) | `0` | `YES` |
| `4x4`, `(1, 1)` | `x^4 + x^2 + 1` | `0` | `x^4 + x^2 + 1` | `1 * 1 = 1` | `1` | `NO` |
| `4x4`, `(1, 1), (1, 2), (2, 1)` | `x^4 + x^2 + 1` | `0` | `x^4 + x^2 + 1` | `1`, `x`, `x + 1` | `0` | `YES` |

When `g(x) = 1`, every red configuration works, while a non-trivial `g(x)` rejects syndromes that fail to cancel.

## Code

Fast buffered input and output keep parsing and printing cheap for 6.5 MB inputs.

```nim
proc loadAllInput() =
  var chunk = newString(readChunkBytes)
  while true:
    let gotBytes = readBuffer(stdin, addr chunk[0], readChunkBytes)
    if gotBytes <= 0:
      break
    let oldLen = inputData.len
    inputData.setLen(oldLen + gotBytes)
    copyMem(addr inputData[oldLen], addr chunk[0], gotBytes)

proc nextInt64(): int64 {.inline.} =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code >= firstDigitValue and code <= lastDigitValue:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = int(inputData[scanPos])
    if code < firstDigitValue or code > lastDigitValue:
      break
    value = value * 10 + int64(code - firstDigitValue)
    inc scanPos
  value
```

`loadAllInput` reads stdin in `128 KiB` blocks into one string. `nextInt64` skips any whitespace or blank lines without allocating token objects. Total cost is linear in input bytes.

Output uses one growable buffer flushed in `256 KiB` blocks.

```nim
proc flushOutput() =
  if outputBuffer.len > 0:
    stdout.write outputBuffer
    outputBuffer.setLen 0

proc appendAnswer(isPossible: bool) {.inline.} =
  if isPossible:
    outputBuffer.add "YES\n"
  else:
    outputBuffer.add "NO\n"
  if outputBuffer.len >= flushBlockBytes:
    flushOutput()
```

Reusing `outputBuffer` via `setLen 0` avoids repeated allocations. A final `flushOutput` call emits remaining answers before exit.

GF(2) polynomial helpers fit inside `uint64` because `H <= 39`.

```nim
proc polyMulByX(poly, modulus, modBit: uint64): uint64 {.inline.} =
  result = poly shl 1
  if (result and modBit) != 0'u64:
    result = result xor modulus

proc polyMulMod(leftPoly, rightPoly, modulus, modBit: uint64): uint64 {.inline.} =
  var shifted = leftPoly
  var factor = rightPoly
  var product: uint64 = 0
  while factor != 0'u64:
    if (factor and 1'u64) != 0'u64:
      product = product xor shifted
    shifted = shifted shl 1
    if (shifted and modBit) != 0'u64:
      shifted = shifted xor modulus
    factor = factor shr 1
  product
```

`polyMulMod` runs at most `deg(modulus) <= 39` iterations and never overflows `uint64`. Checking `modBit` after each shift keeps `shifted` reduced immediately.

Binary doubling computes `P_k(x) mod modulus` in `O(log k)` polynomial steps.

```nim
proc evalRecurrencePoly(stepCount, modulus, modBit: uint64): uint64 =
  if stepCount == 0'u64:
    return 1'u64
  var prevPoly: uint64 = 0
  var currPoly: uint64 = 1
  var bitPos = 63
  while ((stepCount shr bitPos) and 1'u64) == 0'u64:
    dec bitPos
  while bitPos >= 0:
    let prevSq = polyMulMod(prevPoly, prevPoly, modulus, modBit)
    let currSq = polyMulMod(currPoly, currPoly, modulus, modBit)
    var nextPrev = polyMulByX(prevSq, modulus, modBit)
    var nextCurr = prevSq xor currSq
    if ((stepCount shr bitPos) and 1'u64) != 0'u64:
      let stepNext = polyMulByX(nextCurr, modulus, modBit) xor nextPrev
      nextPrev = nextCurr
      nextCurr = stepNext
    prevPoly = nextPrev
    currPoly = nextCurr
    dec bitPos
  currPoly
```

Over GF(2), squaring removes cross terms, so `(P_k)^2 + (P_{k-1})^2` equals `P_{2k}`. That avoids extra products inside each doubling step.

Three 10-bit tables answer any column up to `2^30 - 1` with seven modular products.

```nim
proc buildChunkTables(modulus, modBit: uint64) =
  var xPoly: uint64 = 2
  if (xPoly and modBit) != 0'u64:
    xPoly = xPoly xor modulus
  tableLow[0] = PolyPair(prevPoly: 0'u64, currPoly: 1'u64)
  tableLow[1] = PolyPair(prevPoly: 1'u64, currPoly: xPoly)
  for idx in 2 ..< chunkSize:
    let prevEntry = tableLow[idx - 1]
    let nextCurr = polyMulByX(prevEntry.currPoly, modulus, modBit) xor prevEntry.prevPoly
    tableLow[idx] = PolyPair(prevPoly: prevEntry.currPoly, currPoly: nextCurr)

  var midStep = tableLow[1]
  for idx in 0 ..< chunkBits:
    midStep = squarePair(midStep, modulus, modBit)
  let midTrace = polyMulByX(midStep.prevPoly, modulus, modBit)
  tableMid[0] = PolyTriple(prevPoly: 0'u64, currPoly: 1'u64, nextPoly: 1'u64)
  tableMid[1] = PolyTriple(
    prevPoly: midStep.prevPoly,
    currPoly: midStep.currPoly,
    nextPoly: midStep.currPoly xor midTrace
  )
  for idx in 2 ..< chunkSize:
    let entryOne = tableMid[idx - 1]
    let entryTwo = tableMid[idx - 2]
    let nextPrev = polyMulMod(midTrace, entryOne.prevPoly, modulus, modBit) xor entryTwo.prevPoly
    let nextCurr = polyMulMod(midTrace, entryOne.currPoly, modulus, modBit) xor entryTwo.currPoly
    let nextCorner = nextCurr xor polyMulByX(nextPrev, modulus, modBit)
    tableMid[idx] = PolyTriple(prevPoly: nextPrev, currPoly: nextCurr, nextPoly: nextCorner)

  var highStep = midStep
  for idx in 0 ..< chunkBits:
    highStep = squarePair(highStep, modulus, modBit)
  let highTrace = polyMulByX(highStep.prevPoly, modulus, modBit)
  tableHigh[0] = PolyPair(prevPoly: 0'u64, currPoly: 1'u64)
  tableHigh[1] = PolyPair(prevPoly: highStep.prevPoly, currPoly: highStep.currPoly)
  for idx in 2 ..< chunkSize:
    let entryOne = tableHigh[idx - 1]
    let entryTwo = tableHigh[idx - 2]
    let nextPrev = polyMulMod(highTrace, entryOne.prevPoly, modulus, modBit) xor entryTwo.prevPoly
    let nextCurr = polyMulMod(highTrace, entryOne.currPoly, modulus, modBit) xor entryTwo.currPoly
    tableHigh[idx] = PolyPair(prevPoly: nextPrev, currPoly: nextCurr)
```

`xPoly` reduces `2` when `deg(modulus) = 1` so degree-1 factors stay in range. Each higher table advances using `midTrace` or `highTrace` from Cayley-Hamilton.

One-dimensional paths check both Lights Out solvability and walk-length parity using period 3.

```nim
proc solveSingleRow(length: int64, redCount: int): bool =
  var rhsParity = 0
  var sumParity = 0
  for idx in 0 ..< redCount:
    let rowVal = nextInt64()
    let colVal = nextInt64()
    let dist = length - colVal
    let rem = dist mod 3
    if rem != 2:
      rhsParity = rhsParity xor 1
    if rem == 1:
      sumParity = sumParity xor 1
  let targetParity = int((length - 1) and 1)
  let lengthRem = length mod 3
  if lengthRem == 2:
    return (rhsParity == 0) and (sumParity == targetParity)
  if lengthRem == 0:
    return sumParity == targetParity
  (rhsParity xor sumParity) == targetParity
```

`solveSingleColumn` mirrors this logic using `length - rowVal`. Reading both coordinates keeps the scanner aligned for the next case.

`solveCase` handles small paths, computes `g(x)`, and accumulates the syndrome.

```nim
  let charPoly = buildCharPoly(height)
  let charBit = 1'u64 shl height
  let widthPoly = evalRecurrencePoly(width, charPoly, charBit)
  let gcdPoly = polyGcd(charPoly, widthPoly)
  if gcdPoly == 1'u64:
    for idx in 0 ..< redCount:
      discard nextInt64()
      discard nextInt64()
    return true

  let gcdDegree = polyDegree(gcdPoly)
  let gcdBit = 1'u64 shl gcdDegree
  var prevRowPoly: uint64 = 0
  var currRowPoly: uint64 = 1
  for rowIdx in 0 ..< height:
    rowPolys[rowIdx] = currRowPoly
    let nextRowPoly = polyMulByX(currRowPoly, gcdPoly, gcdBit) xor currRowPoly xor prevRowPoly
    prevRowPoly = currRowPoly
    currRowPoly = nextRowPoly

  var syndrome: uint64 = 0
  if redCount <= directThreshold:
    for idx in 0 ..< redCount:
      let firstCoord = int(nextInt64()) - 1
      let secondCoord = int(nextInt64()) - 1
      let rowIdx = if transposed: secondCoord else: firstCoord
      let colIdx = if transposed: firstCoord else: secondCoord
      let colPoly = evalRecurrencePoly(uint64(colIdx), gcdPoly, gcdBit)
      syndrome = syndrome xor polyMulMod(colPoly, rowPolys[rowIdx], gcdPoly, gcdBit)
  else:
    buildChunkTables(gcdPoly, gcdBit)
    for idx in 0 ..< redCount:
      let firstCoord = int(nextInt64()) - 1
      let secondCoord = int(nextInt64()) - 1
      let rowIdx = if transposed: secondCoord else: firstCoord
      let colIdx = if transposed: firstCoord else: secondCoord
      let lowEntry = tableLow[colIdx and chunkMask]
      let midEntry = tableMid[(colIdx shr chunkBits) and chunkMask]
      let highEntry = tableHigh[colIdx shr (chunkBits * 2)]
      let blendedCurr =
        polyMulMod(lowEntry.currPoly, midEntry.currPoly, gcdPoly, gcdBit) xor
        polyMulMod(lowEntry.prevPoly, midEntry.prevPoly, gcdPoly, gcdBit)
      let blendedPrev =
        polyMulMod(lowEntry.currPoly, midEntry.prevPoly, gcdPoly, gcdBit) xor
        polyMulMod(lowEntry.prevPoly, midEntry.nextPoly, gcdPoly, gcdBit)
      let colPoly =
        polyMulMod(blendedCurr, highEntry.currPoly, gcdPoly, gcdBit) xor
        polyMulMod(blendedPrev, highEntry.prevPoly, gcdPoly, gcdBit)
      syndrome = syndrome xor polyMulMod(colPoly, rowPolys[rowIdx], gcdPoly, gcdBit)
  syndrome == 0'u64
```

When `gcdPoly` equals `1`, the loop still consumes all `redCount` coordinate pairs before returning `true`. For small `redCount <= 40`, direct doubling avoids filling the 1024-entry tables.

## Complexity

The table lists time and space per case (`H = min(n, m)`, `W = max(n, m)`, `d = deg(g)`, `S = 1024`).

| Phase | Time | Space |
| :--- | :--- | :--- |
| Build `f_H(x)` | `O(H)` | `O(1)` |
| Compute `P_W(x) mod f_H(x)` | `O(H log W)` | `O(1)` |
| Compute `g(x) = gcd(f_H, P_W)` | `O(H^2)` | `O(1)` |
| Precompute `rowPolys` | `O(H d)` | `O(H)` |
| Build three 10-bit chunk tables (`k > 40`) | `O(S d)` | `O(S)` |
| Accumulate syndrome over `k` red cells | `O(k d)` | `O(1)` |
| Total per test case | `O(H log W + H^2 + (k + S) d)` | `O(S)` |

Input buffering uses `O(input bytes)` memory, and output buffering stays capped at `256 KiB`.

A naive Gaussian elimination over the full room takes `O((H * W)^3)` time and `O((H * W)^2)` space, which is impossible at `W = 10^9`.

In summary, polynomial reduction turns an infeasible grid equation into constant-memory 64-bit arithmetic.
