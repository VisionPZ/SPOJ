# CDGLF2 - AAP Volunteers (SPOJ)

https://www.spoj.com/problems/CDGLF2/

## Problem

A volunteer starts at one dustbin and can visit `n` sites.
Each site has one bag worth `Vi` points at distance `Di` from the dustbin.
The volunteer carries only one bag per trip and travels at most `W` distance in total.

Visiting site `i` costs `2 * Di` distance for the round trip.
Find the maximum total points across all valid subsets of sites.

The table below lists the statement bounds and judge limits.

| Item | Value |
| --- | --- |
| Test cases `T` | `1 <= T <= 50` |
| Sites `n` | `1 <= n <= 1000` |
| Max distance `W` | `1 <= W <= 1000` |
| Distance `Di` | `1 <= Di <= 10^8` |
| Value `Vi` | `1 <= Vi <= 10^8` |
| Time limit | `1000 ms` |
| Source limit | `50000 bytes` |
| Memory limit | `1536 MB` |

Input starts with `T`, followed by `T` test cases.
Each case gives `n` and `W`, then `n` distances `Di`, then `n` values `Vi`.
Output prints one maximum score per line.

Sample input:

```
1
3 10
3 4 1
100 200 300
```

Sample output:

```
500
```

## Idea

Every chosen site uses a separate round trip, so its cost is always `2 * Di`.
Every trip cost is even.
A subset fits within distance `W` when the sum of its `Di` values is at most `floor(W / 2)`.

That halves the knapsack capacity from `W` to `halfCapacity = W div 2`, which is at most `500`.
Run a standard 1D 0/1 knapsack DP over `0..halfCapacity` using 64-bit scores.
Skip any site whose distance exceeds `halfCapacity`.

## Why It Works

1. Each bag can be collected at most once, so the choice for each site is binary.
2. Total round-trip distance is `sum(2 * Di) = 2 * sum(Di)`, so `2 * sum(Di) <= W` matches `sum(Di) <= floor(W / 2)`.
3. An odd `W` adds one unusable unit of distance because all round trips are even.
4. Looping `used` downward from `halfCapacity` to `weight` counts each bag at most once per subset.
5. Starting all `bestByDist[used]` entries at `0` keeps the array non-decreasing after every transition, so `bestByDist[halfCapacity]` holds the best total.
6. The maximum score can reach `500 * 10^8 = 5 * 10^10`, which overflows 32-bit integers, so `int64` is required.
7. Sites with `siteDist > halfCapacity` never fit, so the loop skips them before indexing the DP array.
8. Sites with `siteDist == 0` and positive points add straight to `freePoints` without using capacity.

The table below traces the sample case with `n = 3`, `W = 10`, and `halfCapacity = 5`.

| Step | `(Di, Vi)` | `0` | `1` | `2` | `3` | `4` | `5` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Start | - | 0 | 0 | 0 | 0 | 0 | 0 |
| Site 0 | `(3, 100)` | 0 | 0 | 0 | 100 | 100 | 100 |
| Site 1 | `(4, 200)` | 0 | 0 | 0 | 100 | 200 | 200 |
| Site 2 | `(1, 300)` | 0 | 300 | 300 | 300 | 400 | 500 |

At the end, `bestByDist[5]` is `500` by taking sites 1 and 2 (`4 + 1 = 5`, `200 + 300 = 500`).

## Code

Compiler pragmas and buffer constants:

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  ReadChunkSize = 1 shl 18
  OutputFlushLimit = 1 shl 18
```

Reading all standard input in fixed chunks without `readAll`:

```nim
proc readAllInput(): string =
  result = ""
  var chunk: array[ReadChunkSize, char]
  while true:
    let bytesRead = stdin.readBuffer(addr chunk[0], ReadChunkSize)
    if bytesRead <= 0:
      break
    let previousLen = result.len
    result.setLen(previousLen + bytesRead)
    copyMem(addr result[previousLen], addr chunk[0], bytesRead)
```

Scanning signed 64-bit integers across any whitespace, including tabs, CRLF, and leading zeros:

```nim
proc nextInt64(data: string, cursor: var int, parsed: var int64): bool =
  let totalLen = data.len
  while cursor < totalLen and data[cursor] <= ' ':
    inc cursor
  if cursor >= totalLen:
    return false
  var isNegative = false
  if data[cursor] == '-':
    isNegative = true
    inc cursor
  elif data[cursor] == '+':
    inc cursor
  var accumulator = 0'i64
  while cursor < totalLen and data[cursor] >= '0' and data[cursor] <= '9':
    accumulator = accumulator * 10'i64 + int64(ord(data[cursor]) - ord('0'))
    inc cursor
  if isNegative:
    accumulator = -accumulator
  parsed = accumulator
  return true
```

Formatting 64-bit integers directly into the output buffer:

```nim
proc appendInt64(buffer: var string, value: int64) =
  if value == 0'i64:
    buffer.add('0')
    return
  var remaining = value
  if remaining < 0'i64:
    buffer.add('-')
    remaining = -remaining
  var digits: array[24, char]
  var digitCount = 0
  while remaining > 0'i64:
    digits[digitCount] = chr(ord('0') + int(remaining mod 10'i64))
    remaining = remaining div 10'i64
    inc digitCount
  while digitCount > 0:
    dec digitCount
    buffer.add(digits[digitCount])
```

Main solver running the halved-capacity 1D 0/1 knapsack per test case:

```nim
proc solve() =
  let inputData = readAllInput()
  var cursor = 0
  var testCountRaw = 0'i64
  if not nextInt64(inputData, cursor, testCountRaw):
    return
  let testCount = int(testCountRaw)
  var distances: seq[int64] = @[]
  var bestByDist: seq[int64] = @[]
  var outputBuffer = newStringOfCap(OutputFlushLimit + 64)
  for caseIndex in 0 ..< testCount:
    var siteCountRaw = 0'i64
    var maxDistanceRaw = 0'i64
    if not nextInt64(inputData, cursor, siteCountRaw):
      break
    if not nextInt64(inputData, cursor, maxDistanceRaw):
      break
    let siteCount = int(siteCountRaw)
    if siteCount > distances.len:
      distances.setLen(siteCount)
    for siteIndex in 0 ..< siteCount:
      var distValue = 0'i64
      if not nextInt64(inputData, cursor, distValue):
        break
      distances[siteIndex] = distValue
    var halfCapacity = 0
    if maxDistanceRaw > 0'i64:
      halfCapacity = int(maxDistanceRaw div 2'i64)
    if halfCapacity + 1 > bestByDist.len:
      bestByDist.setLen(halfCapacity + 1)
    for used in 0 .. halfCapacity:
      bestByDist[used] = 0'i64
    var freePoints = 0'i64
    for siteIndex in 0 ..< siteCount:
      var bagPoints = 0'i64
      if not nextInt64(inputData, cursor, bagPoints):
        break
      if bagPoints <= 0'i64:
        continue
      let siteDist = distances[siteIndex]
      if siteDist == 0'i64:
        freePoints += bagPoints
        continue
      if siteDist < 0'i64 or siteDist > int64(halfCapacity):
        continue
      let weight = int(siteDist)
      for used in countdown(halfCapacity, weight):
        let candidate = bestByDist[used - weight] + bagPoints
        if candidate > bestByDist[used]:
          bestByDist[used] = candidate
    let bestTotal = freePoints + bestByDist[halfCapacity]
    appendInt64(outputBuffer, bestTotal)
    outputBuffer.add('\n')
    if outputBuffer.len >= OutputFlushLimit:
      stdout.write(outputBuffer)
      outputBuffer.setLen(0)
  if outputBuffer.len > 0:
    stdout.write(outputBuffer)

solve()
```

## Complexity

Each test case resets `halfCapacity + 1` DP slots and updates at most `halfCapacity` slots per site.
Time per test case is `O(n * W / 2)`, or `O(T * n * W)` overall.
With `T = 50`, `n = 1000`, and `W = 1000`, the loop runs at most `2.5 * 10^7` simple integer operations.

Working memory is `O(n + W / 2)` for the reused `distances` and `bestByDist` arrays, plus the input buffer.
With maximum input around `1 MB`, total memory stays well below the `1536 MB` limit.
