# AVARY — Avaricious Maryanna (SPOJ)

Problem URL: https://www.spoj.com/problems/AVARY/

## Problem

Given a digit count `N`, find all `N`-digit non-negative integers without leading zeros whose powers all end in the same `N` digits. Print them sorted in increasing order for each test case, or print `Impossible` if none exist.

### Input

- Line 1 holds the integer `T`, the number of test cases.
- The next `T` lines each hold one positive integer `N`.

### Output

For each test case numbered from `1`, print `Case #i: ` followed by the sorted answers separated by single spaces. Print `Impossible` if no `N`-digit integer qualifies.

This table lists the problem constraints and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 1000` |
| Digit length `N` | `1 <= N <= 500` |
| Time limit | `1000 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

The sample defines the exact spacing and case numbering format.

### Sample

Input:

```text
2
2
1
```

Output:

```text
Case #1: 25 76
Case #2: 0 1 5 6
```

## Idea

Think of extending a winning number one column to the left, like column arithmetic on paper. Any number that keeps its last `N` digits under all powers satisfies `x^2 = x (mod 10^N)` (an automorphic number).

Factoring `10^N = 2^N * 5^N` leaves four roots modulo `10^N`: `0`, `1`, one ending in `5`, and one ending in `6`. The program lifts the `5`-ending sequence one digit at a time using incremental squaring up to `500` digits.

It builds the `6`-ending sequence by taking the digit complement of the `5`-ending sequence in one pass. A brute-force search checks `10^N` candidates, which fails completely at `N = 500`.

One tiny precomputation answers every query by slicing two fixed 500-byte strings.

## Why It Works

1. Induction turns "all positive powers" into one check: `x^2 = x (mod 10^N)` forces `x^k = x (mod 10^N)` for every `k >= 1`.
2. Since `2^N` and `5^N` are coprime, the Chinese Remainder Theorem (combining remainders modulo coprime bases) gives exactly four roots modulo `10^N`.
3. Two roots are always `0` and `1`, which qualify only when `N = 1`.
4. The other two roots `fiveEnding` (`0 mod 5^N, 1 mod 2^N`) and `sixEnding` (`1 mod 5^N, 0 mod 2^N`) sum to `10^N + 1`.
5. Because their sum is `10^N + 1`, the `6`-ending root sets digit `0` to `6` and every higher digit `i` to `9 - fiveDigits[i]`.
6. At least one root has a nonzero leading digit, since two numbers under `10^(N-1)` sum below `10^N+1`.
7. When extending `fiveDigits` at position `k`, the existing digits sum with `runningCarry` to `digitSum`, fixing `fiveDigits[k] = digitSum mod 10`.
8. Adding the new cross terms `2 * fiveDigits[0] * fiveDigits[k] = 10 * fiveDigits[k]` advances `runningCarry` to `(digitSum div 10) + fiveDigits[k]`.
9. Storing both sequences from most significant digit to least lets a single slice starting at `maxDigits - digitCount` read any length `N`.
10. Since `fiveLead + sixLead = 9` for `N >= 2`, comparing those two leading digits sorts the valid pair without scanning further.

This table defines the key variables used by the solver.

| Name | Meaning |
| --- | --- |
| `maxDigits` | Maximum requested digit length, `500` |
| `fiveDigits` | Digits of the `5`-ending root, index `0` at ones place |
| `runningCarry` | Carry flowing into column `digitPos` of the squared prefix |
| `fiveEndingText` | `5`-ending sequence stored left to right as ASCII bytes |
| `sixEndingText` | `6`-ending complement stored left to right as ASCII bytes |
| `startPos` | Slice offset `maxDigits - digitCount` for an `N`-digit answer |

Every variable maps straight to one column or slice of the precomputed tables.

### Worked Example

This table traces the incremental lift for positions `digitPos = 0` through `5`.

| `digitPos` | Carry in | Cross sum | `digitSum` | `fiveDigits[digitPos]` | Carry out | `fiveEnding` | `sixEnding` | Output |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `0` | `0` | `0` | `5` | `5` | `2` | `5` | `6` | `0 1 5 6` |
| `1` | `2` | `0` | `2` | `2` | `2` | `25` | `76` | `25 76` |
| `2` | `2` | `4` | `6` | `6` | `6` | `625` | `376` | `376 625` |
| `3` | `6` | `24` | `30` | `0` | `3` | `0625` | `9376` | `9376` |
| `4` | `3` | `36` | `39` | `9` | `12` | `90625` | `09376` | `90625` |
| `5` | `12` | `36` | `48` | `8` | `12` | `890625` | `109376` | `109376 890625` |

At `digitPos = 3`, `fiveEnding` is `0625` with a leading zero, so only `9376` prints; at `digitPos = 4`, `sixEnding` drops out instead.

## Code

Bulk input reads all of stdin into one string in `64 KiB` chunks.

```nim
proc readAllInput(): string =
  var inputData = newString(0)
  var chunkBuffer = newString(readChunkBytes)
  while true:
    let bytesRead = stdin.readBuffer(addr chunkBuffer[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let previousLen = inputData.len
    inputData.setLen(previousLen + bytesRead)
    copyMem(addr inputData[previousLen], addr chunkBuffer[0], bytesRead)
  result = inputData
```

It skips per-line stream overhead and accepts blank lines, tabs, and CRLF endings. Total cost is linear in the input byte count.

The hand scanner extracts each non-negative integer directly by byte index.

```nim
proc nextInt(inputData: string, scanPos: var int): int =
  let totalLen = inputData.len
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code >= firstDigitCode and code <= lastDigitCode:
      break
    inc scanPos
  var value = 0
  while scanPos < totalLen:
    let code = ord(inputData[scanPos])
    if code < firstDigitCode or code > lastDigitCode:
      break
    value = value * baseTen + (code - firstDigitCode)
    inc scanPos
  result = value
```

Skipping non-digit bytes handles leading zeros, extra spaces, and missing trailing newlines. Total cost across the whole file is `O(input bytes)`.

Precomputation lifts the `5`-ending root up to `500` digits and derives the `6`-ending complement.

```nim
proc precomputeSequences(fiveEndingText, sixEndingText: var string) =
  var fiveDigits: array[maxDigits, int]
  fiveDigits[0] = 5
  var runningCarry = 2
  for digitPos in 1 ..< maxDigits:
    var digitSum = runningCarry
    for leftPos in 1 ..< digitPos:
      digitSum = digitSum + fiveDigits[leftPos] * fiveDigits[digitPos - leftPos]
    let currentDigit = digitSum mod baseTen
    fiveDigits[digitPos] = currentDigit
    runningCarry = (digitSum div baseTen) + currentDigit
  fiveEndingText = newString(maxDigits)
  sixEndingText = newString(maxDigits)
  for digitPos in 0 ..< maxDigits:
    let writePos = maxDigits - 1 - digitPos
    let fiveDigit = fiveDigits[digitPos]
    fiveEndingText[writePos] = char(firstDigitCode + fiveDigit)
    let sixDigit = if digitPos == 0: 6 else: 9 - fiveDigit
    sixEndingText[writePos] = char(firstDigitCode + sixDigit)
```

The inner loop starts at `1` and ends at `digitPos - 1`, leaving out the two `digitPos` terms added later via `+ currentDigit`. Cost is `O(maxDigits^2)` once before all test cases.

Buffered writers pack labels, case numbers, and digit slices into a `256 KiB` block before flushing.

```nim
proc flushOutput(outputBuffer: var string, bufferLen: var int) =
  var sentBytes = 0
  while sentBytes < bufferLen:
    let wroteNow = stdout.writeBuffer(addr outputBuffer[sentBytes], bufferLen - sentBytes)
    if wroteNow <= 0:
      break
    sentBytes = sentBytes + wroteNow
  bufferLen = 0

proc appendByte(outputBuffer: var string, bufferLen: var int, ch: char) =
  if bufferLen >= flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  outputBuffer[bufferLen] = ch
  inc bufferLen

proc appendLiteral(outputBuffer: var string, bufferLen: var int, text: string) =
  let textLen = text.len
  if bufferLen + textLen > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  for offset in 0 ..< textLen:
    outputBuffer[bufferLen + offset] = text[offset]
  bufferLen = bufferLen + textLen

proc appendSlice(outputBuffer: var string, bufferLen: var int,
                 sourceText: string, startPos, count: int) =
  if bufferLen + count > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  for offset in 0 ..< count:
    outputBuffer[bufferLen + offset] = sourceText[startPos + offset]
  bufferLen = bufferLen + count

proc appendInt(outputBuffer: var string, bufferLen: var int, value: int) =
  var reversedDigits: array[16, char]
  var digitCount = 0
  var remaining = value
  if remaining == 0:
    reversedDigits[0] = '0'
    digitCount = 1
  else:
    while remaining > 0:
      reversedDigits[digitCount] = char(firstDigitCode + (remaining mod baseTen))
      remaining = remaining div baseTen
      inc digitCount
  if bufferLen + digitCount > flushBlockBytes:
    flushOutput(outputBuffer, bufferLen)
  var pos = digitCount - 1
  while pos >= 0:
    outputBuffer[bufferLen] = reversedDigits[pos]
    inc bufferLen
    dec pos
```

Each helper flushes before overflowing `flushBlockBytes`, avoiding partial-line syscalls and keeping memory bounded. The `appendInt` loop reverses digits inside a fixed stack array with no heap allocation.

The driver precomputes once, slices the answer for each `N`, and flushes the remaining bytes.

```nim
proc solve() =
  let inputData = readAllInput()
  var scanPos = 0
  let caseCount = nextInt(inputData, scanPos)
  if caseCount <= 0:
    return
  var fiveEndingText = ""
  var sixEndingText = ""
  precomputeSequences(fiveEndingText, sixEndingText)
  var outputBuffer = newString(flushBlockBytes)
  var bufferLen = 0
  for caseIndex in 1 .. caseCount:
    let digitCount = nextInt(inputData, scanPos)
    appendLiteral(outputBuffer, bufferLen, "Case #")
    appendInt(outputBuffer, bufferLen, caseIndex)
    appendLiteral(outputBuffer, bufferLen, ": ")
    if digitCount == 1:
      appendLiteral(outputBuffer, bufferLen, "0 1 5 6")
    else:
      let startPos = maxDigits - digitCount
      let fiveLead = fiveEndingText[startPos]
      let sixLead = sixEndingText[startPos]
      if fiveLead != '0' and sixLead != '0':
        if fiveLead < sixLead:
          appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
          appendByte(outputBuffer, bufferLen, ' ')
          appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
        else:
          appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
          appendByte(outputBuffer, bufferLen, ' ')
          appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
      elif fiveLead != '0':
        appendSlice(outputBuffer, bufferLen, fiveEndingText, startPos, digitCount)
      elif sixLead != '0':
        appendSlice(outputBuffer, bufferLen, sixEndingText, startPos, digitCount)
      else:
        appendLiteral(outputBuffer, bufferLen, "Impossible")
    appendByte(outputBuffer, bufferLen, '\n')
  if bufferLen > 0:
    flushOutput(outputBuffer, bufferLen)
```

Checking `digitCount == 1` separately prints `0` and `1` only for single-digit passwords. Comparing `fiveLead` and `sixLead` rejects leading zeros and prints the remaining pair in increasing order.

## Complexity

This table summarizes the time and space cost of each phase.

| Phase | Time | Space |
| --- | --- | --- |
| Bulk input read and scan | `O(input bytes)` | `O(input bytes)` |
| Precompute `fiveEnding` and `sixEnding` | `O(maxDigits^2)` | `O(maxDigits)` |
| Answer all queries | `O(sum N)` | `O(flushBlockBytes)` |
| Total | `O(maxDigits^2 + sum N)` | `O(input bytes + flushBlockBytes)` |

At `maxDigits = 500`, the lift runs roughly `125000` tiny integer steps once, and each query costs only byte copies.

A naive scan checks `O(10^N)` integers per case, which is impossible past single-digit lengths. Precomputation keeps total work proportional to the output size.
