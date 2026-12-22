# ICC — Sir and The ICC Ratings (SPOJ)

https://www.spoj.com/problems/ICC/

## Problem

A rating graph starts at height `0`, ends at height `0`, and spans `2N` horizontal units. Each unit step climbs by `+1` or drops by `-1`, never goes below `0`, and the whole graph contains `K` peaks (an up-step followed immediately by a down-step). Count how many distinct graphs match `(N, K)` modulo `1,000,000,007`.

Input starts with `T`, the number of queries. Each of the next `T` lines holds two integers `N` and `K`.

Output prints one line per query with the count modulo `1,000,000,007`.

This table lists the stated constraints and judge limits.

| Parameter | Limit |
| :--- | :--- |
| Test cases (`T`) | `1 <= T <= 1,000,000` |
| Half-length (`N`) | `1 <= N <= 1,000` |
| Peak count (`K`) | `1 <= K <= N` |
| Modulus | `1,000,000,007` |
| Time limit | `1.129 s` |
| Memory limit | `1536 MB` |
| Source limit | `50,000 B` |

The sample input and output follow verbatim.

```text
1
5 2
```

```text
10
```

## Idea

Think of a mountain range drawn without lifting the pencil, where every step goes up or down by one unit and returns to sea level. Those valid mountain paths are Dyck paths, and the count with `N` up-steps and `K` peaks is a Narayana number.

Precompute the symmetric half of the Narayana table up to `N = 1,000` once, then answer each query with a single array lookup in `O(1)` time. Rebuilding a dynamic program per query would multiply work by `T` and time out when `T` reaches one million.

One folded table turns a million counting queries into instant memory reads.

## Why It Works

1. Every valid rating graph has `N` up-steps (`U`) and `N` down-steps (`D`), stays at height `>= 0`, and forms a Dyck path of semilength `N`.
2. A peak is an adjacent pair `UD` where a rising step turns into a falling step. No endpoint can be a peak because the graph starts rising from `0` and ends falling to `0`.
3. The Narayana number `N(N, K) = (1 / N) * C(N, K) * C(N, K - 1)` counts Dyck paths of semilength `N` with `K` peaks.
4. Replacing `K` by `N + 1 - K` leaves `C(N, K) * C(N, K - 1)` unchanged because `C(N, r) = C(N, N - r)`. Thus `N(N, K) = N(N, N + 1 - K)`.
5. Storing only `1 <= K <= (N + 1) / 2` halves the table to `250,500` entries of `int32` (about `1 MB`), which stays inside CPU cache.
6. The modulus `1,000,000,007` is prime. By Fermat's little theorem, `a^(mod - 2) mod mod` gives the modular inverse of `N!`.
7. Backward multiplication computes all inverse factorials from `invFactorial[1000]` down to `invFactorial[0]`, and `invNumber[N] = invFactorial[N] * factorial[N - 1] mod mod` gives `1 / N mod mod`.
8. Every intermediate product stays below `1,000,000,007^2`, which fits inside signed 64-bit `int64` without overflow.

This table defines every term in the Narayana formula and table layout.

| Term | Meaning |
| :--- | :--- |
| `factorial[v]` | `v! mod 1,000,000,007` |
| `invFactorial[v]` | `(v!)^(-1) mod 1,000,000,007` |
| `invNumber[v]` | `v^(-1) mod 1,000,000,007` |
| `rowStart[N]` | Starting offset of row `N` inside `narayanaTable` |
| `foldedPeak` | `min(K, N + 1 - K)`, folded into the stored left half |
| `narayanaTable` | Flat `int32` array of size `250,500` holding left-half values |

Every valid pair `(N, K)` maps directly to one precomputed entry in `narayanaTable`.

This table lists the Narayana numbers for `N = 1` through `N = 5`.

| `N` | `K = 1` | `K = 2` | `K = 3` | `K = 4` | `K = 5` | Row sum (Catalan) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | `1` | | | | | `1` |
| `2` | `1` | `1` | | | | `2` |
| `3` | `1` | `3` | `1` | | | `5` |
| `4` | `1` | `6` | `6` | `1` | | `14` |
| `5` | `1` | `10` | `20` | `10` | `1` | `42` |

For the sample `(5, 2)`, `C(5, 2) = 10`, `C(5, 1) = 5`, and `(10 * 5) / 5 = 10`.

## Code

Constants and global arrays size the folded table, modulus, and I/O buffers.

```nim
{.push checks: off.}
{.passC: "-O3".}

const maxHalfLength = 1000
const halfTableEntries = 250_500
const modulus: int64 = 1_000_000_007
const initialInputBytes = 1 shl 20
const readChunkBytes = 1 shl 16
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const lastDigitValue = 57
const digitBufferSize = 12

const twoDigitPairs = (
  "00010203040506070809" &
  "10111213141516171819" &
  "20212223242526272829" &
  "30313233343536373839" &
  "40414243444546474849" &
  "50515253545556575859" &
  "60616263646566676869" &
  "70717273747576777879" &
  "80818283848586878889" &
  "90919293949596979899"
)

var factorial: array[maxHalfLength + 1, int64]
var invFactorial: array[maxHalfLength + 1, int64]
var invNumber: array[maxHalfLength + 1, int64]
var rowStart: array[maxHalfLength + 1, int32]
var narayanaTable: array[halfTableEntries, int32]
```

`halfTableEntries` equals the sum of `(stepCount + 1) shr 1` for `stepCount = 1 .. 1000`. `twoDigitPairs` lets the formatter copy two ASCII digits per step.

`modPower` runs binary exponentiation to compute the single modular inverse of `1000!`.

```nim
proc modPower(baseValue: int64, exponentValue: int64): int64 =
  var factor = baseValue mod modulus
  var power = exponentValue
  var accumulator: int64 = 1
  while power > 0:
    if (power and 1) != 0:
      accumulator = (accumulator * factor) mod modulus
    factor = (factor * factor) mod modulus
    power = power shr 1
  result = accumulator
```

All products stay in `int64`, preventing overflow under `1,000,000,007^2`. The loop runs at most 30 iterations once per program run.

`buildNarayanaTable` fills the factorials, inverses, row offsets, and left half of the Narayana table.

```nim
proc buildNarayanaTable() =
  factorial[0] = 1
  for value in 1 .. maxHalfLength:
    factorial[value] = (factorial[value - 1] * int64(value)) mod modulus
  invFactorial[maxHalfLength] = modPower(factorial[maxHalfLength], modulus - 2)
  for value in countdown(maxHalfLength, 1):
    invFactorial[value - 1] = (invFactorial[value] * int64(value)) mod modulus
  for value in 1 .. maxHalfLength:
    invNumber[value] = (invFactorial[value] * factorial[value - 1]) mod modulus
  var cursor = 0
  for stepCount in 1 .. maxHalfLength:
    rowStart[stepCount] = int32(cursor)
    let halfCount = (stepCount + 1) shr 1
    let stepFact = factorial[stepCount]
    let stepFactSq = (stepFact * stepFact) mod modulus
    let rowFactor = (stepFactSq * invNumber[stepCount]) mod modulus
    for peakCount in 1 .. halfCount:
      let remaining = stepCount - peakCount
      let invFirst = (invFactorial[peakCount] * invFactorial[remaining]) mod modulus
      let invSecond = (invFactorial[peakCount - 1] * invFactorial[remaining + 1]) mod modulus
      let partial = (rowFactor * invFirst) mod modulus
      narayanaTable[cursor + peakCount - 1] = int32((partial * invSecond) mod modulus)
    cursor += halfCount
```

`rowFactor` hoists `(N!)^2 * N^(-1) mod mod` out of the inner loop. The inner loop runs `250,500` times total and never divides.

`lookupNarayana` folds `peakCount` into the stored left half and reads the cached table entry.

```nim
proc lookupNarayana(stepCount: int, peakCount: int): int32 {.inline.} =
  let mirrorPeak = stepCount + 1 - peakCount
  let foldedPeak = if peakCount <= mirrorPeak: peakCount else: mirrorPeak
  result = narayanaTable[rowStart[stepCount] + foldedPeak - 1]
```

Folding uses `N(N, K) = N(N, N + 1 - K)` so every query hits the compact `1 MB` table. Cost is constant per query.

`readAllInput` loads standard input in 64 KiB chunks into one string buffer.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(initialInputBytes)
  var readChunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(readChunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(readChunk[0]), bytesRead)
  result = inputData
```

Looping until `bytesRead <= 0` handles short pipe reads safely. Total work is linear in input byte length.

`readNextInt` scans unsigned integers directly from `inputData` with zero token allocations.

```nim
proc readNextInt(inputData: string, scanPos: var int, parsedValue: var int): bool {.inline.} =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  if scanPos >= inputLength:
    return false
  var accumulator = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    accumulator = accumulator * 10 + (byteValue - firstDigitValue)
    inc scanPos
  parsedValue = accumulator
  result = true
```

Skipping non-digits handles spaces, tabs, blank lines, CRLF endings, and missing trailing newlines. Leading zeros fold naturally into `accumulator`.

`appendInt` formats one non-negative `int32` answer using two-digit lookup pairs and copies it into `outputBuffer`.

```nim
proc appendInt(outputBuffer: var string, value: int32) {.inline.} =
  var digits: array[digitBufferSize, char]
  var writePos = digitBufferSize
  var remaining = value
  while remaining >= 100:
    let pairIndex = int(remaining mod 100) shl 1
    remaining = remaining div 100
    writePos -= 2
    digits[writePos] = twoDigitPairs[pairIndex]
    digits[writePos + 1] = twoDigitPairs[pairIndex + 1]
  if remaining >= 10:
    let pairIndex = int(remaining) shl 1
    writePos -= 2
    digits[writePos] = twoDigitPairs[pairIndex]
    digits[writePos + 1] = twoDigitPairs[pairIndex + 1]
  else:
    dec writePos
    digits[writePos] = char(firstDigitValue + int(remaining))
  let digitCount = digitBufferSize - writePos
  let prevLength = outputBuffer.len
  outputBuffer.setLen(prevLength + digitCount)
  copyMem(addr(outputBuffer[prevLength]), addr(digits[writePos]), digitCount)
```

Handling two digits per iteration cuts integer divisions in half. The final `else` branch writes `0` cleanly when `value` is zero.

`main` builds the table once, answers all `caseCount` queries, and flushes output in 256 KiB blocks.

```nim
proc main() =
  buildNarayanaTable()
  let inputData = readAllInput()
  var scanPos = 0
  var caseCount = 0
  if not readNextInt(inputData, scanPos, caseCount):
    return
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  var stepCount = 0
  var peakCount = 0
  for caseIndex in 0 ..< caseCount:
    if not readNextInt(inputData, scanPos, stepCount):
      break
    if not readNextInt(inputData, scanPos, peakCount):
      break
    let answer = lookupNarayana(stepCount, peakCount)
    appendInt(outputBuffer, answer)
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Reusing `outputBuffer` via `setLen 0` caps output memory at `256 KiB`. The final flush prints any remaining lines before exit.

## Complexity

This table summarizes time and space cost across every phase of the program.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Factorials and inverses | `O(N_max + log MOD)` | `O(N_max)` |
| Symmetric Narayana table | `O(N_max^2)` | `O(N_max^2)` (`~1 MB`) |
| Bulk input and scanning | `O(input bytes)` | `O(input bytes)` |
| Query loop (`T` queries) | `O(T)` | `O(1)` |
| Buffered output | `O(output bytes)` | `O(1)` (`256 KiB` cap) |
| Total | `O(N_max^2 + T + bytes)` | `O(N_max^2 + input bytes)` |

A per-query dynamic program takes `O(T * N^2)` time, reaching `10^12` operations at worst case.

Precomputing the folded table keeps work linear in the input and output stream sizes.
