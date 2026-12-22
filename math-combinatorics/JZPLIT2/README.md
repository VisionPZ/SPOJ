# JZPLIT2 — Turn on the lights 2 (SPOJ)

<https://www.spoj.com/problems/JZPLIT2/>

## Problem

Given an `n` by `m` grid of lights and blocks, choose which switches to flip once so every light ends on. Flipping a switch toggles every light in the same row or column until a block stops the line of sight, including the switch cell itself.

Input gives `n` and `m`, then `n` lines of length `m` where `0` is on, `1` is off, and `2` is a block. Output `n` lines of length `m` with `1` for flipped switches, `0` for unflipped switches, and `0` for blocks. A valid solution always exists, and any valid solution is accepted.

The bounds from the statement:

| Item | Bound |
|---|---|
| Grid size | `1 <= n, m <= 300` |
| Blocks | at most `max(n, m)` |
| Judge limit | 1000 ms, 50000 bytes |

A direct system over all cells can reach 90,000 unknowns, which drives the need for a smaller model.

The sample case:

```
2 3
011
121
```

```
001
100
```

## Idea

Each light responds only to the flip parity of its horizontal run and its vertical run, plus its own switch. Think of summing a spreadsheet by rows and columns: knowing each line total determines the cell inside it.

The algorithm adds one binary unknown per maximal horizontal or vertical run. It then solves the linear system modulo two with bit-packed Gaussian elimination. At most 1,200 runs exist, so elimination costs `O((H + V)^3 / 64)` bit operations instead of `O((n m)^3 / 64)`.

Replace cell unknowns with run parities, solve the compact binary matrix, and read off each switch directly.

## Why It Works

1. Blocks partition each row into maximal contiguous horizontal runs `h` and each column into maximal contiguous vertical runs `v`.
2. Every non-block cell `(r, c)` belongs to a unique pair `(h, v)`, and two distinct runs intersect in at most one cell.
3. Let `x(r, c)` be the flip bit of cell `(r, c)`, `R[h]` be the XOR of flips in run `h`, and `C[v]` be the XOR of flips in run `v`.
4. Cell `(r, c)` is toggled by `R[h] XOR C[v] XOR x(r, c)` because its own switch appears in both sums and must count once.
5. Turning the light on requires `R[h] XOR C[v] XOR x(r, c) = a(r, c)`, so `x(r, c) = R[h] XOR C[v] XOR a(r, c)`.
6. Substituting `x(r, c)` back into the definition of `R[h]` gives one binary equation per horizontal run, and doing the same for `C[v]` gives one per vertical run.
7. Setting any free variable to `0` still yields a valid `(R, C)` pair because the problem guarantees at least one solution exists.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `hCount`, `vCount` | counts of horizontal and vertical non-block runs |
| `totalVars` | `hCount + vCount`, bounded by `4 * 300 = 1200` |
| `rowSegLen[h]`, `colSegLen[v]` | number of cells in run `h` or `v` |
| `rowSegParity[h]`, `colSegParity[v]` | XOR of initial states `a(r, c)` across run `h` or `v` |
| diagonal bit | `1` when run length is even, `0` when odd |
| off-diagonal bit | `1` between `h` and `hCount + v` for each cell in both runs |
| switch value | `a(r, c) XOR R[h] XOR C[v]` for each non-block cell |

The segment equations are exact equivalents of the original cell constraints.

A script-traced worked example from `gen.py`:

```
Grid: 2x3
  row 0: 011
  row 1: 121
Horizontal segments:
  h0: cells=[(0, 0), (0, 1), (0, 2)] len=3 diag=0 rhs=0
  h1: cells=[(1, 0)] len=1 diag=0 rhs=1
  h2: cells=[(1, 2)] len=1 diag=0 rhs=1
Vertical segments:
  v0: cells=[(0, 0), (1, 0)] len=2 diag=1 rhs=1
  v1: cells=[(0, 1)] len=1 diag=0 rhs=1
  v2: cells=[(0, 2), (1, 2)] len=2 diag=1 rhs=0
Solved R = [1, 1, 0], C = [1, 0, 1]
Reconstructed flips:
  001
  100
Verify: True (ok)
```

Evaluating `a(r, c) XOR R[h] XOR C[v]` at each non-block cell reproduces `001` and `100`, matching the sample.

## Code

**Segment labeling.** Builds maximal non-block runs along every row and accumulates each run's length and state XOR.

```nim
var rowSegLen = newSeq[int](0)
var rowSegParity = newSeq[int8](0)
var hCount = 0

for r in 0..<rowCount:
  let rowOffset = r * colCount
  var inSegment = false
  var segIdx = -1
  for c in 0..<colCount:
    let cellState = grid[rowOffset + c]
    if cellState == 2:
      inSegment = false
    else:
      if not inSegment:
        segIdx = hCount
        hCount += 1
        rowSegLen.add 0
        rowSegParity.add 0
        inSegment = true
      rowSegId[rowOffset + c] = segIdx
      rowSegLen[segIdx] += 1
      rowSegParity[segIdx] = rowSegParity[segIdx] xor cellState
```

Blocks close the active run so no empty segment enters the matrix. An identical column scan assigns `colSegId`, `colSegLen`, and `colSegParity`.

**Matrix construction.** Encodes all `hCount + vCount` binary equations into packed 64-bit rows with the right-hand side stored in bit `totalVars`.

```nim
  for h in 0..<hCount:
    let base = h * numWords
    if (rowSegLen[h] and 1) == 0:
      matrix[base + (h shr 6)] = matrix[base + (h shr 6)] or (1'u64 shl (h and 63))
    if rowSegParity[h] == 1:
      matrix[base + rhsWord] = matrix[base + rhsWord] or rhsMask

  for v in 0..<vCount:
    let eqIdx = hCount + v
    let base = eqIdx * numWords
    if (colSegLen[v] and 1) == 0:
      matrix[base + (eqIdx shr 6)] = matrix[base + (eqIdx shr 6)] or (1'u64 shl (eqIdx and 63))
    if colSegParity[v] == 1:
      matrix[base + rhsWord] = matrix[base + rhsWord] or rhsMask

  for idx in 0..<cellCount:
    if grid[idx] != 2:
      let h = rowSegId[idx]
      let v = hCount + colSegId[idx]
      let hBase = h * numWords
      let vBase = v * numWords
      matrix[hBase + (v shr 6)] = matrix[hBase + (v shr 6)] or (1'u64 shl (v and 63))
      matrix[vBase + (h shr 6)] = matrix[vBase + (h shr 6)] or (1'u64 shl (h and 63))
```

Even-length runs set their diagonal bit because the variable cancels out on odd lengths. Each non-block cell links its horizontal run and vertical run once, keeping memory flat and dense.

**Bit-packed Gaussian elimination.** Reduces the matrix to upper-triangular form using an index permutation for constant-time row swaps.

```nim
  for col in 0..<totalVars:
    let wordIdx = col shr 6
    let bitMask = 1'u64 shl (col and 63)
    var pivot = -1
    for r in rank..<totalVars:
      if (matrix[rowOrder[r] * numWords + wordIdx] and bitMask) != 0'u64:
        pivot = r
        break
    if pivot == -1:
      continue
    swap(rowOrder[rank], rowOrder[pivot])
    let pivotBase = rowOrder[rank] * numWords
    pivotCol[rank] = col
    for r in (rank + 1)..<totalVars:
      let targetBase = rowOrder[r] * numWords
      if (matrix[targetBase + wordIdx] and bitMask) != 0'u64:
        for w in wordIdx..<numWords:
          matrix[targetBase + w] = matrix[targetBase + w] xor matrix[pivotBase + w]
    rank += 1
    if rank == totalVars:
      break
```

Columns without a pivot are skipped, leaving their free variables at `0`. Starting the XOR loop at `wordIdx` skips zero words already cleared by earlier pivots.

**Back-substitution and output.** Solves pivot variables from bottom to top, then outputs every cell's flip bit in buffered row writes.

```nim
  for r in countdown(rank - 1, 0):
    let pcol = pivotCol[r]
    let base = rowOrder[r] * numWords
    var acc = 0'u64
    for w in (pcol shr 6)..<numWords:
      acc = acc xor (matrix[base + w] and solutionBits[w])
    let rhsVal = (matrix[base + rhsWord] shr rhsBit) and 1'u64
    if (parity64(acc) xor rhsVal) != 0'u64:
      solutionBits[pcol shr 6] = solutionBits[pcol shr 6] or (1'u64 shl (pcol and 63))
```

Because bit `totalVars` is never set in `solutionBits`, the wordwise `and` excludes the right-hand side automatically. Each row is then reconstructed as `cellState xor rowBit xor colBit` and flushed in `1 shl 18` byte blocks.

## Complexity

Let `S = H + V` be the count of horizontal and vertical non-block runs, bounded by `n + m + 2 max(n, m)`.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(n m)` | `O(n m)` |
| Run labeling | `O(n m)` | `O(n m)` |
| Matrix build | `O(n m + S^2 / 64)` | `O(S^2 / 64)` |
| Gaussian elimination | `O(S^3 / 64)` | `O(S)` |
| Back-substitution | `O(S^2 / 64)` | `O(S / 64)` |
| Output write | `O(n m)` | `O(m + 2^18)` |

Matrix elimination dominates when `S` nears 1200, yet the packed array fits in about 182 KB.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(n m + S^3 / 64)` with `S <= 4 max(n, m)` |
| Space | `O(n m + S^2 / 64)` |

Solving directly on `n m` cells would cost `O((n m)^3 / 64)`. Run elimination cuts the unknown count from 90,000 to at most 1,200.
