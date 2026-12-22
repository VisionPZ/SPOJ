# SLALOM2 — Slalom (SPOJ)

https://www.spoj.com/problems/SLALOM2/

## Problem

Given a starting point and a list of horizontal gates below it, find the shortest path through all gates in order.
The path can finish at any point on the last gate segment.

Input contains multiple test cases ending with a single `0`.
Each case starts with gate count `n`, followed by starting coordinates `(x, y)` and `n` gate lines `y x1 x2` with `x1 < x2`.
Gate heights strictly decrease below the starting height, and blank lines separate cases.

Output one distance per case within absolute or relative error `1e-7`.

This table lists the input bounds and judge limits.

| Item | Value |
| --- | --- |
| Gates per case `n` | `1` to `1000` |
| Coordinate range | `-500000` to `500000` |
| Gate ordering | Strictly decreasing `y` |
| Error tolerance | `1e-7` absolute or relative |
| Time limit | `2488 ms` |
| Source limit | `50000 bytes` |

The program reads all bytes once, parses floats with a hand scanner, and writes fixed 11-decimal lines from a buffered string.

Sample input:

```
2
0 2
1 1 2
0 0.5 3

3
0 4
3 1 2
2 -1 0
1 1 2

0
```

Sample output:

```
2.41421356237
4.24264068712
```

## Idea

Imagine pulling a taut string from the start through the narrowing corridor formed by the gate poles.
Each gate trims the visible fan of rays from the current corner `apex`, popping hidden poles in amortized `O(1)` time per gate.
Building a visibility graph over all `2n` poles costs `O(n^2)` time, while the funnel keeps total work linear.

## Why It Works

1. Shift every gate by `(-startX, -startY)` so the starting point sits at `(0, 0)`.
   Subtraction keeps coordinates smaller and improves cross-product accuracy inside `crossProduct`.
2. Maintain two convex chains starting at `apex`: `westChain` holds left poles (`x1`) and `eastChain` holds right poles (`x2`).
   Going down the course, `westChain` bends strictly west (`crossProduct < 0`) and `eastChain` bends strictly east (`crossProduct > 0`).
3. Adding `leftPole` pops any tail vertex of `westChain` where the path stops bending west.
   If `leftPole` crosses east of `eastChain`, the taut string wraps tightly around the front of `eastChain`.
   We add each popped segment length to `distToApex`, advance `apex`, and reset `westChain` to `[apex]`.
4. Adding `rightPole` mirrors step 3 against `eastChain` and `westChain`.
   Because `leftPole.x < rightPole.x` on the same horizontal line, vertices discarded for `leftPole` can never block `rightPole`.
5. After the last gate, every remaining ray inside the funnel reaches the finish segment directly.
   If `westChain` leans east of `apex.x`, the shortest path wraps forward along `westChain` until it stops moving east.
   If `eastChain` leans west of `apex.x`, it wraps forward along `eastChain` until it stops moving west.
6. Once neither wall leans past `apex.x`, a vertical drop of length `apex.y - lastGateY` lands straight on the finish line.
   A vertical segment is the shortest possible path to a horizontal line, and neither convex chain blocks it.
7. Each pole enters and leaves its chain at most once.
   Computing every distance with `hypot` avoids overflow or underflow on narrow vertical or horizontal gaps.

This table defines the key names used in the solver.

| Name | Meaning |
| --- | --- |
| `apex` | Last fixed corner of the taut path |
| `distToApex` | Total length accumulated up to `apex` |
| `westChain` | Convex chain of active left poles (`x1`) |
| `eastChain` | Convex chain of active right poles (`x2`) |
| `lastGateY` | Shifted height of the finish gate |

Both chains always share `apex` at their front indices `westHead` and `eastHead`.

This table traces the second sample shifted relative to `(0, 4)`.

| Step | New gate (shifted) | Action on funnel | `apex` | `distToApex` |
| --- | --- | --- | --- | --- |
| Start | none | Initialize both chains | `(0, 0)` | `0.00000000000` |
| Gate 1 | `y=-1, [1, 2]` | Append `(1, -1)` and `(2, -1)` | `(0, 0)` | `0.00000000000` |
| Gate 2 | `y=-2, [-1, 0]` | `(0, -2)` wraps past `(1, -1)` | `(1, -1)` | `1.41421356237` |
| Gate 3 | `y=-3, [1, 2]` | `(1, -3)` wraps past `(0, -2)` | `(0, -2)` | `2.82842712475` |
| Finish | `y=-3` | Walk `westChain` to `(1, -3)` | `(1, -3)` | `4.24264068712` |

Each corner adds `sqrt(2)`, producing `4.24264068712` at the finish gate.

## Code

Orientation test and segment distance helper:

```nim
proc crossProduct(origin, first, second: Point): float64 {.inline.} =
  (first.x - origin.x) * (second.y - origin.y) - (first.y - origin.y) * (second.x - origin.x)

proc pointDistance(first, second: Point): float64 {.inline.} =
  hypot(second.x - first.x, second.y - first.y)
```

- `crossProduct` returns positive values when `origin -> first -> second` turns toward larger `x` while heading down.
- `pointDistance` delegates to `hypot` for accurate Euclidean lengths at extreme aspect ratios.

Left-pole funnel update inside `solveCase`:

```nim
    while westTail > westHead and crossProduct(westChain[westTail - 1], westChain[westTail], leftPole) >= 0.0:
      dec westTail
    var advancedWest = false
    while eastHead < eastTail and crossProduct(apex, eastChain[eastHead + 1], leftPole) >= 0.0:
      distToApex += pointDistance(apex, eastChain[eastHead + 1])
      inc eastHead
      apex = eastChain[eastHead]
      advancedWest = true
    if advancedWest:
      westHead = 0
      westTail = 0
      westChain[0] = apex
    inc westTail
    westChain[westTail] = leftPole
```

- The first loop restores strict convexity along `westChain`.
- The second loop advances `apex` whenever `leftPole` bends past the front of `eastChain`.
- If `apex` moves, `westChain` resets to `[apex]` before appending `leftPole`.

Finish-line wrap and vertical drop:

```nim
  if westHead < westTail and westChain[westHead + 1].x > apex.x:
    while westHead < westTail and westChain[westHead + 1].x > apex.x:
      distToApex += pointDistance(apex, westChain[westHead + 1])
      inc westHead
      apex = westChain[westHead]
  elif eastHead < eastTail and eastChain[eastHead + 1].x < apex.x:
    while eastHead < eastTail and eastChain[eastHead + 1].x < apex.x:
      distToApex += pointDistance(apex, eastChain[eastHead + 1])
      inc eastHead
      apex = eastChain[eastHead]
  return distToApex + (apex.y - lastGateY)
```

- At most one chain can lean past the vertical line through `apex`.
- Walking that chain stops at the exact corner where a straight drop clears both walls.
- Adding `apex.y - lastGateY` gives the exact final leg, or `0` if `apex` already lies on the finish line.

## Complexity

This table summarizes time and memory costs per test case.

| Measure | Bound | Reason |
| --- | --- | --- |
| Time per case | `O(n)` | Each gate pole is pushed and popped at most once |
| Space | `O(n)` | Two fixed arrays of length `MaxGateCount = 1005` |
| Parsing and output | `O(input bytes)` | One bulk read, one pass over bytes, buffered writes |

All working arrays are reused across cases without heap allocations per case.
