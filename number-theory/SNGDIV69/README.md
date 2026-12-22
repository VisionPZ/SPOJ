# SNGDIV69 — Divisible by 6 and 9 (SPOJ)

https://www.spoj.com/problems/SNGDIV69/

## Problem

Given a positive integer `num`, sort its decimal digits descending to form `numdsc` and ascending to form `numasc`, and set `diffnum = numdsc - numasc`. Classify whether `diffnum` is divisible by both 6 and 9, classify its repeated digit sum, and report any missing divisor when it fails.

Input starts with `t`, the number of test cases. Each test case starts with `n`, followed by `n` lines containing one positive integer `num` each.

For each `num`, print one line with two or three tags joined without spaces:
- `Y` if `diffnum` is divisible by both 6 and 9, or `N` otherwise.
- Repeat `number = sum of digits of number` while `number > 10` starting from `diffnum`, and call the final value `c`. Print `ZER` if `c = 0`, `ONE` if `c = 1`, `EP` if `c` is even and prime, `ENP` if `c` is even and not prime, `OP` if `c` is odd and prime, or `ONP` if `c` is odd and not prime.
- When the first tag is `N`, print `EQL` if neither 6 nor 9 divides `diffnum`, `LTN` if only 6 fails to divide `diffnum`, or `GTN` if only 9 fails to divide `diffnum`.

The table lists the stated input bounds and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `t` | `t < 101` |
| Numbers per case `n` | `n < 10001` |
| Integer value `num` | `0 < num < 10^100` |
| Time limit | `0.100 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The full input can reach 101 MB across one million 100-digit numbers.

Sample input:

```text
1
2
31
100
```

Sample output:

```text
YONP
NONPLTN
```

## Idea

Checking `numdsc - numasc` only cares about the smallest and largest digits, like reading the highest and lowest scores on a sheet without sorting it. Sorting never changes the digit sum, so `diffnum` is always a multiple of 9. Every positive integer falls into three outputs: `YZER`, `YONP`, or `NONPLTN`, found in one linear scan per token.

Sorting each 100-digit string and subtracting with big integers wastes time and memory across one million inputs. Tracking only `minDigit` and `maxDigit` skips sorting, subtraction, and big-integer math completely.

## Why It Works

1. Every decimal place satisfies `10^k ≡ 1 (mod 9)`, so `numdsc` and `numasc` share the same digit sum modulo 9.
2. Their difference `diffnum = numdsc - numasc` is therefore always divisible by 9, so `EQL` and `GTN` never happen.
3. If all digits of `num` match (`minDigit == maxDigit`), then `numdsc == numasc`, so `diffnum = 0`. Zero is divisible by both 6 and 9, and its digit sum is 0, giving `YZER`.
4. If at least two digits differ (`minDigit < maxDigit`), then `diffnum > 0` is a positive multiple of 9. Each digit-sum step keeps a positive multiple of 9 strictly smaller until `number <= 10`, so the loop always stops at 9. Because 9 is odd and composite (`3 × 3`), the second tag is always `ONP`.
5. Since 9 already divides `diffnum`, 3 divides `diffnum` too. Thus 6 divides `diffnum` if and only if 2 divides `diffnum`.
6. The units digit of `numdsc` is `minDigit`, and the units digit of `numasc` is `maxDigit` (leading zeros in `numasc` do not alter the last digit). So `diffnum` is even if and only if `maxDigit - minDigit` is even.
7. Equal parity yields `YONP`; opposite parity yields `NONPLTN`.

The table maps each mathematical term to its program variable.

| Math term | Role | Program name |
| --- | --- | --- |
| Smallest digit of `num` | Units digit of `numdsc` | `minDigit` |
| Largest digit of `num` | Units digit of `numasc` | `maxDigit` |
| `maxDigit - minDigit` parity | Tests divisibility by 2 (and hence 6) | `(maxDigit - minDigit) and 1` |
| Input byte chunk | 1 MiB stream buffer | `inputBuf` |
| Output byte chunk | 256 KiB line buffer | `outputBuf` |

Each token maps directly from two ASCII digit codes to one fixed output string.

The table walks through five representative inputs computed by the full definition.

| `num` | `numdsc` | `numasc` | `diffnum` | `sumdigits` | `minDigit`, `maxDigit` | Output |
| ---: | ---: | ---: | ---: | ---: | --- | --- |
| `31` | `31` | `13` | `18` | `9` | `1`, `3` (same parity) | `YONP` |
| `100` | `100` | `1` | `99` | `9` | `0`, `1` (opposite parity) | `NONPLTN` |
| `111` | `111` | `111` | `0` | `0` | `1`, `1` (equal) | `YZER` |
| `5` | `5` | `5` | `0` | `0` | `5`, `5` (equal) | `YZER` |
| `12` | `21` | `12` | `9` | `9` | `1`, `2` (opposite parity) | `NONPLTN` |

**Guard notes:** Leading zeros in any input token are skipped before tracking `minDigit` and `maxDigit`, matching the positive integer value. When all characters are zero, the token evaluates to `YZER`.

## Code

Vectorized byte reduction:
Folds 16 parallel lane minimums or maximums down to one ASCII digit code using four halving shifts (`8, 4, 2, 1`).

```nim
  proc reduceMinByte(vec: ByteVec16): int {.inline.} =
    var folded = minVec16(vec, shiftRightVec16(vec, 8))
    folded = minVec16(folded, shiftRightVec16(folded, 4))
    folded = minVec16(folded, shiftRightVec16(folded, 2))
    folded = minVec16(folded, shiftRightVec16(folded, 1))
    result = int(lowInt32(folded) and byteMask)

  proc reduceMaxByte(vec: ByteVec16): int {.inline.} =
    var folded = maxVec16(vec, shiftRightVec16(vec, 8))
    folded = maxVec16(folded, shiftRightVec16(folded, 4))
    folded = maxVec16(folded, shiftRightVec16(folded, 2))
    folded = maxVec16(folded, shiftRightVec16(folded, 1))
    result = int(lowInt32(folded) and byteMask)
```

Buffered input scanner:
Refills `inputBuf` in 1 MiB reads and parses unsigned counts (`t` and `n`) while skipping whitespace, carriage returns, and blank lines.

```nim
proc readNextInt(): int {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  var value = 0
  while ch >= '0' and ch <= '9':
    value = value * 10 + (ord(ch) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    ch = inputBuf[inputPos]
    inc inputPos
  result = value
```

Packed output writer:
Writes one of the three fixed answers directly into `outputBuf` as an 8-byte word and flushes every 256 KiB.

```nim
proc emitAnswer(minDigit: int; maxDigit: int) {.inline.} =
  if outputPos >= outputBufSize:
    flushOutput()
  when cpuEndian == littleEndian:
    var packed: uint64
    var lineLen: int
    if minDigit == maxDigit:
      packed = zeroLineWord
      lineLen = shortLineLen
    elif ((maxDigit - minDigit) and 1) == 0:
      packed = evenLineWord
      lineLen = shortLineLen
    else:
      packed = oddLineWord
      lineLen = longLineLen
    copyMem(addr outputBuf[outputPos], addr packed, outputGuardBytes)
    outputPos += lineLen
```

Single-pass token classifier:
Skips whitespace and leading zeros, processes full 16-byte digit chunks with SSE2 unsigned min/max, then finishes any remaining bytes across the token tail or buffer refill boundary.

```nim
proc classifyNextNumber() {.inline.} =
  var ch = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        emitAnswer(0, 0)
        return
    ch = inputBuf[inputPos]
    inc inputPos
    if ch > ' ':
      break
  while ch == '0':
    if inputPos >= inputLen:
      if not refillInput():
        emitAnswer(0, 0)
        return
    ch = inputBuf[inputPos]
    inc inputPos
  if ch < '0' or ch > '9':
    emitAnswer(0, 0)
    return
  let firstCode = ord(ch)
  var minDigit = firstCode
  var maxDigit = firstCode
  when defined(amd64) and (cpuEndian == littleEndian):
    let zeroVec = fillVec16(cint(firstDigitCode))
    let nineVec = fillVec16(cint(lastDigitCode))
    var minVec = fillVec16(cint(firstCode))
    var maxVec = minVec
    let safeEnd = inputLen - laneWidth
    var scanPos = inputPos
    var finished = false
    while scanPos <= safeEnd:
      let chunk = loadVec16(addr inputBuf[scanPos])
      let nonDigitBits = highBitMask16(orVec16(lessSignedVec16(chunk, zeroVec), greaterSignedVec16(chunk, nineVec)))
      if nonDigitBits == 0:
        minVec = minVec16(minVec, chunk)
        maxVec = maxVec16(maxVec, chunk)
        scanPos += laneWidth
        continue
      let stopOffset = int(trailingZeros(cuint(nonDigitBits)))
      minDigit = reduceMinByte(minVec)
      maxDigit = reduceMaxByte(maxVec)
      for tailOffset in 0 ..< stopOffset:
        let code = ord(inputBuf[scanPos + tailOffset])
        if code < minDigit:
          minDigit = code
        if code > maxDigit:
          maxDigit = code
      inputPos = scanPos + stopOffset + 1
      finished = true
      break
```

Driver loop:
Reads `caseCount` and each `numberCount`, classifies every token in stream order, and flushes trailing buffered bytes once at exit.

```nim
proc main() =
  let caseCount = readNextInt()
  for caseIdx in 0 ..< caseCount:
    let numberCount = readNextInt()
    for numberIdx in 0 ..< numberCount:
      classifyNextNumber()
  flushOutput()
```

## Complexity

Let `B` be the total input byte count and `N` be the total count of numbers across all test cases (`N <= 10^6`, `B <= 1.01 × 10^8`).

The table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Reading and scanning digits | `O(B)` (16 bytes/step via SSE2) | `O(1)` (`1 MiB` buffer) |
| Classifying each number | `O(1)` | `O(1)` |
| Writing answers | `O(N)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(B)` | `O(1)` |

Sorting every number's `D` digits and subtracting costs `O(N × D log D)` plus big-integer allocations, while tracking `minDigit` and `maxDigit` runs in one linear pass with constant memory.
