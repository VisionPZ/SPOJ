# ITRIX_E — THE BLACK AND WHITE QUEENS (SPOJ)

https://www.spoj.com/problems/ITRIX_E/

## Problem

Given an `M × N` board with `M ≤ N`, count ordered placements of a black and a white queen. The two queens must not attack each other. Two queens attack when they share a row, a column, or a diagonal.

Input starts with `t`, the number of test cases. Each following line holds two integers `M` and `N` separated by spaces. Output prints one count per line.

The table below lists the problem constraints and judge limits.

| Item | Limit |
| :--- | :--- |
| Test cases `t` | `t ≤ 10000` |
| Board sides `M, N` | `2 ≤ M ≤ N ≤ 10^10` |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

Answers reach `40` decimal digits at `M = N = 10^10`, which exceeds both `uint64` and `uint128`.

Sample input:

```text
3
5 5
3 4
2 2
```

Sample output:

```text
280
40
0
```

## Idea

Think of the board as a guest list where you subtract forbidden pairs instead of checking every pair one by one. A closed-form count takes total ordered pairs and removes row, column, and diagonal attacks in `O(1)` arithmetic steps per case. Checking squares directly needs `O(M² · N²)` time, which fails instantly at `10^10`.

Exact division by three happens before multiplying, and fixed-size base-`10^9` arithmetic keeps all `40` digits exact.

## Why It Works

1. An `M × N` board with `M ≤ N` holds `M · N · (M · N - 1)` ordered pairs of distinct squares.
2. Same-row attacks contribute `M · N · (N - 1)` ordered pairs, and same-column attacks contribute `N · M · (M - 1)`.
3. Subtracting rows and columns leaves `M · N · (M - 1) · (N - 1)`.
4. One diagonal direction contains two diagonals of each length `1 .. M - 1` and `N - M + 1` diagonals of length `M`.
5. Summing `k*(k-1)` over diagonal lengths removes `2*M*(M-1)*(3N-M-1)/3` attacking pairs across both directions.
6. Combining all terms gives `M*(M-1)*(3N*(N-3)+2M+2)/3`. This integer is non-negative for `2≤M≤N` and `N≥3`.

The table below lists each term in the closed form.

| Term | Formula | Role |
| :--- | :--- | :--- |
| Total pairs | `M · N · (M · N - 1)` | all ordered distinct placements |
| Row attacks | `M · N · (N - 1)` | pairs sharing a horizontal line |
| Column attacks | `N · M · (M - 1)` | pairs sharing a vertical line |
| Diagonal attacks | `2 · M · (M - 1) · (3N - M - 1) / 3` | pairs on main and anti-diagonals |
| Remaining factor | `3N · (N - 3) + 2M + 2` | non-negative for every `N ≥ 3` |

When `M mod 3` is `0`, `3` divides `M`. When `M mod 3` is `1`, `3` divides `M - 1`. When `M mod 3` is `2`, `3` divides `M+1`, giving `N*(N-3) + 2*((M+1)/3)`.

Worked example (`M = 3`, `N = 4`):

- Total ordered pairs: `3 · 4 · 11 = 132`.
- Row attacks: `3 · 4 · 3 = 36`, column attacks: `4 · 3 · 2 = 24`.
- Diagonal attacks: `2 · 3 · 2 · (12 - 3 - 1) / 3 = 32`.
- Non-attacking count: `132 - 36 - 24 - 32 = 40`.
- Factored check: `(3/3)*2*(3*4*1+2*3+2) = 1*2*20 = 40`.

At the upper limit `M = N = 10^10`, the exact answer is `9999999996666666666966666666660000000000` (`40` digits).

## Code

Each block below comes verbatim from `solution.nim`.

Bulk input reader copies raw bytes from standard input in `65536`-byte chunks:

```nim
proc readInput(): string =
  var chunk = newString(inputChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], inputChunkBytes)
    if bytesRead <= 0:
      break
    let previousLength = result.len
    result.setLen(previousLength + bytesRead)
    copyMem(addr result[previousLength], addr chunk[0], bytesRead)
```

Chunked reads handle CRLF endings, blank lines, and missing trailing newlines in linear time.

Integer scanner skips whitespace and parses unsigned `64`-bit integers without allocating substrings:

```nim
proc nextUint64(buffer: string, scanPos: var int): uint64 =
  let totalLength = buffer.len
  while scanPos < totalLength and buffer[scanPos] <= ' ':
    inc scanPos
  var value = 0'u64
  while scanPos < totalLength:
    let digitCode = ord(buffer[scanPos]) - zeroDigitCode
    if digitCode < 0 or digitCode > 9:
      break
    value = value * 10'u64 + uint64(digitCode)
    inc scanPos
  result = value
```

Advancing `scanPos` across control bytes avoids token allocation and ignores leading zeros.

Base-`10^9` multiplication accumulates products in `uint64` before carrying once:

```nim
proc mulBig(left, right: BigUint): BigUint =
  if left.limbCount == 0 or right.limbCount == 0:
    return
  var accum: array[maxLimbs, uint64]
  for leftIndex in 0 ..< left.limbCount:
    let leftDigit = uint64(left.limbs[leftIndex])
    if leftDigit == 0'u64:
      continue
    for rightIndex in 0 ..< right.limbCount:
      accum[leftIndex + rightIndex] += leftDigit * uint64(right.limbs[rightIndex])
  let upperBound = left.limbCount + right.limbCount - 1
  var carry = 0'u64
  var limbIndex = 0
  while limbIndex < upperBound or carry > 0'u64:
    let combined = accum[limbIndex] + carry
    result.limbs[limbIndex] = uint32(combined mod limbBase)
    carry = combined div limbBase
    inc limbIndex
  while limbIndex > 0 and result.limbs[limbIndex - 1] == 0'u32:
    dec limbIndex
  result.limbCount = limbIndex
```

Each limb product stays below `10^18`, so summing up to five products never overflows `uint64`.

The solver normalizes the smaller side first and cancels the factor of `3` before multiplying:

```nim
proc solveCase(rowInput, colInput: uint64): BigUint =
  var shortSide = rowInput
  var longSide = colInput
  if shortSide > longSide:
    let savedSide = shortSide
    shortSide = longSide
    longSide = savedSide
  if shortSide <= 1'u64 or longSide <= 2'u64:
    return
  let longMinusThree = fromUint64(longSide - 3'u64)
  let longProduct = mulBig(fromUint64(longSide), longMinusThree)
  let shortRem = shortSide mod 3'u64
  if shortRem == 2'u64:
    let factorOne = fromUint64(shortSide)
    let factorTwo = fromUint64(shortSide - 1'u64)
    let thirdPlus = (shortSide div 3'u64) + 1'u64
    let tail = mulSmall(fromUint64(thirdPlus), 2'u64)
    let factorThree = addBig(longProduct, tail)
    return mulBig(mulBig(factorOne, factorTwo), factorThree)
  let factorOne = if shortRem == 0'u64: fromUint64(shortSide div 3'u64) else: fromUint64(shortSide)
  let factorTwo = if shortRem == 0'u64: fromUint64(shortSide - 1'u64) else: fromUint64((shortSide - 1'u64) div 3'u64)
  let tail = addSmall(mulSmall(fromUint64(shortSide), 2'u64), 2'u64)
  let factorThree = addBig(mulSmall(longProduct, 3'u64), tail)
  result = mulBig(mulBig(factorOne, factorTwo), factorThree)
```

Guard checks return zero for `shortSide <= 1` or `longSide <= 2`, so `longSide - 3` never underflows.

Buffered decimal output formats the top limb without leading zeros and pads each lower limb to nine digits:

```nim
proc appendBigUint(outputBuffer: var string, outputPos: var int, value: BigUint) =
  if value.limbCount == 0:
    outputBuffer[outputPos] = '0'
    inc outputPos
    return
  var digitStack: array[limbDigits, char]
  var topLimb = value.limbs[value.limbCount - 1]
  var topLen = 0
  while topLimb > 0'u32:
    digitStack[topLen] = char(zeroDigitCode + int(topLimb mod 10'u32))
    topLimb = topLimb div 10'u32
    inc topLen
  while topLen > 0:
    dec topLen
    outputBuffer[outputPos] = digitStack[topLen]
    inc outputPos
  for limbIndex in countdown(value.limbCount - 2, 0):
    var chunk = value.limbs[limbIndex]
    for slot in countdown(limbDigits - 1, 0):
      digitStack[slot] = char(zeroDigitCode + int(chunk mod 10'u32))
      chunk = chunk div 10'u32
    for slot in 0 ..< limbDigits:
      outputBuffer[outputPos] = digitStack[slot]
      inc outputPos
```

Writing directly into `outputBuffer` and flushing at `262144` bytes keeps output writes minimal.

## Complexity

Let `t` be the number of test cases, `B` the input byte count, and `L = 12` the fixed limb array length.

The table below summarizes time and space cost per phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Per-case closed form | `O(L²)` = `O(1)` | `O(L)` = `O(1)` |
| Buffered output write | `O(t · L)` = `O(t)` | `O(1)` |
| Total | `O(B + t)` | `O(B)` |

Checking all pairs of squares takes `O(M² · N²)` time per case, while the closed form finishes each case in constant work.
