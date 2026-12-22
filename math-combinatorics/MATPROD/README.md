# MATPROD — Symmetric matrix (SPOJ)

https://www.spoj.com/problems/MATPROD/

## Problem

Given a symmetric `N x N` integer matrix `m`, pick `K` indices `i1, ..., iK` from `1` to `N` with repeats allowed. For each `K`-tuple, multiply all `K * (K - 1) / 2` entries `m[ia][ib]` where `a < b`, then sum those products over all `N^K` tuples. Print the non-negative remainder modulo `1000000007`.

Input starts with `N` and `K`. Then come `N` rows of `N` integers each. Output is a single integer followed by a newline.

This table lists the problem bounds and judge limits.

| Item | Value |
| --- | --- |
| Matrix size `N` | `2 <= N <= 100` |
| Tuple length `K` | `2 <= K <= 5` |
| Entry value `m[i][j]` | `-10 <= m[i][j] <= 10` (`m[i][j] = m[j][i]`) |
| Modulus | `1000000007` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The raw sum can reach `10^20` in magnitude and can be negative, so the answer needs 64-bit math and sign normalization.

Sample input:

```text
4 5
-4 -3 -4 2
-3 -6 1 -8
-4 1 -10 -6
2 -8 -6 0
```

Sample output:

```text
308822466
```

## Idea

Checking all `N^K` ordered tuples repeats the same product up to `K!` times, like weighing every arrangement of the same basket of fruit. Because `m` is symmetric, sorting the indices into non-decreasing order (`idxA <= idxB <= ...`) computes each basket once and multiplies it by its permutation count (multinomial coefficient).

Precomputing partial row products (`pairProd` and `tripleProd`) collapses the innermost loop into a short `int16` dot product. That shrinks `K = 5` at `N = 100` from `10^10` products to about `9.2 * 10^7` tiny integer multiply-adds.

## Why It Works

1. Swapping two indices in a `K`-tuple keeps the product unchanged because `m[i][j] = m[j][i]` and multiplication commutes.
2. Every non-decreasing tuple represents `K! / (c1! * c2! * ... * cr!)` ordered tuples, where `c1, ..., cr` are the frequencies of its distinct indices.
3. For `K = 5` with `idxA <= idxB <= idxC <= idxD`, every strictly larger `idxE > idxD` is distinct from the first four indices, so its multiplicity is always `5 * multABCD`.
4. When `idxE == idxD`, the run length of `idxD` increases from `runEq` to `runEq + 1`, so its multiplicity becomes `(5 * multABCD) div (runEq + 1)`.
5. Splitting `idxE > idxD` from `idxE == idxD` removes all branching from the innermost loop and lets the compiler pack `int16` multiply-adds into wide registers.
6. Every entry satisfies `|m[i][j]| <= 10`, so `pairProd` stays within `[-100, 100]` and `tripleProd` stays within `[-1000, 1000]`. Both fit in `int16`.
7. The inner dot product `sumE` sums at most `100` products bounded by `10^4`, so it stays within `[-10^6, 10^6]` and fits in `int32`.
8. Accumulating `sumD` in `int64` stays below `1.2 * 10^16`, far inside signed 64-bit bounds, so one `mod 1000000007` per triple suffices.

This table defines each term in the `K = 5` decomposition.

| Term | Meaning |
| --- | --- |
| `pairProd[colIdx]` | `matrix[idxA][colIdx] * matrix[idxB][colIdx]` for `colIdx >= idxB` |
| `tripleProd[colIdx]` | `pairProd[colIdx] * matrix[idxC][colIdx]` for `colIdx >= idxC` |
| `prodABCD` | Product of all six entries among `idxA`, `idxB`, `idxC`, `idxD` |
| `runEq` | Count of indices in `(idxA, idxB, idxC, idxD)` equal to `idxD` |
| `multGt` | Permutation count when `idxE > idxD`, equal to `5 * multABCD` |
| `multEq` | Permutation count when `idxE == idxD`, equal to `multGt div (runEq + 1)` |
| `sumE` | Dot product of `tripleProd[idxE]` and `matrix[idxD][idxE]` for `idxE > idxD` |

Each partial product carries all shared factors into the next loop level.

Worked trace for `N = 2, K = 5` with `m = [[1, -2], [-2, 3]]`:

```text
(0, 0, 0, 0, 0) mult= 1 prod=     1 contrib=      1
(0, 0, 0, 0, 1) mult= 5 prod=    16 contrib=     80
(0, 0, 0, 1, 1) mult=10 prod=   192 contrib=   1920
(0, 0, 1, 1, 1) mult=10 prod=  1728 contrib=  17280
(0, 1, 1, 1, 1) mult= 5 prod= 11664 contrib=  58320
(1, 1, 1, 1, 1) mult= 1 prod= 59049 contrib=  59049
total = 136650, remainder mod 1000000007 = 136650
```

For the sample input (`N = 4, K = 5`), the raw sum equals `18308822592`, whose remainder modulo `1000000007` is `308822466`.

## Code

Global constants and arrays fix memory layout and remove per-call heap allocations.

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  maxMatrixSize = 100
  inputBufSize = 1 shl 18
  outputBufSize = 1 shl 18
  flushMargin = 32
  firstDigitCode = 48
  modValue = 1000000007'i64
```

Compiler pragmas drop bounds checks and enable C-level speed flags. Storing `matrix`, `pairProd`, and `tripleProd` as `int16` arrays shrinks working memory to ~20 KiB so everything stays inside L1 cache.

The input scanner reads stdin in 256 KiB blocks and handles optional minus or plus signs without string allocations.

```nim
proc readNextInt(parsed: var int): bool =
  var ch = '\0'
  while true:
    if not nextByte(ch):
      return false
    if ch > ' ':
      break
  var isNeg = false
  if ch == '-':
    isNeg = true
    if not nextByte(ch):
      return false
  elif ch == '+':
    if not nextByte(ch):
      return false
  var acc = 0
  while ch >= '0' and ch <= '9':
    acc = acc * 10 + (ord(ch) - firstDigitCode)
    if not nextByte(ch):
      break
  if isNeg:
    acc = -acc
  parsed = acc
  return true
```

Checking for `'-'` prevents the scanner from skipping negative signs in matrix entries. Checking `nextByte` on every character handles inputs that lack a trailing newline.

The output writer formats the non-negative remainder into a 256 KiB buffer before flushing to stdout.

```nim
proc writeAnswer(value: int64) =
  if outputPos + flushMargin > outputBufSize:
    flushOutput()
  if value == 0'i64:
    outputBuf[outputPos] = '0'
    inc outputPos
    outputBuf[outputPos] = '\n'
    inc outputPos
    return
  var revDigits: array[24, char]
  var digitCount = 0
  var rem = value
  while rem > 0'i64:
    let quot = rem div 10'i64
    revDigits[digitCount] = char(firstDigitCode + int(rem - quot * 10'i64))
    inc digitCount
    rem = quot
  while digitCount > 0:
    dec digitCount
    outputBuf[outputPos] = revDigits[digitCount]
    inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Special-casing zero avoids printing an empty line when the remainder equals `0`.

The `K = 2` and `K = 3` solvers handle small tuple lengths directly in `O(N^2)` and `O(N^3 / 6)`.

```nim
proc solveForTwo(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in 0 ..< size:
      total += int64(matrix[idxA][idxB])
  total = total mod modValue
  if total < 0:
    total += modValue
  result = total
```

Adding `modValue` when `total < 0` corrects negative remainders from Nim's truncated `mod` operator.

The `K = 4` solver precomputes `pairProd` and accumulates `idxD > idxC` separately from `idxD == idxC`.

```nim
proc solveForFour(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in idxA ..< size:
      let prodAB = int32(matrix[idxA][idxB])
      for colIdx in idxB ..< size:
        pairProd[colIdx] = matrix[idxA][colIdx] * matrix[idxB][colIdx]
      let multAB = if idxA == idxB: 1 else: 2
      var sumC: int64 = 0
      for idxC in idxB ..< size:
        let prodABC = int64(prodAB * int32(pairProd[idxC]))
        let multABC = if idxC == idxB: (if idxB == idxA: 1 else: 3) else: (multAB * 3)
        let runEq = if idxC == idxB: (if idxB == idxA: 3 else: 2) else: 1
        let multGt = multABC * 4
        let multEq = multGt div (runEq + 1)
        var sumD: int32 = 0
        for idxD in idxC + 1 ..< size:
          sumD += int32(pairProd[idxD]) * int32(matrix[idxC][idxD])
        sumC += prodABC * (int64(multGt) * int64(sumD) + int64(multEq) * int64(pairProd[idxC]) * int64(matrix[idxC][idxC]))
      total = (total + sumC) mod modValue
  if total < 0:
    total += modValue
  result = total
```

Using `pairProd[idxD] * matrix[idxC][idxD]` computes `m[a][d] * m[b][d] * m[c][d]` in one multiply.

The `K = 5` solver extends that pattern one level deeper with `tripleProd` and an `int32` inner dot product.

```nim
proc solveForFive(size: int): int64 =
  var total: int64 = 0
  for idxA in 0 ..< size:
    for idxB in idxA ..< size:
      let prodAB = int32(matrix[idxA][idxB])
      for colIdx in idxB ..< size:
        pairProd[colIdx] = matrix[idxA][colIdx] * matrix[idxB][colIdx]
      let multAB = if idxA == idxB: 1 else: 2
      for idxC in idxB ..< size:
        let prodABC = prodAB * int32(pairProd[idxC])
        for colIdx in idxC ..< size:
          tripleProd[colIdx] = pairProd[colIdx] * matrix[idxC][colIdx]
        let multABC = if idxC == idxB: (if idxB == idxA: 1 else: 3) else: (multAB * 3)
        var sumD: int64 = 0
        for idxD in idxC ..< size:
          let prodABCD = int64(prodABC * int32(tripleProd[idxD]))
          let runEq = if idxD == idxC: (if idxC == idxB: (if idxB == idxA: 4 else: 3) else: 2) else: 1
          let multABCD = (multABC * 4) div runEq
          let multGt = multABCD * 5
          let multEq = multGt div (runEq + 1)
          var sumE: int32 = 0
          for idxE in idxD + 1 ..< size:
            sumE += int32(tripleProd[idxE]) * int32(matrix[idxD][idxE])
          sumD += prodABCD * (int64(multGt) * int64(sumE) + int64(multEq) * int64(tripleProd[idxD]) * int64(matrix[idxD][idxD]))
        total = (total + sumD) mod modValue
  if total < 0:
    total += modValue
  result = total
```

Computing `multGt` and `multEq` outside the `idxE` loop removes every conditional branch from the innermost loop. Accumulating `sumD` in `int64` defers the modulo until the end of each `idxC` iteration.

## Complexity

This table gives the time and space cost by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read `N x N` matrix | `O(N^2)` | `O(N^2)` (`20 KiB` for `matrix`) |
| Solve `K = 2` | `O(N^2)` | `O(1)` |
| Solve `K = 3` | `O(N^3 / 6)` | `O(1)` |
| Solve `K = 4` | `O(N^4 / 24)` | `O(N)` (`pairProd`) |
| Solve `K = 5` | `O(N^5 / 120)` | `O(N)` (`pairProd`, `tripleProd`) |
| Write answer | `O(log MOD)` | `O(1)` |
| Total | `O(N^K / K!)` | `O(N^2)` plus fixed I/O buffers |

For `N = 100, K = 5`, the solver visits `C(104, 5) = 91,962,520` non-decreasing tuples instead of `10^10` ordered tuples, a `108x` reduction in work.

Using symmetry and `int16` partial products keeps the entire working set in L1 cache and cuts `K = 5` down to one tight dot-product loop.
