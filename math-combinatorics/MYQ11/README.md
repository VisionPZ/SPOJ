# MYQ11 — The Lazy Gamer (SPOJ)

<https://www.spoj.com/problems/MYQ11/>

## Problem

A screen has `X` rows and `Y` columns, with `N` blocked pixels above row `0`. A ball launches at 45 degrees from a stationary reflector of length `L` below row `0`. Print the maximum travel distance for each `L` before missing the reflector, or `0` if every launch loops forever.

The bounds from the statement:

| Item | Bound |
|---|---|
| Screen size | `1 <= X, Y <= 1000` |
| Obstacles | `0 <= N <= (X - 1) * Y` (none in row `0`) |
| Queries | `1 <= Q <= 1000`, positive integer `L` |
| Judge limit | `0.100s-1s` time, `50000B` source |

The `100 ms` lower time limit and `1000 x 1000` screen drive the design.

The sample case:

```
3 4
1
2 3
1
3
```

```
6
```

## Idea

The interior bounces never depend on the reflector position. Precompute where each bottom launch returns to row `0`, like mapping bus stops before picking a pass zone. Then walk each launch through its stops to score valid length ranges, skipping per-query pixel simulation.

That drops the work from `O(Q * X * Y^2)` to `O(X * Y + Y^2 + Q)`.

## Why It Works

Four facts prove the reduction.

1. Every diagonal move changes `x + y` by `0`, `+2`, or `-2`, so `(x + y) mod 2` stays constant along any path.
2. Each interior state `(x, y, dir)` has one deterministic next state, so memoizing on a flat array visits each state at most once per parity.
3. For launch `u`, stop `i` is the first miss for reflector `[r, R]` when `[lo, hi]` lies inside `[r, R]` and `c` lies outside.
4. Valid lengths `L` form one contiguous range `[hi - lo + 1, lHi]`. Here `lHi` equals `Y - 1 - c` for `c < lo`, or `c` for `c > hi`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `memo` | packed `(dist, landId)` per state for one parity |
| `nextLaunch` | bottom-row launch state after a reflector bounce |
| `edgeDist` | diagonal steps in one interior excursion |
| `rectBest` | maximum score recorded for range `[lLo, lHi]` |
| `ansByLen` | final maximum score for each reflector length `L` |

Each `rectBest` cell covers a whole range of `L` in constant time.

A script-traced worked example from `gen.py`:

```
start (0, 1) dir (+1, +1) reflector [0, 2]
step 1: (1, 2) dir (+1, +1)
bounce obs (2, 3) at (1, 2) -> dir (-1, -1) dist=1
step 2: (0, 1) dir (-1, -1)
reflect bottom (0, 1) -> dir (+1, -1) dist=2
step 3: (1, 0) dir (+1, -1)
bounce side (1, 0) -> dir (+1, +1) dist=3
step 4: (2, 1) dir (+1, +1)
bounce top (2, 1) -> dir (-1, +1) dist=4
step 5: (1, 2) dir (-1, +1)
step 6: (0, 3) dir (-1, +1)
finish (0, 3) outside [0, 2] score=6
```

Bouncing off `(2, 3)` returns the ball to `(0, 1)` so the reflector sends it on a 4-step loop to `(0, 3)`, giving `6`.

## Code

**Interior bounce trace.** This loop advances a launch until it reaches row `0`, a cached state, or an interior cycle.

```nim
          let bx = x + 1
          let by = cy + 1
          let rowCur = bx * stride + by
          let rowNext = rowCur + dx * stride
          let bv = blocked[rowNext] != 0
          let bh = blocked[rowCur + dy] != 0
          var stepW = 0'u8
          var nextState = cur
          if bv and bh:
            d = d xor 3
            nextState = int32((cell shl 2) or d)
          elif bv:
            d = d xor 2
            nextState = int32((cell shl 2) or d)
          elif bh:
            d = d xor 1
            nextState = int32((cell shl 2) or d)
          elif blocked[rowNext + dy] != 0:
            d = d xor 3
            nextState = int32((cell shl 2) or d)
          else:
            x += dx
            cy += dy
            cell = x * halfCols + (cy shr 1)
            nextState = int32((cell shl 2) or d)
            stepW = 1
          stackState[top] = cur
          stackStep[top] = stepW
          inc top
          cur = nextState
```

Padding `blocked` with a border eliminates bounds checks inside the loop. An explicit stack handles chains of `2 * 10^6` states without recursion. In-place bounces carry weight `0`, while diagonal moves carry weight `1`.

**Range expansion walk.** This loop follows each launch through its bottom-row returns and records the valid length range for each new extreme column.

```nim
  var stamp = 0'i32
  for u in 0..<totalNodes:
    inc stamp
    var cur = u
    var lo = u shr 1
    var hi = lo
    var curDist = 0'i32
    seenLaunch[cur] = stamp
    while true:
      let nxt = int(nextLaunch[cur])
      if nxt < 0:
        break
      let c = int(landCol[cur])
      let d = curDist + edgeDist[cur]
      if c < lo:
        let lLo = hi - lo + 1
        let lHi = width - 1 - c
        let idx = lLo * maxStrideB + lHi
        if d > rectBest[idx]:
          rectBest[idx] = d
        lo = c
      elif c > hi:
        let lLo = hi - lo + 1
        let lHi = c
        let idx = lLo * maxStrideB + lHi
        if d > rectBest[idx]:
          rectBest[idx] = d
        hi = c
      curDist = d
      cur = nxt
      if seenLaunch[cur] == stamp:
        break
      seenLaunch[cur] = stamp
```

Each launch visits at most `Y` nodes because every bounce keeps the same parity. Stopping on `seenLaunch[cur] == stamp` prevents infinite loops on bounce cycles. Updating `rectBest` takes constant time per extreme expansion.

**2D suffix sweep.** This double loop converts range records into the best answer for every reflector length `L`.

```nim
  for lLo in 1..<width:
    var rowMax = 0'i32
    let rowOff = lLo * maxStrideB
    for lHi in countdown(width - 1, lLo):
      let v = rectBest[rowOff + lHi]
      if v > rowMax:
        rowMax = v
      if rowMax > ansByLen[lHi]:
        ansByLen[lHi] = rowMax
```

Scanning `lHi` downward lets `rowMax` carry every rectangle with `lLo <= L <= lHi` into `ansByLen[L]`. The inner loop reads contiguous memory in `O(Y^2)` total time.

**Clamped query reader.** This scanner prevents integer overflow when a query specifies a huge reflector length `L`.

```nim
proc nextClampedInt(limit: int): int =
  let n = inputData.len
  while scanPos < n and (inputData[scanPos] < '0' or inputData[scanPos] > '9'):
    inc scanPos
  var value = 0
  while scanPos < n and inputData[scanPos] >= '0' and inputData[scanPos] <= '9':
    let digit = ord(inputData[scanPos]) - 48
    if value < limit:
      value = value * 10 + digit
      if value > limit:
        value = limit
    inc scanPos
  return value
```

Any length `L >= width` covers the entire bottom row and always scores `0`. Clamping at `width` keeps arithmetic within machine integer bounds in `O(1)` per digit.

## Complexity

The work breaks into four linear or quadratic phases.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | input buffer + `O(X * Y)` grid |
| Interior trace | `O(X * Y)` | `O(X * Y)` memo and stack |
| Bounce sweep | `O(Y^2)` | `O(Y^2)` table `rectBest` |
| Queries and output | `O(Q)` | `1 shl 18` output buffer |

Separating the two parities cuts the memo and stack arrays in half.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(X * Y + Y^2 + Q)` |
| Space | `O(X * Y + Y^2)` |

Naive simulation per query runs in `O(Q * X * Y^2)`, whereas precomputing bounces answers every query in `O(1)`.
