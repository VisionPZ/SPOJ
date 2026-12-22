# KINDERPC — Kindergarten Painting Competition (SPOJ)

https://www.spoj.com/problems/KINDERPC/

## Problem

Seat `N` participants ranked `1` (best) to `N` (worst) in a single row. An interior participant feels inferior when both adjacent neighbors have better (smaller) ranks.

For each test case `N`, print two integers. The first counts seatings where nobody feels inferior modulo `1000000007`. The second gives the floor of the expected inferior count under uniform random seating.

This table lists the problem limits.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `1 <= T <= 19` |
| Participants `N` | `1 <= N <= 999999999` |
| Modulus | `1000000007` |
| Time limit | `1 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The upper bound on `N` is nearly `10^9`, so each answer needs a formula that runs in `O(log N)` time.

Sample input:

```text
2
1
3
```

Sample output:

```text
1 0
4 0
```

## Idea

Building a safe seating works like stacking books from worst rank to best. Each new book touches either open end of the shelf. Each rank from `N` down to `2` gets two valid ends, so the safe count equals `2^(N - 1) mod 1000000007`.

Every interior seat forms a peak (larger than both neighbors) in `2` of the `6` orderings of its three ranks. Summing over `N - 2` interior seats gives `(N - 2) / 3`. Flooring yields `(N - 2) div 3` for `N >= 3`, or `0` for `N <= 2`.

A naive loop checks all `N!` permutations in `O(N!)` time. Binary exponentiation computes both values in at most `30` steps per query.

## Why It Works

1. The two end seats have only one neighbor, so participants at positions `0` and `N - 1` never feel inferior.
2. In a seating with no inferior participant, no interior seat can be a local maximum (larger than both neighbors).
3. Place participant `N` first: it must take the leftmost or rightmost open seat, because any interior seat puts two smaller ranks beside it.
4. Repeat for `N - 1` down to `2`. The remaining seats stay contiguous, and the largest unplaced rank has two end choices.
5. Participant `1` takes the last remaining seat, giving `2^(N - 1)` valid seatings for every `N >= 1`.
6. Take any interior seat `i` (`1 <= i <= N - 2`). Its three ranks appear in all `6` relative orders with equal probability.
7. Exactly `2` orders put the largest rank in seat `i`. Each interior seat feels inferior with probability `2 / 6 = 1 / 3`.
8. Linearity of expectation sums these chances across `N - 2` interior seats. That gives `E = (N - 2) / 3` for `N >= 3`, and `0` for `N <= 2`.
9. Guarding `participantCount <= 2` avoids negative division results for `N = 1`.
10. Every intermediate product in `pow2Modulo` stays below `(10^9 + 6)^2 < 9.22 * 10^18`, so signed 64-bit math never overflows.

This table defines every formula used in the solution.

| Term | Formula | Meaning |
| :--- | :--- | :--- |
| Safe seatings | `2^(N - 1) mod 1000000007` | Arrangements with zero inferior participants |
| Interior seats | `max(0, N - 2)` | Seats that have two adjacent neighbors |
| Seat peak chance | `2 / 6 = 1 / 3` | Probability that one interior seat is inferior |
| Expected floor | `0` if `N <= 2`, else `(N - 2) div 3` | Greatest integer at or below the mean |

These four expressions determine both output numbers directly from `N`.

This table lists the exact counts and expectations for `N = 1` through `8`.

| `N` | `2^(N - 1)` | Interior seats | Exact `E` | Floor of `E` |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 1 | 0 | `0` | 0 |
| 2 | 2 | 0 | `0` | 0 |
| 3 | 4 | 1 | `1/3` | 0 |
| 4 | 8 | 2 | `2/3` | 0 |
| 5 | 16 | 3 | `1` | 1 |
| 6 | 32 | 4 | `4/3` | 1 |
| 7 | 64 | 5 | `5/3` | 1 |
| 8 | 128 | 6 | `2` | 2 |

Every row matches full permutation enumeration and reproduces both sample outputs (`N = 1` and `N = 3`).

For `N = 11`, the program sets `exponent = 10` (`1010` in binary) and traces these four iterations of `pow2Modulo`.

| Step | Bit | Input `baseValue` | Multiplies `resultValue`? | `resultValue` after | `baseValue` after |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | 0 | `2` | No | `1` | `4` |
| 2 | 1 | `4` | Yes | `4` | `16` |
| 3 | 0 | `16` | No | `4` | `256` |
| 4 | 1 | `256` | Yes | `1024` | `65536` |

The loop finishes with `resultValue = 1024`, which equals `2^10`, and `(11 - 2) div 3 = 3`.

## Code

Header pragmas and named constants keep arithmetic exact and bounds predictable.

```nim
{.push checks: off.}
{.passC: "-O3".}

const modValue: int64 = 1000000007
const flushBlockBytes = 1 shl 18
const readChunkBytes = 1 shl 16
const firstDigitValue = 48
const lastDigitValue = 57
```

Naming digit offsets and buffer limits removes magic numbers and avoids hidden runtime overhead. This setup runs in `O(1)`.

`readAllInput` loads standard input in 64 KiB chunks into one contiguous string.

```nim
proc readAllInput(): string =
  var inputData = newStringOfCap(readChunkBytes)
  var chunk = newString(readChunkBytes)
  while true:
    let bytesRead = readBuffer(stdin, addr(chunk[0]), readChunkBytes)
    if bytesRead <= 0:
      break
    let prevLength = inputData.len
    inputData.setLen(prevLength + bytesRead)
    copyMem(addr(inputData[prevLength]), addr(chunk[0]), bytesRead)
  result = inputData
```

Chunked raw reads handle blank lines, CRLF endings, and missing trailing newlines safely. Total cost is linear in the input byte count `B`.

`readNextInt64` parses the next unsigned integer directly from `inputData` using `scanPos`.

```nim
proc readNextInt64(inputData: string, scanPos: var int): int64 =
  let inputLength = inputData.len
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue >= firstDigitValue and byteValue <= lastDigitValue:
      break
    inc scanPos
  var parsedValue: int64 = 0
  while scanPos < inputLength:
    let byteValue = int(inputData[scanPos])
    if byteValue < firstDigitValue or byteValue > lastDigitValue:
      break
    parsedValue = parsedValue * 10'i64 + int64(byteValue - firstDigitValue)
    inc scanPos
  result = parsedValue
```

This scanner allocates no temporary strings and ignores leading zeros without overflowing. Total work across the entire input is `O(B)`.

`pow2Modulo` computes `2^exponent mod 1000000007` using binary exponentiation.

```nim
proc pow2Modulo(exponent: int64): int64 =
  var resultValue: int64 = 1
  var baseValue: int64 = 2
  var remaining = exponent
  while remaining > 0:
    if (remaining and 1'i64) != 0:
      resultValue = (resultValue * baseValue) mod modValue
    baseValue = (baseValue * baseValue) mod modValue
    remaining = remaining shr 1
  result = resultValue
```

Each iteration inspects the lowest bit of `remaining`, squares `baseValue`, and shifts right. The loop returns `1` immediately when `exponent = 0` and takes `O(log N)` time.

`expectedInferiorFloor` computes `floor(E)` while guarding small values of `participantCount`.

```nim
proc expectedInferiorFloor(participantCount: int64): int64 =
  if participantCount <= 2:
    result = 0
  else:
    result = (participantCount - 2) div 3
```

Checking `participantCount <= 2` guarantees `0` when no interior seats exist. Cost is `O(1)`.

`main` reads all input once, computes both answers per test case, and flushes output in 256 KiB blocks.

```nim
proc main() =
  let inputData = readAllInput()
  var scanPos = 0
  let testCount = int(readNextInt64(inputData, scanPos))
  var outputBuffer = newStringOfCap(flushBlockBytes + 64)
  for caseIndex in 0 ..< testCount:
    let participantCount = readNextInt64(inputData, scanPos)
    let safeSeatings = pow2Modulo(participantCount - 1)
    let inferiorFloor = expectedInferiorFloor(participantCount)
    outputBuffer.add $safeSeatings
    outputBuffer.add ' '
    outputBuffer.add $inferiorFloor
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

main()
```

Reusing `outputBuffer` with `setLen 0` caps output memory at 256 KiB and avoids per-line flushes. Total driver cost is `O(B + T log N)`.

## Complexity

Let `B` be the input byte size, `T` the number of test cases, and `N_max` the largest participant count.

This table breaks down the time and space cost by phase.

| Phase | Time | Space |
| :--- | :--- | :--- |
| Bulk input read | `O(B)` | `O(B)` |
| Digit scanning | `O(B)` | `O(1)` |
| Binary exponentiation (`T` queries) | `O(T log N_max)` | `O(1)` |
| Expected floor (`T` queries) | `O(T)` | `O(1)` |
| Buffered output | `O(T)` | `O(flushBlockBytes)` |
| **Total** | **`O(B + T log N_max)`** | **`O(B + flushBlockBytes)`** |

Total runtime stays bounded by `O(B + T log N_max)` with constant per-query memory.

A naive enumeration checks all `N!` seatings in `O(T * N_max!)` time. Binary exponentiation and linearity of expectation finish each query in at most `30` bit steps.
