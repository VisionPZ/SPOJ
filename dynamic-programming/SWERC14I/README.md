# SWERC14I — Safe Secret (SPOJ)

https://www.spoj.com/problems/SWERC14I/

## Problem

You receive a circular ring of `k` integers and `k` operator symbols (`+`, `-`, `*`, or `?`).
For each starting number, cut the ring right before it, drop the trailing symbol, replace every `?` with `+`, `-`, or `*`, and evaluate in any order.
Find each rotation's minimum and maximum values, drop their signs, and concatenate every pair of digit strings into one line.

The input has two lines.
The first line holds `k`.
The second line holds `2k` space-separated tokens: `n1 s1 n2 s2 ... nk sk`.

The output is one line holding the concatenated absolute minimum and absolute maximum for each starting position `0` through `k - 1`.

These limits bound every valid test case.

| Field | Value |
|---|---|
| `k` | `2` to `200` |
| Each number `ni` | `-9` to `9` |
| Each symbol `si` | `+`, `-`, `*`, or `?` |
| Reachable values | Signed 64-bit integer |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

Every reachable value fits in a signed 64-bit integer, so the DP never overflows.

Sample input:

```text
5
1 ? 5 + 0 ? -2 - -3 *
```

Sample output:

```text
914710203014163336
```

## Idea

Think of a ring of paper tiles where adjacent tiles merge into one larger tile until only one tile remains.
Instead of tracking every possible value of a segment, we store only its smallest and largest values.
We run one bottom-up interval dynamic program (DP, reusing solved sub-segments) over all `k` starting points at once, because rotations share the same shorter arcs.

A naive search tries all `3^m` symbol choices and all Catalan parenthesizations, which explodes exponentially even for `k = 20`.
Our DP evaluates each `(length, start, split)` triple once, so `k = 200` finishes in under 4 million steps.

## Why It Works

1. Any parenthesization of a segment splits it at one last operator into a left arc and a right arc.
2. Addition is monotonic: the smallest sum pairs both minimums, and the largest sum pairs both maximums.
3. Subtraction reverses the right arc: the smallest difference subtracts the right maximum from the left minimum, and the largest subtracts the right minimum from the left maximum.
4. Multiplication can flip signs when values are negative, so all four endpoint products determine the new extremes.
5. A wildcard `?` takes the best minimum and best maximum across `+`, `-`, and `*`.
6. Doubling the `symbols` array removes modular wrap-around when looking up the split operator.
7. Storing every arc twice—once indexed by `(startIdx, segLen)` and once by `(endIdx, segLen)`—keeps both inner-loop reads contiguous in memory.
8. Converting each signed result via two's-complement negation avoids signed overflow at `-2^63` (`low(int64)`).

Each operator combines left bounds `[aMin, aMax]` and right bounds `[bMin, bMax]` using these rules.

| Operator | Minimum candidate | Maximum candidate |
|---|---|---|
| `+` | `aMin + bMin` | `aMax + bMax` |
| `-` | `aMin - bMax` | `aMax - bMin` |
| `*` | `min(aMin*bMin, aMin*bMax, aMax*bMin, aMax*bMax)` | `max(aMin*bMin, aMin*bMax, aMax*bMin, aMax*bMax)` |
| `?` | Minimum over `+`, `-`, `*` | Maximum over `+`, `-`, `*` |

Every valid value of the parent segment lies between the resulting minimum and maximum.

On the sample ring `1 ? 5 + 0 ? -2 - -3 *`, segment `(start=0, length=3)` covers `1 ? 5 + 0`.
It splits at `leftLen = 1` into `[1, 1] ? [5, 5]` (giving `-4..6`) and at `leftLen = 2` into `[-4, 6] + [0, 0]` (giving `-4..6`).
The final length-5 answers across all five rotations appear below.

| Start | Cut sequence | Minimum | Maximum | Code |
|---|---|---|---|---|
| 0 | `1 ? 5 + 0 ? -2 - -3` | -9 | 14 | `914` |
| 1 | `5 + 0 ? -2 - -3 * 1` | -7 | 10 | `710` |
| 2 | `0 ? -2 - -3 * 1 ? 5` | -20 | 30 | `2030` |
| 3 | `-2 - -3 * 1 ? 5 + 0` | -14 | 16 | `1416` |
| 4 | `-3 * 1 ? 5 + 0 ? -2` | -33 | 36 | `3336` |

Concatenating the five codes produces `914710203014163336`.

## Code

Bulk input reader and table declarations:

```nim
const maxRingSize = 200
const strideSize = maxRingSize + 1
const tableSize = maxRingSize * strideSize
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48

var minFromStart: array[tableSize, int64]
var maxFromStart: array[tableSize, int64]
var minFromEnd: array[tableSize, int64]
var maxFromEnd: array[tableSize, int64]
var numbers: array[maxRingSize, int64]
var symbols: array[maxRingSize * 2, char]

proc readAllInput(): string =
  result = newStringOfCap(readChunkBytes)
  var chunk: array[readChunkBytes, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLen = result.len
    result.setLen(prevLen + bytesRead)
    copyMem(addr result[prevLen], addr chunk[0], bytesRead)
```

Four static flat arrays store every arc with zero heap allocation per test.
`readAllInput` reads stdin in `64 KiB` blocks so blank lines, tabs, and missing trailing newlines never break parsing.
Total table memory is about `1.3 MB`.

Hand token scanners and overflow-safe magnitude:

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  var isNegative = false
  if scanPos < dataLen and inputData[scanPos] == '-':
    isNegative = true
    inc(scanPos)
  elif scanPos < dataLen and inputData[scanPos] == '+':
    inc(scanPos)
  var value = 0
  while scanPos < dataLen:
    let digit = int(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + digit
    inc(scanPos)
  if isNegative:
    result = -value
  else:
    result = value

proc nextOp(inputData: string, scanPos: var int): char =
  let dataLen = inputData.len
  while scanPos < dataLen and inputData[scanPos] <= ' ':
    inc(scanPos)
  result = inputData[scanPos]
  inc(scanPos)

proc magnitude(val: int64): uint64 =
  if val < 0'i64:
    result = 0'u64 - cast[uint64](val)
  else:
    result = cast[uint64](val)
```

`nextInt` reads optional `-` or `+` signs and leading zeros without allocating strings.
`magnitude` casts through `uint64` so negating `-9223372036854775808` never overflows.
Each token takes `O(1)` time per character.

Core cyclic interval DP with dual start/end tables:

```nim
proc solveRing(ringSize: int) =
  for startIdx in 0 ..< ringSize:
    let baseIdx = startIdx * strideSize + 1
    let val = numbers[startIdx]
    minFromStart[baseIdx] = val
    maxFromStart[baseIdx] = val
    minFromEnd[baseIdx] = val
    maxFromEnd[baseIdx] = val

  for segLen in 2 .. ringSize:
    for startIdx in 0 ..< ringSize:
      var endIdx = startIdx + segLen - 1
      if endIdx >= ringSize:
        endIdx = endIdx - ringSize
      let leftRow = startIdx * strideSize
      let rightRow = endIdx * strideSize
      var bestMin = high(int64)
      var bestMax = low(int64)
      for leftLen in 1 ..< segLen:
        let rightLen = segLen - leftLen
        let leftMin = minFromStart[leftRow + leftLen]
        let leftMax = maxFromStart[leftRow + leftLen]
        let rightMin = minFromEnd[rightRow + rightLen]
        let rightMax = maxFromEnd[rightRow + rightLen]
        let sym = symbols[startIdx + leftLen - 1]
```

`segLen` grows from `2` to `ringSize`, and `leftLen` splits each arc into shorter arcs already solved.
Using `minFromStart` for the left arc and `minFromEnd` for the right arc keeps both scans sequential along flat rows.
Initializing `bestMin` to `high(int64)` and `bestMax` to `low(int64)` avoids assuming any value is zero.

Operator transition and buffered output flush:

```nim
      let leftTarget = leftRow + segLen
      let rightTarget = rightRow + segLen
      minFromStart[leftTarget] = bestMin
      maxFromStart[leftTarget] = bestMax
      minFromEnd[rightTarget] = bestMin
      maxFromEnd[rightTarget] = bestMax

proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let ringSize = nextInt(inputData, scanPos)
  for ringIdx in 0 ..< ringSize:
    numbers[ringIdx] = int64(nextInt(inputData, scanPos))
    let sym = nextOp(inputData, scanPos)
    symbols[ringIdx] = sym
    symbols[ringIdx + ringSize] = sym

  solveRing(ringSize)

  var outputBuffer = newStringOfCap(flushBlockBytes)
  for startIdx in 0 ..< ringSize:
    let finalIdx = startIdx * strideSize + ringSize
    outputBuffer.add($magnitude(minFromStart[finalIdx]))
    outputBuffer.add($magnitude(maxFromStart[finalIdx]))
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  outputBuffer.add('\n')
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

main()
```

Each completed arc writes into both start-indexed and end-indexed slots in `O(1)` time.
`outputBuffer` accumulates digits and flushes in `256 KiB` blocks with one final write at exit.
Doubling `symbols` at read time avoids modulo inside the inner split loop.

## Complexity

The table below lists time and memory per phase for a ring of size `k`.

| Phase | Time | Space |
|---|---|---|
| Bulk input and parsing | `O(k)` | `O(k)` |
| Cyclic interval DP | `O(k^3)` | `O(k^2)` |
| Output formatting | `O(k)` | `O(1)` |
| Total | `O(k^3)` | `O(k^2)` |

The inner loop executes `k * k * (k - 1) / 2` splits, which is `3,980,000` iterations when `k = 200`.
Running a separate linear DP for every rotation would cost about 67 times more work, and brute-force evaluation would take exponential time.
One shared cyclic table keeps both runtime and memory small.
