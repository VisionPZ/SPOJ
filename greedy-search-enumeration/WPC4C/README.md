# WPC4C — Shortcut (SPOJ)

Problem URL: https://www.spoj.com/problems/WPC4C/

## Problem

You get `T` rectangular paper sheets of integer height `x` and width `y`. Cut the largest-area integer rectangle with ratio `height / width` in `[0.8, 1.25]` and one power-of-2 side. Break area ties by picking the larger height.

### Input

- Line 1 holds the integer `T`.
- Each of the next `T` lines holds two integers `x` and `y`.

### Output

Print `T` lines, each containing the chosen height and width separated by one space.

This table lists the stated constraints and judge limits.

| Item | Value |
| --- | --- |
| Test count `T` | `1 <= T <= 50` |
| Sheet dimensions `x, y` | `1 <= x, y <= 10^9` |
| Aspect ratio | `0.8 <= height / width <= 1.25` |
| Power-of-2 rule | `height = 2^k` or `width = 2^k` for integer `k >= 0` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

All sheet dimensions are positive integers, so `(1, 1)` is always a valid cut.

### Sample

Input:

```text
2
2 1
2 2
```

Output:

```text
1 1
2 2
```

## Idea

Think of trying every standard paper size where one edge doubles each step. At most 30 powers of 2 fit inside `10^9`, so testing both orientations checks every valid candidate fast.

For each power-of-2 side `fixedSide`, cross-multiply to enforce `4/5 <= height/width <= 5/4` without floating-point math. Pick the largest fitting partner side, compute the area, and keep the best `(area, height)` pair.

Checking every `(height, width)` pair takes `O(x * y)` time, while iterating powers of 2 takes `O(log x + log y)` steps per sheet.

## Why It Works

1. The bounds `0.8 <= h / w <= 1.25` equal the exact integer inequalities `4 * w <= 5 * h` and `4 * h <= 5 * w`.
2. Any valid cut fixes either `h = 2^k <= x` or `w = 2^k <= y` for some integer `k >= 0`.
3. When `h` is fixed, the largest valid `w` is `min(y, floor(5 * h / 4))`, which maximizes `h * w`.
4. A fixed `h` has a valid `w` if and only if that largest `w` satisfies `w >= 1` and `4 * h <= 5 * w`.
5. When `w` is fixed, the largest valid `h` is `min(x, floor(5 * w / 4))`, which maximizes both `h * w` and the tie-breaker `h`.
6. Comparing `(candArea, candHeight)` across every power of 2 up to `x` and `y` finds the exact optimum.

This table links each formula term to its role.

| Expression | Role |
| --- | --- |
| `ratioNumerator = 5`, `ratioDenominator = 4` | Exact fraction form of `1.25` and reciprocal of `0.8` |
| `scaledLimit = (fixedSide * 5) div 4` | Largest integer partner allowed by the ratio bound |
| `candWidth = min(scaledLimit, sheetWidth)` | Largest fitting width when height equals `fixedSide` |
| `fixedSide * 4 <= candWidth * 5` | Exact integer check for the lower ratio bound `0.8` |
| `candArea = candHeight * candWidth` | Cut area stored in signed 64-bit integer arithmetic |

This trace shows why checking smaller powers of 2 and both orientations matters.

```text
=== Sheet (8, 6) ===
  height=2^k=4, maxW=5, valid=True, area=20
  height=2^k=8, maxW=6, valid=False, area=0
  width=2^k=2, maxH=2, valid=True, area=4
  width=2^k=4, maxH=5, valid=True, area=20
  best=(5, 4), area=20 (oracle=(5, 4))
=== Sheet (5, 5) ===
  height=2^k=2, maxW=2, valid=True, area=4
  height=2^k=4, maxW=5, valid=True, area=20
  width=2^k=2, maxH=2, valid=True, area=4
  width=2^k=4, maxH=5, valid=True, area=20
  best=(5, 4), area=20 (oracle=(5, 4))
=== Sheet (10, 8) ===
  height=2^k=4, maxW=5, valid=True, area=20
  height=2^k=8, maxW=8, valid=True, area=64
  width=2^k=4, maxH=5, valid=True, area=20
  width=2^k=8, maxH=10, valid=True, area=80
  best=(10, 8), area=80 (oracle=(10, 8))
```

On `(8, 6)`, height `8` fails the ratio check, so the loop falls back to `4`. All products fit comfortably inside signed `int64` because `536870912 * 671088640 = 360287970189639680`.

## Code

Each block below comes verbatim from `solution.nim`.

Constants configure buffered input and output plus exact integer ratio bounds.

```nim
const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  firstDigitCode = 48
  lastDigitCode = 57
  ratioNumerator = 5'i64
  ratioDenominator = 4'i64
```

This keeps every ratio comparison free of floating-point rounding. It runs in `O(1)`.

The input reader pulls stdin in 256 KiB chunks into one string buffer.

```nim
proc readAllInput(): string =
  var capacity = readChunkBytes
  var inputData = newString(capacity)
  var totalBytes = 0
  while true:
    if totalBytes + readChunkBytes > capacity:
      capacity = capacity * 2
      inputData.setLen(capacity)
    let bytesRead = stdin.readBuffer(addr inputData[totalBytes], readChunkBytes)
    if bytesRead <= 0:
      break
    totalBytes = totalBytes + bytesRead
  inputData.setLen(totalBytes)
  result = inputData
```

Reading once avoids per-line syscall overhead on irregular whitespace. Total cost is linear in input bytes.

The digit scanner parses non-negative 64-bit integers directly from `inputData`.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value: int64 = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * 10 + int64(code - firstDigitCode)
    inc scanPos
  result = value
```

It skips blank lines, tabs, spaces, and `CRLF` endings cleanly. It visits each input byte once.

Buffered output collects lines and flushes in 256 KiB blocks.

```nim
proc appendPair(outputBuffer: var string, heightValue, widthValue: int64) =
  outputBuffer.add($heightValue)
  outputBuffer.add(' ')
  outputBuffer.add($widthValue)
  outputBuffer.add('\n')
  if outputBuffer.len >= flushBlockBytes:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)

proc flushBuffer(outputBuffer: var string) =
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
    outputBuffer.setLen(0)
```

Clearing with `setLen(0)` reuses memory instead of reallocating strings. Total cost is linear in output bytes.

The candidate updater applies area maximization with maximal-height tie-breaking.

```nim
proc considerCandidate(candHeight, candWidth: int64,
                       bestArea, bestHeight, bestWidth: var int64) =
  let candArea = candHeight * candWidth
  if candArea > bestArea or (candArea == bestArea and candHeight > bestHeight):
    bestArea = candArea
    bestHeight = candHeight
    bestWidth = candWidth
```

Using `int64` prevents 32-bit overflow when area exceeds `2^31 - 1`. Each update takes `O(1)`.

The search function checks every power of 2 for both height and width.

```nim
proc findBestCut(sheetHeight, sheetWidth: int64,
                 bestHeight, bestWidth: var int64) =
  var bestArea: int64 = 0
  bestHeight = 0
  bestWidth = 0
  var fixedSide: int64 = 1
  while fixedSide <= sheetHeight:
    let scaledLimit = (fixedSide * ratioNumerator) div ratioDenominator
    let candWidth = if scaledLimit < sheetWidth: scaledLimit else: sheetWidth
    if candWidth >= 1 and fixedSide * ratioDenominator <= candWidth * ratioNumerator:
      considerCandidate(fixedSide, candWidth, bestArea, bestHeight, bestWidth)
    if fixedSide > sheetHeight div 2:
      break
    fixedSide = fixedSide shl 1
  fixedSide = 1
  while fixedSide <= sheetWidth:
    let scaledLimit = (fixedSide * ratioNumerator) div ratioDenominator
    let candHeight = if scaledLimit < sheetHeight: scaledLimit else: sheetHeight
    if candHeight >= 1 and fixedSide * ratioDenominator <= candHeight * ratioNumerator:
      considerCandidate(candHeight, fixedSide, bestArea, bestHeight, bestWidth)
    if fixedSide > sheetWidth div 2:
      break
    fixedSide = fixedSide shl 1
```

Checking `fixedSide > sheetHeight div 2` stops doubling before any shift overflow. Both loops run at most 30 iterations for `x, y <= 10^9`.

The driver reads `T`, solves each sheet independently, and flushes output once.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = nextInt64(inputData, scanPos)
  var outputBuffer = newStringOfCap(flushBlockBytes)
  var bestHeight: int64 = 0
  var bestWidth: int64 = 0
  var caseIdx: int64 = 0
  while caseIdx < testCount:
    let sheetHeight = nextInt64(inputData, scanPos)
    let sheetWidth = nextInt64(inputData, scanPos)
    findBestCut(sheetHeight, sheetWidth, bestHeight, bestWidth)
    appendPair(outputBuffer, bestHeight, bestWidth)
    inc caseIdx
  flushBuffer(outputBuffer)

solve()
```

Resetting `bestArea` inside `findBestCut` prevents state leaking across test cases. Total time scales with `T * log(max(x, y))`.

## Complexity

This table summarizes time and space cost per phase.

| Phase | Time | Space |
| --- | --- | --- |
| Read and parse input | `O(B_in)` | `O(B_in)` |
| Power-of-2 search per case | `O(log x + log y)` | `O(1)` |
| Buffered output | `O(B_out)` | `O(min(B_out, 256 KiB))` |
| Total | `O(B_in + B_out + T * (log x + log y))` | `O(B_in + min(B_out, 256 KiB))` |

Here `B_in` and `B_out` are the input and output byte counts. Brute-forcing all `(height, width)` pairs takes `O(x * y)` per sheet, which reaches `10^18` steps at the limit.
