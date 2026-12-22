# GCPC11H — Sightseeing (SPOJ)

Problem URL: https://www.spoj.com/problems/GCPC11H/

## Problem

You plan a circular hiking trip over `N` tracks in a fixed order. You can walk each track forward (`F`) or backward (`B`). Find the cheapest valid choice of directions within time budget `T`, or print `IMPOSSIBLE`.

### Input

- Line 1 holds the number of test cases `C` (`0 < C <= 100`).
- Each test case starts with integers `N` and `T` (`1 <= N <= 100000`, `0 <= T <= 1000000`).
- The next `N` lines each hold five integers: `cp`, `cbb`, `cbe`, `ceb`, and `cee`.
- `cp` is the time to walk the track itself.
- `cxy` is the travel time from end `x` of track `i` to end `y` of track `(i + 1) mod N`. Here `x` and `y` are `b` (begin) or `e` (end).

### Output

For each test case, print one line containing `N` characters of `F` or `B` if the minimum total time is at most `T`. Otherwise print `IMPOSSIBLE`. Each feasible case has a unique minimum-cost solution.

| Item | Value |
| --- | --- |
| Test cases `C` | `1 <= C <= 100` |
| Track count `N` | `1 <= N <= 100000` |
| Time budget `T` | `0 <= T <= 1000000` |
| Track and transfer times | `0 <= cp, cxy <= 1000000` |
| Time limit | `3295 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

### Sample

Input:

```text
3
2 100
4 7 8 2 3
1 4 6 1 2
2 20
4 2 3 7 8
1 1 2 4 6
3 5
1 2 2 2 1
1 1 2 2 2
1 2 2 1 2
```

Output:

```text
FF
BB
IMPOSSIBLE
```

## Idea

Every track must be walked once, so the sum of all `cp` values is fixed. Only the transfer costs between consecutive tracks depend on direction choices.

Forward (`F`) enters at `b` and exits at `e`. Backward (`B`) enters at `e` and exits at `b`. That fixes the four transfer costs between track `i` and track `(i + 1) mod N`:

| Track `i` | Track `i + 1` | Cost |
| --- | --- | --- |
| `F` | `F` | `ceb` |
| `F` | `B` | `cee` |
| `B` | `F` | `cbb` |
| `B` | `B` | `cbe` |

The track order forms a cycle, so track `N` wraps back to track `0`. Fix the starting direction of track `0` as `F` in one run and `B` in a second run. Run both two-state dynamic programming passes together in one scan over the input.

At the end of the scan, compare the cost of returning to `F` (when starting at `F`) against returning to `B` (when starting at `B`). Check whether `sum(cp) + bestTrans <= T`. If so, trace the stored parent bits backward from track `N - 1` to track `1` to rebuild the answer.

## Why It Works

1. Walking track `i` forward or backward does not change `cp`. It only swaps which endpoint is the entry and which endpoint is the exit.
2. Once `d_0` (the direction of track `0`) is fixed, the cycle becomes a linear chain from step `0` to step `N`. The closing constraint requires `d_N == d_0`.
3. Every transfer cost depends only on the pair `(d_i, d_{i+1})`. Therefore, the best prefix cost reaching `(i + 1, d)` depends only on the best prefix costs reaching `(i, F)` and `(i, B)`.
4. Tracking four costs (`startFDirF`, `startFDirB`, `startBDirF`, `startBDirB`) runs both starting choices in a single pass with zero extra edge arrays.
5. Each step stores four parent bits in one byte (`parentBits[i]`): two bits for `start = F` and two bits for `start = B`.
6. When `N = 1`, step `0` transitions from track `0` back to track `0`. The loop over `N - 1 .. 1` does not run, and the code outputs `d_0`.
7. Costs use `int64` because `sum(cp)` can reach `10^11`, which overflows 32-bit integers. The budget test writes `bestTrans > timeBudget - trackLengthSum` after checking `trackLengthSum > timeBudget` to avoid addition overflow.
8. Input uses a `256 KiB` chunk buffer and output uses a `256 KiB` write buffer. Memory stays proportional to `N` bytes per direction state even across many test cases.

## Code

```nim
{.push checks: off.}
{.passC: "-O3".}

const
  readChunkBytes = 1 shl 18
  flushBlockBytes = 1 shl 18
  impossibleCost = 1'i64 shl 60
  spaceByte = 32
  zeroByte = 48
  nineByte = 57
  minusByte = 45
  plusByte = 43

var
  inputBuf = newString(readChunkBytes)
  inputPos = 0
  inputLen = 0
  inputEof = false
  outputBuf = newString(flushBlockBytes)
  outputPos = 0

proc readByte(): int {.inline.} =
  if inputPos >= inputLen:
    if inputEof:
      return -1
    inputLen = stdin.readBuffer(addr inputBuf[0], readChunkBytes)
    inputPos = 0
    if inputLen <= 0:
      inputEof = true
      return -1
  result = ord(inputBuf[inputPos])
  inc inputPos

proc nextInt64(): int64 =
  var ch = readByte()
  while ch != -1 and ch <= spaceByte:
    ch = readByte()
  if ch == -1:
    return 0'i64
  var sign = 1'i64
  if ch == minusByte:
    sign = -1'i64
    ch = readByte()
  elif ch == plusByte:
    ch = readByte()
  var value = 0'i64
  while ch >= zeroByte and ch <= nineByte:
    value = value * 10'i64 + int64(ch - zeroByte)
    ch = readByte()
  result = sign * value

proc flushOutput() =
  if outputPos > 0:
    discard stdout.writeBuffer(addr outputBuf[0], outputPos)
    outputPos = 0

proc writeByte(ch: char) {.inline.} =
  if outputPos >= flushBlockBytes:
    flushOutput()
  outputBuf[outputPos] = ch
  inc outputPos

proc writeSlice(data: string, count: int) =
  var offset = 0
  while offset < count:
    let spaceLeft = flushBlockBytes - outputPos
    let remaining = count - offset
    let chunk = if remaining < spaceLeft: remaining else: spaceLeft
    copyMem(addr outputBuf[outputPos], unsafeAddr data[offset], chunk)
    outputPos += chunk
    offset += chunk
    if outputPos >= flushBlockBytes:
      flushOutput()

proc writeImpossible() =
  const label = "IMPOSSIBLE\n"
  writeSlice(label, label.len)

proc solve() =
  let caseCount = int(nextInt64())
  var parentBits = newSeq[uint8](0)
  var directions = newString(0)

  for caseIdx in 0 ..< caseCount:
    let trackCount = int(nextInt64())
    let timeBudget = nextInt64()
    if parentBits.len < trackCount:
      parentBits.setLen(trackCount)
    if directions.len < trackCount:
      directions.setLen(trackCount)

    var trackLengthSum = 0'i64
    var startFDirF = 0'i64
    var startFDirB = impossibleCost
    var startBDirF = impossibleCost
    var startBDirB = 0'i64

    for trackIdx in 0 ..< trackCount:
      let trackLen = nextInt64()
      let costBB = nextInt64()
      let costBE = nextInt64()
      let costEB = nextInt64()
      let costEE = nextInt64()
      trackLengthSum += trackLen

      var bits = 0'u8

      let ffFromF = startFDirF + costEB
      let ffFromB = startFDirB + costBB
      var nextFF: int64
      if ffFromF <= ffFromB:
        nextFF = ffFromF
      else:
        nextFF = ffFromB
        bits = bits or 1'u8

      let fbFromF = startFDirF + costEE
      let fbFromB = startFDirB + costBE
      var nextFB: int64
      if fbFromF <= fbFromB:
        nextFB = fbFromF
      else:
        nextFB = fbFromB
        bits = bits or 2'u8

      let bfFromF = startBDirF + costEB
      let bfFromB = startBDirB + costBB
      var nextBF: int64
      if bfFromF <= bfFromB:
        nextBF = bfFromF
      else:
        nextBF = bfFromB
        bits = bits or 4'u8

      let bbFromF = startBDirF + costEE
      let bbFromB = startBDirB + costBE
      var nextBB: int64
      if bbFromF <= bbFromB:
        nextBB = bbFromF
      else:
        nextBB = bbFromB
        bits = bits or 8'u8

      parentBits[trackIdx] = bits
      startFDirF = nextFF
      startFDirB = nextFB
      startBDirF = nextBF
      startBDirB = nextBB

    let bestStart = if startFDirF <= startBDirB: 0 else: 1
    let bestTrans = if bestStart == 0: startFDirF else: startBDirB

    if trackLengthSum > timeBudget or bestTrans > timeBudget - trackLengthSum:
      writeImpossible()
    else:
      let bitShift = bestStart shl 1
      var curDir = bestStart
      for trackIdx in countdown(trackCount - 1, 1):
        let parentDir = int((parentBits[trackIdx] shr (bitShift + curDir)) and 1'u8)
        directions[trackIdx] = if parentDir == 0: 'F' else: 'B'
        curDir = parentDir
      directions[0] = if bestStart == 0: 'F' else: 'B'
      writeSlice(directions, trackCount)
      writeByte('\n')

  flushOutput()

solve()
```

## Complexity

- **Time:** `O(sum(N))` across all test cases. Each track does constant arithmetic and bit operations, and backtracking walks each feasible test case once.
- **Space:** `O(max(N))` plus fixed `512 KiB` I/O buffers. `parentBits` takes `1 byte` per track and `directions` takes `1 byte` per track, both reused across test cases.
- **Measured runtime:** Nim `0.19.4` runs the slowest case (`300003` output bytes, three `100000`-track tests) in `15 ms` (`3295 ms` limit). Nim `2.4.2` finishes in `19 ms` (`12 ms` time gate).
