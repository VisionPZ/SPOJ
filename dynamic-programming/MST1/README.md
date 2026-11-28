# MST1 — Minimum Step To One (SPOJ)

<https://www.spoj.com/problems/MST1/>

## Problem

Given a positive integer `N`, find the minimum number of steps to reduce `N` to `1` by subtracting `1`, dividing by `2` when even, or dividing by `3` when divisible by `3`.

Input starts with test count `T`, followed by `T` lines each holding one integer `N`. Output prints `Case i: ans` on its own line for each test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `T` | `1 <= T <= 100` |
| start value `N` | `1 <= N <= 2 * 10^7` |
| judge limits | 1 s, 1536 MB |

Top-down memoized division jumps skip building a 20-million-entry table.

Sample in, sample out:

```
3
1
4
7
```

```
Case 1: 0
Case 2: 2
Case 3: 3
```

## Idea

Jump straight down to `N / 2` and `N / 3` using `N mod 2` or `N mod 3` unit steps, like taking express highway exits instead of walking every milepost from `1` to `20 000 000`.

The algorithm is top-down memoized recursion (`O((log N)^2)` distinct states per query). Caching visited values in one hash table shares subproblems across all `T` queries.

Filling a bottom-up DP array up to `2 * 10^7` allocates 80 MB and touches twenty million entries even when `T <= 100`.

## Why It Works

Two facts guarantee optimality.

1. Performing `r` consecutive `-1` steps before dividing by `d` (for `d` in `{2, 3}`) only ever saves work when `r = N mod d`, because subtracting `d` or more before dividing by `d` costs at least `d + 1` steps instead of `1` division plus `1` subtraction after dividing.
2. Stopping at `value <= 1` with `0` steps forces every subproblem strictly below `value`, so memoized recursion terminates cleanly.

This table names the two transition choices at `value`.

| branch | cost |
|---|---|
| `viaTwo` | `(value mod 2) + 1 + minSteps(value div 2)` |
| `viaThree` | `(value mod 3) + 1 + minSteps(value div 3)` |

Trace the sample `N = 7`:

```
minSteps(7):
  viaTwo   = 1 + 1 + minSteps(3) = 2 + 1 = 3  (7 -> 6 -> 3 -> 1)
  viaThree = 1 + 1 + minSteps(2) = 2 + 1 = 3  (7 -> 6 -> 2 -> 1)
minSteps(7) = 3
```

Reaching `value <= 1` covers `N = 1` (`0` steps) directly without touching `memo`.

## Code

**Memoized jumps.** Each call checks `memo`, branches on dividing by `2` or `3`, and stores the smaller cost.

```nim
var memo = initTable[int, int]()

proc minSteps(value: int): int =
  if value <= 1:
    return 0
  if memo.hasKey(value):
    return memo[value]
  let viaTwo = (value mod 2) + 1 + minSteps(value div 2)
  let viaThree = (value mod 3) + 1 + minSteps(value div 3)
  let best = if viaTwo < viaThree: viaTwo else: viaThree
  memo[value] = best
  return best
```

Each visited integer is a quotient `floor(N / (2^a * 3^b))`, at most `25 * 16 = 400` states per query.

**Driver.** Answers format as `Case i: ans` and flush in 128 KiB blocks.

```nim
var scanPos = 0
let caseCount = nextInt(inputData, scanPos)
var outputBuffer = ""
for caseIdx in 1 .. caseCount:
  let startValue = nextInt(inputData, scanPos)
  outputBuffer.add "Case "
  outputBuffer.add $caseIdx
  outputBuffer.add ": "
  outputBuffer.add $minSteps(startValue)
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Keeping `memo` global lets later test cases reuse subproblems already solved by earlier ones.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| `T` queries | `O(T * (log N)^2)` unique states | `O(T * (log N)^2)` table entries |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(T * (log N)^2)` |
| space | `O(T * (log N)^2 + input bytes)` |

A full `2 * 10^7` bottom-up DP table costs `O(N)` time and `O(N)` space, whereas quotient memoization touches a few hundred integers total.
