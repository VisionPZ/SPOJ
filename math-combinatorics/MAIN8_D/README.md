# MAIN8_D — Coing tossing (SPOJ)

<https://www.spoj.com/problems/MAIN8_D/>

## Problem

You flip a fair coin until a target pattern of heads (`H`) and tails (`T`) appears in a row. Compute the expected number of flips needed to see that pattern for the first time.

The first line holds `T`, the number of test cases. Each of the next `T` lines holds one pattern string `S` made only of `H` and `T`. Print one integer per line giving the expected flip count.

The table below lists the constraints and judge limits.

| Item | Bound |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 25` |
| Pattern length `|S|` | `|S| <= 40` |
| Alphabet | `H` and `T` only |
| Output | exact integer fitting in 64 bits |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

Answers reach `2^41 - 2 = 2199023255550`, so every output fits comfortably in an unsigned 64-bit integer.

The sample input:

```text
3
H
HTHT
TTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT
```

The sample output:

```text
2
20
8589934598
```

## Idea

Imagine a new gambler joining at every flip and doubling a one-dollar bet along the target pattern. When the pattern finally lands, every gambler whose streak matches a border (a prefix equal to a suffix of the pattern) still holds cash.

The expected flip count equals the sum of `2^k` over every border length `k` of `S`, including the full length. The KMP prefix function (a failure table tracking longest matching borders) finds every border in `O(|S|)` time per pattern. Solving a linear system over all prefix states takes `O(|S|^3)` time instead.

Walking the border chain turns a probability question into one short linear pass and one bit shift per border.

## Why It Works

1. A new gambler starts at each flip `t` with `$1` and bets all winnings on the next symbol of `S`.
2. Each flip is fair, so the total net profit across all gamblers forms a martingale (a fair game with zero expected gain).
3. Each gambler who started at `t` pays `$1` into the pot, so the total wagered equals the stopping time `tau`.
4. When `S` first completes at flip `tau`, a gambler started `k` flips back still holds cash if and only if `S[0..k-1]` equals `S[tau-k..tau-1]`.
5. That surviving gambler won `k` fair doubles and now holds `$2^k`, while every other gambler holds `$0`.
6. Optional stopping sets expected payout equal to expected wagers, yielding `E[tau] = sum(2^k)` over all borders `k` of `S`.

The table below maps each term in the border-chain computation.

| Term | Meaning |
| :--- | :--- |
| `prefixTable[i]` | longest proper border length of `S[0..i]` |
| `matchLength` | current matched prefix length while building `prefixTable` |
| `borderLength` | active border length walked via `prefixTable[borderLength - 1]` |
| `1'u64 shl borderLength` | payout `$2^k` held by the gambler matching that border |
| `totalTosses` | running sum of all surviving payouts |

Stepping from `borderLength` to `prefixTable[borderLength - 1]` visits each border once from longest down to zero.

The script-traced worked example below matches the three sample patterns:

```text
S = H (length 1)
  borders = [1]
  sum = 2^1 = 2 = 2
S = HTHT (length 4)
  borders = [2, 4]
  sum = 2^2 + 2^4 = 4 + 16 = 20
S = TTHTHTHTHTHHTHTHTHTTTTTTHTHHHHHTT (length 33)
  borders = [1, 2, 33]
  sum = 2^1 + 2^2 + 2^33 = 2 + 4 + 8589934592 = 8589934598
```

Every sample output matches the exact sum of powers of two over its border lengths.

## Code

**Bulk input reader.** Reads standard input in 64 KiB chunks into one string buffer without allocating per line.

```nim
proc readAllStdin(): string =
  var readChunk = newString(readChunkBytes)
  result = ""
  while true:
    let bytesRead = stdin.readBuffer(addr readChunk[0], readChunkBytes)
    if bytesRead <= 0:
      break
    let startPos = result.len
    result.setLen(startPos + bytesRead)
    copyMem(addr result[startPos], addr readChunk[0], bytesRead)
```

The loop runs until `readBuffer` returns zero at end of file. It handles missing final newlines, blank lines, and CRLF line endings cleanly. Total cost is linear in input bytes.

**Token range scanner.** Skips control bytes and whitespace, then returns the start and stop indices of the next pattern.

```nim
proc nextTokenRange(inputData: string, scanPos: var int): tuple[startIdx, stopIdx: int] =
  let totalLength = inputData.len
  while scanPos < totalLength and inputData[scanPos] <= ' ':
    inc scanPos
  let startIdx = scanPos
  while scanPos < totalLength and inputData[scanPos] > ' ':
    inc scanPos
  result = (startIdx, scanPos)
```

Returning index bounds avoids copying any pattern string. The check `scanPos < totalLength` prevents out-of-bounds reads on truncated input. Each input byte is visited at most once.

**Border-sum solver.** Builds the KMP prefix table inside the input slice and sums `2^k` across the border chain.

```nim
proc expectedTosses(inputData: string, startIdx, patternLength: int, prefixTable: var seq[int]): uint64 =
  if patternLength <= 0:
    return 0'u64
  if prefixTable.len < patternLength:
    prefixTable.setLen(patternLength)
  prefixTable[0] = 0
  var matchLength = 0
  for patternIndex in 1 ..< patternLength:
    while matchLength > 0 and inputData[startIdx + patternIndex] != inputData[startIdx + matchLength]:
      matchLength = prefixTable[matchLength - 1]
    if inputData[startIdx + patternIndex] == inputData[startIdx + matchLength]:
      inc matchLength
    prefixTable[patternIndex] = matchLength
  var totalTosses = 0'u64
  var borderLength = patternLength
  while borderLength > 0:
    totalTosses += 1'u64 shl borderLength
    borderLength = prefixTable[borderLength - 1]
  result = totalTosses
```

The prefix table is reused across test cases to avoid repeated heap allocations. Using `1'u64 shl borderLength` avoids 32-bit shift overflow at lengths 31 through 40. The loop performs amortized linear work in `patternLength`.

**Unsigned integer formatter.** Writes decimal digits into a fixed stack array and appends them in reverse order.

```nim
proc appendUint64(outputBuffer: var string, value: uint64) =
  if value == 0'u64:
    outputBuffer.add '0'
    return
  var digits: array[20, char]
  var digitCount = 0
  var remaining = value
  while remaining > 0'u64:
    let nextRemaining = remaining div tenBase
    let digitValue = remaining - nextRemaining * tenBase
    digits[digitCount] = char(firstDigitValue + digitValue)
    inc digitCount
    remaining = nextRemaining
  for digitIndex in countdown(digitCount - 1, 0):
    outputBuffer.add digits[digitIndex]
```

Subtraction avoids the `%` operator and keeps the code portable across older Nim releases. The 20-byte stack array fits every possible `uint64` value without heap allocation. Cost is at most 20 loop iterations per answer.

## Complexity

Let `L` be the length of one pattern and `N` be the sum of all pattern lengths.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input read | `O(input bytes)` | `O(input bytes)` |
| Prefix table build | `O(L)` per pattern | `O(max L)` |
| Border chain sum | `O(L)` per pattern | `O(1)` |
| Output buffering | `O(output bytes)` | `O(block size)` |

Every phase stays linear in the input or output size and reuses one prefix table across all cases.

The overall asymptotic bounds appear below.

| Measure | Big O |
| :--- | :--- |
| Time | `O(N)` |
| Space | `O(input bytes + max L)` |

Naive Gaussian elimination on the `L`-state Markov chain costs `O(T * L^3)`, while the border chain finishes in a single linear pass.
