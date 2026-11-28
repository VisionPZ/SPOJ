# KNAPSACK — The Knapsack Problem (SPOJ)

<https://www.spoj.com/problems/KNAPSACK/>

## Problem

Given a bag capacity `S` and `N` items each with an integer size and value, find the maximum total value of items that fit within `S`.

Input starts with `S` and `N`, followed by `N` lines each holding one item's size and value. Output prints one integer holding the maximum value.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| capacity `S` | `1 <= S <= 2000` |
| items `N` | `1 <= N <= 2000` |
| judge limits | 1 s, 1536 MB |

One 1D capacity array updated backward solves the 0/1 knapsack in linear memory.

Sample in, sample out:

```
4 5
1 8
2 4
3 0
2 5
2 3
```

```
13
```

## Idea

Keep one best-value row for capacities `0 .. S` and sweep backward for each item, like updating a price sheet from top budget down so each item is counted at most once.

The algorithm is 0/1 knapsack dynamic programming compressed to a 1D array. Each item inspects `S - itemSize + 1` capacities in constant time each.

Branching on take-or-skip recursively explores up to `2^N` subsets instead of `N * S` capacity slots.

## Why It Works

Two facts carry the 1D compression.

1. When processing item `k`, `bestValue[cap - itemSize]` still holds the best value using items `1 .. k - 1` because `cap` walks downward from `S` to `itemSize`.
2. Walking upward would reuse item `k` multiple times (unbounded knapsack), violating the single-copy rule.

This table names the terms in the transition.

| term | meaning |
|---|---|
| `bestValue[cap]` | best value for capacity `cap` before adding the current item |
| `bestValue[cap - itemSize] + itemValue` | value achieved by packing the current item |
| `cap >= itemSize` | lower bound where the current item fits |

Watch the sample (`S = 4`) update across the first four items:

```
init         : [0, 0, 0,  0,  0]
item (1, 8)  : [0, 8, 8,  8,  8]
item (2, 4)  : [0, 8, 8, 12, 12]
item (3, 0)  : [0, 8, 8, 12, 12]
item (2, 5)  : [0, 8, 8, 13, 13]
```

Items whose `itemSize > capacity` make `while cap >= itemSize` execute zero iterations and are skipped automatically.

## Code

**State array.** One zero-initialized array of length `capacity + 1` holds every capacity state.

```nim
var scanPos = 0
let capacity = nextInt(inputData, scanPos)
let itemCount = nextInt(inputData, scanPos)
var bestValue = repeat(0, capacity + 1)
```

Only `16 KB` of capacity entries are allocated instead of an `N * S` 2D grid.

**Backward sweep.** Streaming each item straight from `inputData` avoids storing a separate item list.

```nim
for _ in 1 .. itemCount:
  let itemSize = nextInt(inputData, scanPos)
  let itemValue = nextInt(inputData, scanPos)
  var cap = capacity
  while cap >= itemSize:
    let candidate = bestValue[cap - itemSize] + itemValue
    if candidate > bestValue[cap]:
      bestValue[cap] = candidate
    cap = cap - 1

stdout.write $bestValue[capacity] & "\n"
```

Because `bestValue` is monotone non-decreasing, `bestValue[capacity]` holds the exact optimum.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| DP sweep | `O(N * S)` comparisons | `O(S)` integers |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(N * S)` |
| space | `O(S + input bytes)` |

Exhaustive subset search takes `O(2^N)` time, while dynamic programming cuts the work to `N * S <= 4 * 10^6` steps.
