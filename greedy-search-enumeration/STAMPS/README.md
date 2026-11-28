# STAMPS — Stamps (SPOJ)

<https://www.spoj.com/problems/STAMPS/>

## Problem

Given a stamp target and a list of stamp counts offered by friends, find the smallest number of friends needed to reach the target, or report `impossible`.

Input starts with scenario count `t`, then each scenario gives `need` and `friendCount` followed by `friendCount` integers. Output prints `Scenario #i:` on one line, the minimum friend count or `impossible` on the next line, and a blank line after every scenario.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| friends per scenario `N` | `1 <= N <= 1000` |
| target `need` | positive integer |
| judge limits | 1 s, 1536 MB |

One descending pass over the sorted offers solves each scenario.

Sample in, sample out:

```
3
100 5
27 68 39 4 51
100 1
10
30 3
10 10 10
```

```
Scenario #1:
2

Scenario #2:
impossible

Scenario #3:
3

```

## Idea

Sort the offers and pick the largest first, like paying a bill using your biggest banknotes before touching small change.

The algorithm is greedy selection after sorting (`O(N log N)` per scenario). A single `offers` array is resized in place and reused across scenarios.

Searching subsets of friends explores up to `2^N` combinations instead of one sort and linear scan.

## Why It Works

Two facts prove the greedy choice.

1. Any subset of `m` friends has total at most the sum of the `m` largest offers.
2. If the sum of all offers stays below `need`, no subset can reach `need`, so checking `totalAvailable < need` catches `impossible` before sorting.

This table lists the greedy loop variables.

| term | meaning |
|---|---|
| `totalAvailable` | sum of all `friendCount` offers as 64-bit integer |
| `collected` | running sum of the largest offers chosen so far |
| `friendsUsed` | count of friends added to `collected` |

Watch the first sample scenario pick from largest to smallest:

```
offers = [27, 68, 39, 4, 51], need = 100
sorted = [4, 27, 39, 51, 68]
pick 68 -> collected = 68, friendsUsed = 1  (< 100)
pick 51 -> collected = 119, friendsUsed = 2 (>= 100, stop)
```

Accumulating `totalAvailable` and `collected` in `int64` prevents overflow when stamp sums exceed `2^31 - 1`.

## Code

**Reusable buffer and feasibility check.** Summing offers during input lets impossible cases skip sorting.

```nim
var offers: seq[int]
var outputBuffer = ""

for scenarioIdx in 1 .. scenarioCount:
  let targetStamps = nextInt(inputData, scanPos)
  let friendCount = nextInt(inputData, scanPos)
  offers.setLen friendCount
  var totalAvailable = 0'i64
  for friendIdx in 0 ..< friendCount:
    let offer = nextInt(inputData, scanPos)
    offers[friendIdx] = offer
    totalAvailable = totalAvailable + int64(offer)
```

Calling `offers.setLen friendCount` reuses the same sequence memory across every scenario.

**Greedy pick.** Sorting ascending and scanning backward avoids allocating a second reversed array.

```nim
  outputBuffer.add "Scenario #"
  outputBuffer.add $scenarioIdx
  outputBuffer.add ":\n"
  if totalAvailable < int64(targetStamps):
    outputBuffer.add "impossible\n\n"
  else:
    offers.sort(system.cmp[int])
    var collected = 0'i64
    var friendsUsed = 0
    var offerIdx = friendCount - 1
    while offerIdx >= 0 and collected < int64(targetStamps):
      collected = collected + int64(offers[offerIdx])
      friendsUsed = friendsUsed + 1
      offerIdx = offerIdx - 1
    outputBuffer.add $friendsUsed
    outputBuffer.add "\n\n"
```

Every branch ends with `\n\n` so every scenario—including the last—is followed by one blank line.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| feasibility check | `O(N)` per scenario | `O(N)` reusable |
| sort and greedy scan | `O(N log N)` when feasible | constant extra |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(t * N log N)` for `t` scenarios of size `N` |
| space | `O(N + input bytes)` |

Exhaustive subset search costs `O(2^N)` per scenario, while sorting reduces the choice to one backward scan.
