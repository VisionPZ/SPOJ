# LCPC12C — Johnny Listens to Music (SPOJ)

<https://www.spoj.com/problems/LCPC12C/>

## Problem

Each test case simulates `n` days starting from an empty stack of music tracks, driven by a generated sequence `R` of length `n` built from a seed ring `h` of size `m`. On each day, `R[i] mod 3` chooses one action: `0` adds the shortest stored track length to the total, `1` removes the most recently downloaded track, and `2` pushes a new track of length `R[i]`.

Print `k. S` for each test case `k` starting at `1`, where `S` is the total listening time. Empty-stack listens and deletes do nothing.

The problem constraints and judge limits appear below.

| Item | Limit |
|---|---|
| Test cases | `T` cases, each with `n`, `m`, and `m` integers `h[i]` |
| Array sizes | `1 <= n <= 10,000,000`, `1 <= m <= 50` |
| Track values | `0 <= h[i] <= 835,454,956` |
| Judge limit | 40 s, 1536 MB, 50000 B source |

Every track length fits in 32 bits, while the summed listening time requires a 64-bit integer.

The sample input and output:

```
2
6 6
8 5 2 4 8 9
10 4
9 4 3 10
```

```
1. 5
2. 52
```

## Idea

Think of a stack of boxes where each box carries the smallest number written on it or on any box beneath it. The program never prints a deleted track length, so it only needs that running minimum at every stack height. A single flat array (`minStack`) and a 50-element ring buffer (`ring`) process each day in `O(1)` time. A naive scan of the stack on every listen day takes `O(n^2)` time, which exceeds the 40 s limit when `n` reaches `10,000,000`. Tracking the running minimum per stack height keeps the entire simulation to one linear loop.

## Why It Works

1. Deleting a track always removes the top element, so every remaining stack prefix matches an earlier state.
2. Storing the prefix minimum at each height lets a listen read `minStack[stackTop]` in `O(1)` time and lets a delete restore the old minimum by decrementing `stackTop`.
3. Placing the sentinel `modBase` at `minStack[0]` ensures the first pushed track becomes `minStack[1]` without checking for an empty stack during a push.
4. Both `h[j]` and `h[s]` stay below `2^30`, so `(h[j] xor h[s]) + 13` never exceeds `1,073,741,836`, which fits in `int32` and is less than `2 * modBase`.
5. A single subtraction replaces `% modBase`, and wrapping `nextIndex` from `ringSize` to `0` replaces `% m`.
6. The largest possible sum stays below `10^7 * 835,454,956`, which fits easily inside signed `int64`.

The main variables in the simulation have these roles.

| Variable | Role |
|---|---|
| `ring` | Fixed 50-element `int32` buffer holding the evolving array `h` |
| `minStack` | Flat `int32` array where slot `k` stores the minimum length among the bottom `k` tracks |
| `stackTop` | Current number of tracks on the laptop |
| `totalSum` | Signed `int64` sum of listened track lengths for the active test case |

Together these four values hold the full state of one test case.

A script-traced run on both sample cases follows.

```
Case 1: n=6, h=[8, 5, 2, 4, 8, 9]
  day 0: R= 8 op=2 -> download (8)    min=8  sum=0
  day 1: R= 5 op=2 -> download (5)    min=5  sum=0
  day 2: R= 2 op=2 -> download (2)    min=2  sum=0
  day 3: R= 4 op=1 -> delete (2)      min=5  sum=0
  day 4: R= 8 op=2 -> download (8)    min=5  sum=0
  day 5: R= 9 op=0 -> listen (5)      min=5  sum=5
  output: 1. 5
Case 2: n=10, h=[9, 4, 3, 10]
  day 0: R= 9 op=0 -> listen (empty)  min=-  sum=0
  day 1: R= 4 op=1 -> delete (empty)  min=-  sum=0
  day 2: R= 3 op=0 -> listen (empty)  min=-  sum=0
  day 3: R=10 op=1 -> delete (empty)  min=-  sum=0
  day 4: R=26 op=2 -> download (26)   min=26 sum=0
  day 5: R=20 op=2 -> download (20)   min=20 sum=0
  day 6: R=22 op=1 -> delete (20)     min=26 sum=0
  day 7: R=29 op=2 -> download (29)   min=26 sum=0
  day 8: R=27 op=0 -> listen (26)     min=26 sum=26
  day 9: R=15 op=0 -> listen (26)     min=26 sum=52
  output: 2. 52
```

Notice how day 3 of Case 1 deletes `2` and immediately exposes `5`, and days 0 to 3 of Case 2 ignore empty operations.

## Code

**Sentinel reset and buffer reuse.** Grows `minStack` only when a test case needs more slots than any earlier case, and resets the sentinel and counters.

```nim
    if dayCount + 1 > stackCap:
      stackCap = dayCount + 1
      minStack.setLen(stackCap)
    minStack[0] = modBase
    var stackTop = 0
    var ringIndex = 0
    var totalSum: int64 = 0
```

This avoids reallocating up to 40 MB between repeated cases. Resetting `minStack[0]`, `stackTop`, `ringIndex`, and `totalSum` stops any state from leaking across cases.

**Daily generator and min-stack loop.** Advances the ring in place without division and executes the listen, delete, or download action in constant time.

```nim
    for day in 0 ..< dayCount:
      let currentValue = ring[ringIndex]
      var nextIndex = ringIndex + 1
      if nextIndex == ringSize:
        nextIndex = 0
      var nextValue = (currentValue xor ring[nextIndex]) + stepAddend
      if nextValue >= modBase:
        nextValue -= modBase
      ring[ringIndex] = nextValue
      ringIndex = nextIndex
      let action = currentValue mod 3
      if action == 0:
        if stackTop > 0:
          totalSum += int64(minStack[stackTop])
      elif action == 1:
        if stackTop > 0:
          dec stackTop
      else:
        let prevMin = minStack[stackTop]
        inc stackTop
        if currentValue < prevMin:
          minStack[stackTop] = currentValue
        else:
          minStack[stackTop] = prevMin
```

The loop runs exactly `dayCount` times. Saving `currentValue` before overwriting `ring[ringIndex]` preserves the statement order, and the conditional subtract is exact because `nextValue` stays strictly below `2 * modBase`. Each iteration costs `O(1)` time.

**Buffered output formatting.** Appends `k. S\n` into a single reusable buffer and flushes in `256 KiB` blocks (`flushBlockBytes = 1 shl 18`).

```nim
    appendInt(outputBuffer, int64(caseIndex))
    outputBuffer.add '.'
    outputBuffer.add ' '
    appendInt(outputBuffer, totalSum)
    outputBuffer.add '\n'
    flushOutput(outputBuffer, false)
  flushOutput(outputBuffer, true)
```

Using `int64` prevents overflow on sums up to `10^16` even on 32-bit targets. The final flush writes any remaining bytes before the program exits.

## Complexity

Each phase scales cleanly with the input parameters.

| Phase | Time | Space |
|---|---|---|
| Input read | `O(input bytes)` | `O(input bytes)` |
| Per-case simulation | `O(n)` (`O(1)` per day) | `O(max n)` for `minStack`, `O(1)` for `ring` |
| Output write | `O(T log S)` | `O(1)` (`1 shl 18` buffer) |

No sorting, heap, or hash table appears in any phase.

The total asymptotic bounds follow.

| Measure | Big O |
|---|---|
| Time | `O(sum(n) + input bytes)` |
| Space | `O(max(n) + input bytes)` |

A naive stack scan costs `O(n^2)` per case, while the flat min-stack solves `n = 10,000,000` in one linear pass with about `40 MB` of stack memory.
