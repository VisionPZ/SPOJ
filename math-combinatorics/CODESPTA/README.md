# CODESPTA - 2s Complement (SPOJ)

<https://www.spoj.com/problems/CODESPTA/>

## Problem

Given a signed 32-bit range `[A, B]`, count all `1` bits written across every integer from `A` through `B` in 32-bit two's complement form.

Input begins with `T`, the number of test cases. Each of the next `T` lines holds two integers `A` and `B`. Print one total per line.

The table below lists the input bounds and judge limits.

| Item | Limit |
|---|---|
| Test cases `T` | not capped in statement (suite uses `T <= 1000`) |
| Lower bound `A` | `-2^31 <= A <= B` |
| Upper bound `B` | `A <= B <= 2^31 - 1` |
| Bit width | `32` bits (two's complement) |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source cap | `50000 B` |

The range can cover all `2^32` signed 32-bit integers, so the answer reaches `2^36 = 68719476736`.

Sample input:

```
3
-2 0
-3 4
-1 4
```

Sample output:

```
63
99
37
```

## Idea

Treat each bit column like a blinking light that repeats on a fixed power-of-two schedule. Map every signed 32-bit value to its unsigned 32-bit pattern, then count `1` bits column by column for prefixes `[0, n]`.

That prefix function runs in 32 fixed steps per bound using shifts and masks. Walking every integer in `[A, B]` visits up to `2^32` numbers per query, which times out fast.

Prefix subtraction over the 32 columns turns a multi-billion step loop into constant-time arithmetic.

## Why It Works

1. Two's complement maps `x >= 0` to `x` and `x < 0` to `x + 2^32`.
2. Non-negative ranges stay contiguous in `[0, 2^31 - 1]`. Negative ranges stay contiguous in `[2^31, 2^32 - 1]`.
3. A range crossing zero splits cleanly into `[A, -1]` and `[0, B]`.
4. Across all `2^32` 32-bit patterns, every bit is `1` half the time. The total number of `1` bits is `32 * 2^31 = 68719476736`.
5. In column `bitIndex` (starting from `0`), `0` and `1` alternate in blocks of `halfPeriod = 2^bitIndex`.
6. Among the first `totalCount = n + 1` integers, full cycles add `floor(totalCount / 2^(bitIndex + 1)) * 2^bitIndex` ones.
7. The partial cycle of length `remainder = totalCount mod 2^(bitIndex + 1)` adds `max(0, remainder - halfPeriod)` ones.
8. Using `uint64` prevents overflow at `n = 2^32 - 1`, where `totalCount = 2^32` and the total reaches `2^36`.

The table below lists each formula used by the program.

| Term | Formula |
|---|---|
| Unsigned map for negative `x` | `x + 2^32` |
| Full-word ones | `32 * 2^31 = 68719476736` |
| Cycle count at `bitIndex` | `totalCount shr (bitIndex + 1)` |
| Remainder at `bitIndex` | `totalCount and ((2 * halfPeriod) - 1)` |
| Extra ones in remainder | `max(0, remainder - halfPeriod)` |
| Range `[A, B]` with `A < 0 <= B` | `fullWordOnes - countOnesUpTo(uA - 1) + countOnesUpTo(B)` |

Every formula runs with exact unsigned 64-bit integer arithmetic and no division instruction.

For the sample `-3 4`, split the range into `[-3, -1]` and `[0, 4]`. On `[0, 4]`, `totalCount = 5`:

- Bit `0` (`halfPeriod = 1`): `2` full cycles (`2` ones), remainder `1` (`0` extra), total `2`.
- Bit `1` (`halfPeriod = 2`): `1` full cycle (`2` ones), remainder `1` (`0` extra), total `2`.
- Bit `2` (`halfPeriod = 4`): `0` full cycles (`0` ones), remainder `5` (`1` extra), total `1`.
- Bits `3 .. 31`: `0` ones.

That gives `countOnesUpTo(4) = 5`. For `[-3, -1]`, the three integers hold `31 + 31 + 32 = 94` ones, giving `68719476736 - countOnesUpTo(4294967292) = 94`. Adding both parts yields `94 + 5 = 99`.

## Code

Role: scan signed 64-bit integers directly from the buffered input string without allocating tokens.

```nim
proc nextInt64(inputData: string, scanPos: var int): int64 =
  let totalLen = inputData.len
  var isNegative = false
  while scanPos < totalLen:
    let ch = inputData[scanPos]
    let digit = ord(ch) - firstDigitValue
    if digit >= 0 and digit <= 9:
      break
    if ch == '-':
      isNegative = true
      scanPos += 1
      break
    if ch == '+':
      scanPos += 1
      break
    scanPos += 1
  var value: int64 = 0
  while scanPos < totalLen:
    let digit = ord(inputData[scanPos]) - firstDigitValue
    if digit < 0 or digit > 9:
      break
    value = value * 10 + int64(digit)
    scanPos += 1
  if isNegative:
    result = -value
  else:
    result = value
```

This scanner handles signs, leading zeros, tabs, blank lines, and CRLF endings in one forward pass. Storing the value in `int64` prevents overflow on `-2147483648` before negation.

Role: count all `1` bits across unsigned integers `0 .. limitVal` in 32 fixed iterations.

```nim
proc countOnesUpTo(limitVal: uint64): uint64 =
  let totalCount = limitVal + 1'u64
  var bitSum: uint64 = 0'u64
  for bitIndex in 0 .. maxBitIndex:
    let halfPeriod = 1'u64 shl bitIndex
    let periodMask = (halfPeriod shl 1) - 1'u64
    let fullCycles = totalCount shr (bitIndex + 1)
    let remainder = totalCount and periodMask
    bitSum += fullCycles shl bitIndex
    if remainder > halfPeriod:
      bitSum += remainder - halfPeriod
  result = bitSum
```

The loop runs `32` times (`maxBitIndex = 31`). Using `uint64` holds `totalCount = 2^32` safely without wrapping to zero.

Role: route each signed interval into one contiguous unsigned prefix query or split across zero.

```nim
proc countOnesNonNeg(lowVal: uint64, highVal: uint64): uint64 =
  let highSum = countOnesUpTo(highVal)
  if lowVal == 0'u64:
    result = highSum
  else:
    result = highSum - countOnesUpTo(lowVal - 1'u64)

proc countOnesInRange(lowVal: int64, highVal: int64): uint64 =
  if lowVal >= 0:
    result = countOnesNonNeg(uint64(lowVal), uint64(highVal))
  elif highVal < 0:
    let unsignedLow = uint64(lowVal + int64(fullWordValues))
    let unsignedHigh = uint64(highVal + int64(fullWordValues))
    result = countOnesNonNeg(unsignedLow, unsignedHigh)
  else:
    let unsignedLow = uint64(lowVal + int64(fullWordValues))
    let negativeOnes = fullWordOnes - countOnesUpTo(unsignedLow - 1'u64)
    result = negativeOnes + countOnesUpTo(uint64(highVal))
```

Checking `lowVal == 0'u64` avoids unsigned underflow at zero. In the negative and zero-crossing branches, `unsignedLow >= 2^31`, so `unsignedLow - 1'u64` never underflows.

Role: read all input once, answer every query, and flush output in 256 KiB blocks.

```nim
proc main() =
  var inputData = ""
  var lineBuffer = ""
  while readLine(stdin, lineBuffer):
    inputData.add(lineBuffer)
    inputData.add('\n')

  var scanPos = 0
  let caseCount = int(nextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes)

  for caseIndex in 0 ..< caseCount:
    let lowVal = nextInt64(inputData, scanPos)
    let highVal = nextInt64(inputData, scanPos)
    let answer = countOnesInRange(lowVal, highVal)
    outputBuffer.add($answer)
    outputBuffer.add('\n')
    if outputBuffer.len >= flushBlockBytes:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)

  if outputBuffer.len > 0:
    stdout.write(outputBuffer)
```

One input buffer and one reused output buffer eliminate per-line syscalls. The loop makes at most two calls to `countOnesUpTo` per test case.

## Complexity

The program reads the input stream once and answers each query with fixed 32-bit column arithmetic.

| Phase | Time | Space |
|---|---|---|
| Bulk input read | `O(input bytes)` | `O(input bytes)` |
| Integer scanning | `O(input bytes)` | `O(1)` |
| Counting per query | `O(W)` with `W = 32` | `O(1)` |
| Buffered output | `O(T)` | `O(1)` (capped at 256 KiB) |

Total time is `O(input bytes + T * W)` where `W = 32`, or `O(T)` per query batch, with `O(input bytes)` space. A naive scan over every integer takes `O(T * 2^32 * W)` time and fails immediately on wide ranges.

Each test case finishes in fixed constant work regardless of interval width.
