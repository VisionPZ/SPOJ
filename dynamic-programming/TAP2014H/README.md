# TAP2014H — Rush hour (SPOJ)

<https://www.spoj.com/problems/TAP2014H/>

## Problem

The input lists `N` train services that link West stations `1..N` to East stations `1..N` as a permutation. Two routes cross when a train leaving farther north arrives farther south. Find the minimum number of departure shifts so no two trains in the same shift cross.

Input starts with `T`, the number of test cases. Each case gives `N`, then `N` distinct integers `E1` through `EN` describing each train's East station. Output one integer per line giving the minimum number of shifts for that case.

The statement specifies these bounds and limits:

| Item | Value |
| --- | --- |
| Test cases `T` | 1 to 200 |
| Services per case `N` | 1 to 100,000 |
| East stations `E1..EN` | permutation of 1 to `N` |
| Time and memory limits | 1 s, 1536 MB |
| Source limit | 50,000 B |

Large inputs fit smoothly when the program reads in fixed chunks and buffers output.

Sample input and output:

```
3
5
4 5 2 3 1
3
1 2 3
9
9 4 2 7 8 3 5 6 1
```

```
3
1
4
```

## Idea

Sort the trains into shifts the way you deal cards into descending piles on a table. Each non-crossing shift is a strictly increasing subsequence of East stations. By Dilworth's theorem, the minimum number of such shifts equals the length of the longest strictly decreasing subsequence.

The program runs patience sorting with branchless binary search over a descending tail array. Each station takes `O(log N)` time in the worst case, or `O(1)` when it extends the sequence. Testing all ways to partition the trains grows exponentially, while one left-to-right pass finds the exact minimum.

## Why It Works

Four facts prove that the final tail array length equals the minimum shift count.

1. Two trains leaving West stations `i < j` do not cross when `E[i] < E[j]`. Every valid shift is therefore a strictly increasing subsequence.
2. No two trains in a strictly decreasing subsequence can share a shift. That sets a lower bound equal to the longest decreasing subsequence length `L`.
3. Assign each train `j` to the shift numbered by the longest decreasing subsequence ending at `j`. Any crossing pair `i < j` with `E[i] > E[j]` gets strictly larger shift index for `j`, so this uses `L` valid shifts.
4. Patience sorting keeps `tailValues[k]` as the largest possible ending station of any decreasing subsequence of length `k + 1`. Because `tailValues` stays strictly decreasing, binary search finds the first slot holding a value at most `eastStation`.

The main terms used in the driver appear below:

| Term | Meaning |
| --- | --- |
| `tailValues[k]` | largest ending station of a decreasing subsequence of length `k + 1` |
| `tailCount` | current number of active slots, equal to the best length so far |
| `eastStation` | East destination of the current train service |
| `lowIndex`, `span`, `halfStep` | bounds for the branchless binary search over `tailValues` |
| `inputChunkBytes`, `flushBlockBytes` | 256 KiB chunk sizes for bulk reading and output flushing |

Every value in `1..N` is distinct, so each replacement preserves strict decrease across `tailValues`.

The table traces sample 1 (`[4, 5, 2, 3, 1]`):

| step | value | action | `tailValues` |
| --- | --- | --- | --- |
| 1 | 4 | append 4 at slot 0 | [4] |
| 2 | 5 | replace 4 with 5 at slot 0 | [5] |
| 3 | 2 | append 2 at slot 1 | [5, 2] |
| 4 | 3 | replace 2 with 3 at slot 1 | [5, 3] |
| 5 | 1 | append 1 at slot 2 | [5, 3, 1] |

After all five trains, `tailCount` is 3.

The table traces sample 3 (`[9, 4, 2, 7, 8, 3, 5, 6, 1]`):

| step | value | action | `tailValues` |
| --- | --- | --- | --- |
| 1 | 9 | append 9 at slot 0 | [9] |
| 2 | 4 | append 4 at slot 1 | [9, 4] |
| 3 | 2 | append 2 at slot 2 | [9, 4, 2] |
| 4 | 7 | replace 4 with 7 at slot 1 | [9, 7, 2] |
| 5 | 8 | replace 7 with 8 at slot 1 | [9, 8, 2] |
| 6 | 3 | replace 2 with 3 at slot 2 | [9, 8, 3] |
| 7 | 5 | replace 3 with 5 at slot 2 | [9, 8, 5] |
| 8 | 6 | replace 5 with 6 at slot 2 | [9, 8, 6] |
| 9 | 1 | append 1 at slot 3 | [9, 8, 6, 1] |

After all nine trains, `tailCount` is 4.

## Code

**Headers and buffers.** Fixed globals avoid per-case allocations and cap memory below 1 MB.

```nim
{.push checks: off.}
{.passC: "-O3".}

const inputChunkBytes = 1 shl 18
const flushBlockBytes = 1 shl 18
const firstDigitValue = 48
const maxServices = 100000

var inputBuffer: array[inputChunkBytes, char]
var inputPos = 0
var inputLen = 0
var inputDone = false

var tailValues: array[maxServices, int32]
var outputBuffer = newStringOfCap(flushBlockBytes + 32)
```

`inputChunkBytes` and `flushBlockBytes` both equal 262,144 bytes.
`tailValues` holds `maxServices` 32-bit integers and resets by setting `tailCount` to zero.

**Buffered reader and integer scanner.** `readBuffer` refills the byte array on demand and skips every non-digit separator.

```nim
proc refillBuffer() =
  inputLen = readBuffer(stdin, addr inputBuffer[0], inputChunkBytes)
  inputPos = 0
  if inputLen <= 0:
    inputDone = true

proc nextInt(): int32 {.inline.} =
  var digitChar = '\0'
  while true:
    if inputPos >= inputLen:
      refillBuffer()
      if inputDone:
        return 0'i32
    digitChar = inputBuffer[inputPos]
    inputPos += 1
    if digitChar >= '0' and digitChar <= '9':
      break
  var parsedValue = int32(int(digitChar) - firstDigitValue)
  while true:
    if inputPos >= inputLen:
      refillBuffer()
      if inputDone:
        return parsedValue
    digitChar = inputBuffer[inputPos]
    if digitChar < '0' or digitChar > '9':
      inputPos += 1
      return parsedValue
    parsedValue = parsedValue * 10'i32 + int32(int(digitChar) - firstDigitValue)
    inputPos += 1
```

All station values are positive, so no sign branch is needed.
The scanner handles blank lines, tabs, carriage returns, leading zeros, and EOF without a trailing newline.
Total reading cost is linear in the input bytes.

**Branchless patience sorting and output flush.** Each train either extends `tailValues` or replaces the leftmost slot at most `eastStation`.

```nim
proc solve() =
  let testCaseCount = int(nextInt())
  if inputDone and testCaseCount == 0:
    return
  for caseIndex in 0 ..< testCaseCount:
    let serviceCount = int(nextInt())
    if inputDone and serviceCount == 0:
      break
    var tailCount = 0
    for serviceIndex in 0 ..< serviceCount:
      let eastStation = nextInt()
      if tailCount == 0 or eastStation < tailValues[tailCount - 1]:
        tailValues[tailCount] = eastStation
        tailCount += 1
      else:
        var lowIndex = 0
        var span = tailCount
        while span > 1:
          let halfStep = span shr 1
          let probeIndex = lowIndex + halfStep
          let isGreater = int(tailValues[probeIndex] > eastStation)
          lowIndex += halfStep * isGreater
          span -= halfStep
        lowIndex += int(tailValues[lowIndex] > eastStation)
        tailValues[lowIndex] = eastStation
    outputBuffer.add $tailCount
    outputBuffer.add '\n'
    if outputBuffer.len >= flushBlockBytes:
      stdout.write outputBuffer
      outputBuffer.setLen 0
  if outputBuffer.len > 0:
    stdout.write outputBuffer

solve()
```

The fast check appends smaller values in `O(1)` time without searching.
The `while span > 1` loop uses arithmetic instead of a conditional branch on `tailValues[probeIndex]`, reducing CPU branch mispredictions.
The final block writes any remaining buffered answers when the loop finishes.

## Complexity

Every case scans its input once and updates the tail array in place.

| Phase | Time | Space |
| --- | --- | --- |
| Buffered input scan | `O(input bytes)` | 256 KiB |
| Patience sorting per case | `O(N log N)` | 400 KiB shared |
| Buffered output | `O(T)` | 256 KiB |

The asymptotic bounds follow directly from the table:

| Measure | Big O |
| --- | --- |
| Time | `O(N log N)` per case, `O(T * N log N)` worst case |
| Space | `O(max N)` plus fixed I/O buffers |

Quadratic dynamic programming takes `O(N^2)` time per case and exceeds the time limit when `N = 100,000`. Patience sorting reduces each case to `O(N log N)` with constant working memory.
