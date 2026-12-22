# WPC5D — Complicated Calculations (SPOJ)

https://www.spoj.com/problems/WPC5D/

## Problem

There are `k` galaxies fighting across `n` years, and one galaxy `G` does not join year 1. Count the winner sequences where `G` wins an even number of times, modulo `1000000007`.

Input starts with `T`, the number of test cases. Each of the next `T` lines gives two space-separated integers `n` and `k`.

Output `T` lines. Line `i` prints the number of valid sequences for case `i`, modulo `1000000007`.

The table lists the constraints and judge limits.

| Parameter | Limit |
| --- | --- |
| Test cases `T` | `1 <= T <= 150000` |
| Years `n` | `1 <= n <= 10^9` |
| Galaxies `k` | `1 <= k <= 10^9` |
| Modulus | `1000000007` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The input can hold 150000 ten-digit pairs, and each output line fits in 11 bytes.

Sample input:

```text
1
1 4
```

Sample output:

```text
3
```

## Idea

Use a parity balance scale: count all sequences, then add the signed sum where `G` wins flip the sign. Half that total keeps only even wins for `G`, and binary exponentiation computes both powers in at most 30 steps.

Simulating year by year costs `O(n)` per case and times out for `n = 10^9`. The closed form solves every case in `O(log n)` time and `O(1)` space.

## Why It Works

1. Year 1 excludes `G`, so any of the other `k - 1` galaxies wins in `k - 1` ways.
2. If `k = 1`, no other galaxy exists, so the answer is `0` for every `n`.
3. For the remaining `e = n - 1` years, each year has `k - 1` non-`G` winners and `1` win for `G`.
4. Let `E` count sequences where `G` wins an even number of times in those `e` years, and let `O` count odd wins.
5. Expanding `((k - 1) + 1)^e` gives `E + O = k^e`.
6. Expanding `((k - 1) - 1)^e` gives `E - O = (k - 2)^e` (with `0^0 = 1` when `e = 0` and `k = 2`).
7. Adding both equations yields `E = (k^e + (k - 2)^e) / 2`.
8. Multiplying by year 1 gives `(k - 1) * (k^(n - 1) + (k - 2)^(n - 1)) / 2 (mod 1000000007)`.
9. Reducing `powerSum` into `0 .. modVal - 1` lets us halve it directly: divide by 2 when even, or add the odd `modVal` before dividing by 2.

The table maps each formula term to its program variable.

| Formula term | Role | Program name |
| --- | --- | --- |
| `1000000007` | Prime modulus | `modVal` |
| `n - 1` | Remaining years after year 1 | `exponent` |
| `k` | Total galaxies | `highBase` |
| `k - 2` | Signed base cancelling odd wins | `lowBase` |
| `k^(n - 1) mod modVal` | Total sequences after year 1 | `highPower` |
| `(k - 2)^(n - 1) mod modVal` | Even minus odd sequences | `lowPower` |
| `(highPower + lowPower) / 2` | Even sequences after year 1 | `halfSum` |

Each query combines both powers inside one loop over the bits of `exponent`.

The table shows worked examples across small and large inputs.

| `n` | `k` | Year 1 | `k^(n - 1)` | `(k - 2)^(n - 1)` | `halfSum` | Output |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1` | `4` | `3` | `1` | `1` | `1` | `3` |
| `1` | `1` | `0` | — | — | — | `0` |
| `3` | `2` | `1` | `4` | `0` | `2` | `2` |
| `3` | `3` | `2` | `9` | `1` | `5` | `10` |
| `4` | `3` | `2` | `27` | `1` | `14` | `28` |
| `5` | `4` | `3` | `256` | `16` | `136` | `408` |
| `10` | `10` | `9` | `1000000000` | `134217728` | `567108864` | `103979741` |
| `1000000000` | `1000000000` | `999999999` | `98206166` | `367438512` | `232822339` | `137421302` |

**Guard notes:** Every value satisfies `1 <= n, k <= 10^9 < modVal`, so `uint64` products stay below `1.1 × 10^18 < 2^64`. Handling `galaxyCount <= 1` and `yearCount <= 1` first prevents underflow in `galaxyCount - 2` and keeps `exponent >= 1`.

## Code

Buffered input scanner:
Refills `inputBuf` in 1 MiB reads and scans unsigned integers while skipping spaces, tabs, carriage returns, and blank lines.

```nim
proc readNextUint(): uint64 {.inline.} =
  var currentChar = '\0'
  while true:
    if inputPos >= inputLen:
      if not refillInput():
        return 0'u64
    currentChar = inputBuf[inputPos]
    inc inputPos
    if currentChar > ' ':
      break
  var value = 0'u64
  while currentChar >= '0' and currentChar <= '9':
    value = value * 10'u64 + uint64(ord(currentChar) - firstDigitCode)
    if inputPos >= inputLen:
      if not refillInput():
        break
    currentChar = inputBuf[inputPos]
    inc inputPos
  result = value
```

Buffered decimal writer:
Formats each answer into a small stack array, appends it to `outputBuf`, and flushes every 256 KiB.

```nim
proc writeAnswer(answer: uint64) {.inline.} =
  if outputPos + maxLineBytes > outputBufSize:
    flushOutput()
  var remaining = answer
  if remaining == 0'u64:
    outputBuf[outputPos] = '0'
    inc outputPos
  else:
    var digits: array[16, char]
    var digitCount = 0
    while remaining > 0'u64:
      let nextVal = remaining div 10'u64
      digits[digitCount] = char(firstDigitCode + int(remaining - nextVal * 10'u64))
      remaining = nextVal
      inc digitCount
    while digitCount > 0:
      dec digitCount
      outputBuf[outputPos] = digits[digitCount]
      inc outputPos
  outputBuf[outputPos] = '\n'
  inc outputPos
```

Joint modular exponentiation:
Computes `k^(n - 1)` and `(k - 2)^(n - 1)` in one loop of at most 30 iterations, halves their reduced sum, and multiplies by `k - 1`.

```nim
proc countVictorySequences(yearCount: uint64; galaxyCount: uint64): uint64 {.inline.} =
  if galaxyCount <= 1'u64:
    return 0'u64
  if yearCount <= 1'u64:
    return galaxyCount - 1'u64
  var exponent = yearCount - 1'u64
  var highBase = galaxyCount
  var lowBase = galaxyCount - 2'u64
  var highPower = 1'u64
  var lowPower = 1'u64
  while true:
    if (exponent and 1'u64) != 0'u64:
      highPower = (highPower * highBase) mod modVal
      lowPower = (lowPower * lowBase) mod modVal
    exponent = exponent shr 1
    if exponent == 0'u64:
      break
    highBase = (highBase * highBase) mod modVal
    lowBase = (lowBase * lowBase) mod modVal
  var powerSum = highPower + lowPower
  if powerSum >= modVal:
    powerSum -= modVal
  let halfSum =
    if (powerSum and 1'u64) == 0'u64:
      powerSum shr 1
    else:
      (powerSum + modVal) shr 1
  result = ((galaxyCount - 1'u64) * halfSum) mod modVal
```

Driver loop:
Reads `caseCount` pairs of `(yearCount, galaxyCount)`, writes each answer, and flushes remaining output once at exit.

```nim
proc main() =
  let caseCount = int(readNextUint())
  for caseIdx in 0 ..< caseCount:
    let yearCount = readNextUint()
    let galaxyCount = readNextUint()
    writeAnswer(countVictorySequences(yearCount, galaxyCount))
  flushOutput()
```

## Complexity

Let `T` be the test case count (`T <= 150000`) and `N` be the maximum year count (`N <= 10^9`).

The table breaks down time and space by phase.

| Phase | Time | Space |
| --- | --- | --- |
| Reading input | `O(T)` | `O(1)` (`1 MiB` buffer) |
| Joint exponentiation | `O(T log N)` | `O(1)` |
| Writing output | `O(T)` | `O(1)` (`256 KiB` buffer) |
| Total | `O(T log N)` | `O(1)` |

A year-by-year dynamic program costs `O(T × N)` time, while joint binary exponentiation cuts each query to at most 30 loop steps with constant memory.
