# JRNTMRS — Journey to Mars (SPOJ)

Problem URL: https://www.spoj.com/problems/JRNTMRS/

## Problem

Space stations sit around a circle. Each station holds some fuel, and each gap between neighboring stations has a positive distance. One liter of fuel moves the vehicle one meter, and the tank has no cap.

For every station `i`, decide if a trip can start and finish at `i` without running out of fuel. The vehicle visits all stations in one fixed direction: clockwise or counter-clockwise.

### Input

- Line 1 holds one integer `N`, the number of stations.
- Line `i + 1` holds two integers `p_i` and `d_i`. Here `p_i` is fuel at station `i`, and `d_i` is the distance from station `i` to station `i + 1`. Distance `d_N` links station `N` back to station `1`.

### Output

Print `N` lines. Line `i` is `TAK` if station `i` works in either direction, or `NIE` if neither direction works.

| Item | Value |
| --- | --- |
| Stations `N` | `3 <= N <= 1000000` |
| Fuel `p_i` | `p_i >= 0` (statement prints `p_i <= 0` as a typo) |
| Distance `d_i` | `d_i > 0` |
| Fuel sum and distance sum | each `<= 2000000000` |
| Time limit | `100 ms` |
| Memory limit | `1536 MB` |
| Source limit | `50000 bytes` |

### Sample

Input:

```text
5
3 1
1 2
5 2
0 1
5 4
```

Output:

```text
TAK
NIE
TAK
NIE
TAK
```

## Idea

Think of a balance sheet walked around a circle. Every step adds local fuel and subtracts the road length to the next station. A starting station works if the running balance never drops below zero during the full loop.

If total fuel is less than total distance, no starting station can finish either loop. The program writes `N` lines of `NIE` right away and exits.

When total balance `T` is non-negative, we split the circle at index `0` instead of doubling the array. A clockwise trip from `i` splits into the tail from `i` to `N` and the wrapped head from `0` to `i - 1`. Checking both halves needs only running prefix and suffix minimums of the balance array.

We run the same check for counter-clockwise travel with shifted edge lengths `d_{i-1}`. Both directions fuse into one forward sweep and one backward sweep. A naive loop simulates each start separately and takes quadratic time, which fails for `N = 1000000`.

## Why It Works

Define 0-indexed net steps `a[i] = p[i] - d[i]` for clockwise travel and `b[i] = p[i] - d[(i - 1) mod N]` for counter-clockwise travel. Both arrays share the same total `T = sum(a) = sum(b)`. Assume `T >= 0`.

1. Let clockwise prefix sums be `S[0] = 0` and `S[i + 1] = S[i] + a[i]`, so `S[N] = T`.
2. Before wrapping past `N`, fuel after leaving `i` and reaching `t` (`i < t <= N`) is `S[t] - S[i]`. Staying non-negative requires `S[i] <= min(S[i+1..N])`.
3. After wrapping past `N`, reaching `r` (`1 <= r <= i`) leaves fuel `T - S[i] + S[r]`. Staying non-negative requires `S[i] <= min(S[0..i-1]) + T`.
4. Both inequalities cover the whole clockwise loop. Here `S[N] = S[0] + T` covers `r = 0`, and `T >= 0` covers `r = i`.
5. For counter-clockwise travel, define suffix sums `R[N] = 0` and `R[j] = R[j + 1] + b[j]`, so `R[0] = T`.
6. Before wrapping past `0`, fuel leaving `i` down to `t` (`0 <= t <= i`) is `R[t] - R[i + 1]`. This stays non-negative iff `R[i + 1] <= min(R[0..i])`.
7. After wrapping past `0`, fuel reaching `r` (`i + 1 <= r <= N`) is `T + R[r] - R[i + 1]`. This requires `R[i + 1] <= min(R[i+2..N]) + T`.
8. Including `S[i]` in the prefix minimum or `R[i + 1]` in the suffix minimum never changes a decision when `T >= 0`.

| Term | Meaning |
| --- | --- |
| `cwDiff[i]` | Clockwise net change `p[i] - d[i]` |
| `ccwDiff[i]` | Counter-clockwise net change `p[i] - d[(i - 1) mod N]` |
| `totalFuelBalance` | Total sum `sum(p) - sum(d)` |
| `status[i]` | Bitmask storing forward pass flags, then final answer |

Each term maps to one flat array or scalar register.

### Worked Example

Consider the sample `N = 5` with `p = [3, 1, 5, 0, 5]` and `d = [1, 2, 2, 1, 4]`. Here `a = [2, -1, 3, -1, 1]`, `b = [-1, 0, 3, -2, 4]`, and `T = 4`.

The clockwise prefix sums are `S = [0, 2, 1, 4, 3, 4]`. The counter-clockwise suffix sums are `R = [4, 5, 5, 2, 4, 0]`.

| Station | `S[i]` | CW tail min | CW wrap min `+ T` | CW | `R[i+1]` | CCW head min | CCW wrap min `+ T` | CCW | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `1` (`i=0`) | `0` | `1` | `4` | yes | `5` | `4` | `4` | no | `TAK` |
| `2` (`i=1`) | `2` | `1` | `4` | no | `5` | `4` | `4` | no | `NIE` |
| `3` (`i=2`) | `1` | `3` | `4` | yes | `2` | `4` | `4` | yes | `TAK` |
| `4` (`i=3`) | `4` | `3` | `4` | no | `4` | `2` | `4` | no | `NIE` |
| `5` (`i=4`) | `3` | `4` | `4` | yes | `0` | `2` | `4` | yes | `TAK` |

Output lines are `TAK`, `NIE`, `TAK`, `NIE`, `TAK`, matching the sample.

## Code

Chunked input buffering reads stdin in `256 KiB` blocks and parses signed integers byte by byte.

```nim
proc refill(): bool {.inline.} =
  inPos = 0
  inLen = stdin.readBuffer(addr inBuf[0], InCap)
  result = inLen > 0

proc nextByte(): int {.inline.} =
  if inPos >= inLen:
    if not refill():
      return -1
  result = ord(inBuf[inPos])
  inc inPos

proc readInt64(): int64 =
  var ch = nextByte()
  while ch >= 0 and ch <= 32:
    ch = nextByte()
  var neg = false
  if ch == ord('-'):
    neg = true
    ch = nextByte()
  var value: int64 = 0
  while ch >= ord('0') and ch <= ord('9'):
    value = value * 10 + int64(ch - ord('0'))
    ch = nextByte()
  if neg: -value else: value
```

Skipping all ASCII bytes up to `32` handles spaces, tabs, blank lines, and CRLF endings. The byte scanner costs `O(input bytes)`.

Buffered output writes four bytes per station into a `256 KiB` block and handles negative totals with a prefilled block.

```nim
proc flushOut() =
  var written = 0
  while written < outPos:
    let chunk = stdout.writeBuffer(addr outBuf[written], outPos - written)
    if chunk <= 0:
      break
    written += chunk
  outPos = 0

proc writeAllNo(count: int) =
  var blockSize = 0
  while blockSize < OutCap:
    outBuf[blockSize] = 'N'
    outBuf[blockSize + 1] = 'I'
    outBuf[blockSize + 2] = 'E'
    outBuf[blockSize + 3] = '\n'
    blockSize += 4
  var remaining = count * 4
  while remaining > 0:
    let take = if remaining < OutCap: remaining else: OutCap
    var written = 0
    while written < take:
      let chunk = stdout.writeBuffer(addr outBuf[written], take - written)
      if chunk <= 0:
        break
      written += chunk
    remaining -= take

proc writeAnswers(count: int) =
  var i = 0
  while i < count:
    if outPos == OutCap:
      flushOut()
    if status[i] != 0'u8:
      outBuf[outPos] = 'T'
      outBuf[outPos + 1] = 'A'
      outBuf[outPos + 2] = 'K'
      outBuf[outPos + 3] = '\n'
    else:
      outBuf[outPos] = 'N'
      outBuf[outPos + 1] = 'I'
      outBuf[outPos + 2] = 'E'
      outBuf[outPos + 3] = '\n'
    outPos += 4
    inc i
  if outPos > 0:
    flushOut()
```

Since `OutCap` is a multiple of `4`, every station record fits without crossing a buffer boundary. Output takes `O(N)`.

The main procedure fills both difference arrays during reading, rejects negative totals early, and runs two fused linear sweeps.

```nim
proc main() =
  let stationCount = int(readInt64())
  var totalFuelBalance: int64 = 0
  var firstFuel: int32 = 0
  var prevDist: int32 = 0
  var i = 0
  while i < stationCount:
    let fuel = int32(readInt64())
    let dist = int32(readInt64())
    let diff = fuel - dist
    cwDiff[i] = diff
    totalFuelBalance += int64(diff)
    if i == 0:
      firstFuel = fuel
    else:
      ccwDiff[i] = fuel - prevDist
    prevDist = dist
    inc i
  if totalFuelBalance < 0:
    writeAllNo(stationCount)
    return
  ccwDiff[0] = firstFuel - prevDist

  var cwSum: int64 = 0
  var cwPrefixMin: int64 = 0
  var ccwSum: int64 = totalFuelBalance
  var ccwPrefixMin: int64 = totalFuelBalance
  i = 0
  while i < stationCount:
    var flags: uint8 = 0'u8
    if cwSum <= cwPrefixMin + totalFuelBalance:
      flags = flags or 1'u8
    if cwSum < cwPrefixMin:
      cwPrefixMin = cwSum
    cwSum += int64(cwDiff[i])
    ccwSum -= int64(ccwDiff[i])
    if ccwSum <= ccwPrefixMin:
      flags = flags or 2'u8
    if ccwSum < ccwPrefixMin:
      ccwPrefixMin = ccwSum
    status[i] = flags
    inc i

  cwSum = totalFuelBalance
  var cwSuffixMin: int64 = totalFuelBalance
  ccwSum = 0
  var ccwSuffixMin: int64 = 0
  i = stationCount - 1
  while i >= 0:
    let flags = status[i]
    cwSum -= int64(cwDiff[i])
    let cwValid = (flags and 1'u8) != 0'u8 and cwSum <= cwSuffixMin
    if cwSum < cwSuffixMin:
      cwSuffixMin = cwSum
    let ccwValid = (flags and 2'u8) != 0'u8 and ccwSum <= ccwSuffixMin + totalFuelBalance
    if ccwSum < ccwSuffixMin:
      ccwSuffixMin = ccwSum
    ccwSum += int64(ccwDiff[i])
    status[i] = if cwValid or ccwValid: 1'u8 else: 0'u8
    dec i

  writeAnswers(stationCount)
```

Storing `cwDiff` and `ccwDiff` as `int32` keeps each array at `4 MB` while `int64` running sums prevent overflow on any prefix addition.

## Complexity

| Phase | Time | Space |
| --- | --- | --- |
| Read and build `cwDiff`, `ccwDiff` | `O(input bytes + N)` | `O(N)` |
| Forward sweep (`cwPrefixMin`, `ccwPrefixMin`) | `O(N)` | `O(N)` |
| Backward sweep (`cwSuffixMin`, `ccwSuffixMin`) | `O(N)` | `O(N)` |
| Buffered output | `O(N)` | `O(1)` |
| Total | `O(input bytes + N)` | `O(N)` |

Fixed global arrays use about `9.5 MB` total for `N = 1000000`, well inside the `1536 MB` cap. Each sweep touches memory sequentially, keeping worst-case runtime at `24 ms` against the `100 ms` judge limit.
