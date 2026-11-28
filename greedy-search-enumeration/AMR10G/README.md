# AMR10G — Christmas Play (SPOJ)

<https://www.spoj.com/problems/AMR10G/>

## Problem

Given `N` student heights and a group size `K`, choose `K` students so the difference between the tallest and shortest chosen student is as small as possible.

Input starts with test count `T`, then each case gives `N` and `K` followed by `N` heights. Output prints one minimum difference per test case.

This table lists the input bounds and judge limits.

| item | bound |
|---|---|
| test cases `T` | `<= 30` |
| students `N`, pick `K` | `1 <= K <= N <= 20 000` |
| height | `1 <= height <= 10^9` |
| judge limits | 1 s, 1536 MB |

One sort plus a fixed-width sliding window finds the tightest group in linear scan time.

Sample in, sample out:

```
3
3 1
2 5 4
3 2
5 2 4
3 3
3 2 5
```

```
0
1
3
```

## Idea

Line everyone up shortest to tallest and slide a `K`-person frame across the line, like checking every `K`-seat block on a bleacher to find the narrowest spread.

The algorithm is ascending sort plus a sliding window of width `K`. Reusing a single `heights` array across all `T` cases prevents repeated heap allocations.

Testing every `K`-element subset checks `C(N, K)` combinations instead of `N - K + 1` contiguous windows.

## Why It Works

Two facts guarantee an optimal contiguous block.

1. After sorting heights in non-decreasing order, any `K` elements spanning `heights[a]` to `heights[b]` satisfy `b - a >= K - 1`, so `heights[b] - heights[a] >= heights[a + K - 1] - heights[a]`.
2. Therefore at least one optimal `K`-tuple is a contiguous window `heights[leftIdx .. leftIdx + K - 1]`.

This table names the window terms.

| term | meaning |
|---|---|
| `heights[leftIdx]` | shortest student in the current window |
| `heights[leftIdx + pickCount - 1]` | tallest student in the current window |
| `minSpread` | smallest `tallest - shortest` seen so far |

Check the sample `N = 3, K = 2` on `[5, 2, 4]`:

```
sorted = [2, 4, 5]
window [2, 4] -> spread = 4 - 2 = 2
window [4, 5] -> spread = 5 - 4 = 1  (minimum)
```

When `K = 1`, `heights[0] - heights[0] = 0` immediately gives `0`.

## Code

**Reusable sort buffer.** Each case resizes `heights` in place and sorts ascending.

```nim
  let kidCount = nextInt(inputData, scanPos)
  let pickCount = nextInt(inputData, scanPos)
  heights.setLen kidCount
  for idx in 0 ..< kidCount:
    heights[idx] = nextInt(inputData, scanPos)
  heights.sort(system.cmp[int])
```

Parsing into `heights` in place eliminates per-case token arrays.

**Sliding window.** One pass checks all `kidCount - pickCount + 1` windows and buffers output in 128 KiB blocks.

```nim
  var minSpread = heights[pickCount - 1] - heights[0]
  for leftIdx in 1 .. kidCount - pickCount:
    let spread = heights[leftIdx + pickCount - 1] - heights[leftIdx]
    if spread < minSpread:
      minSpread = spread
  outputBuffer.add $minSpread
  outputBuffer.add "\n"
  if outputBuffer.len >= flushBlockBytes:
    stdout.write outputBuffer
    outputBuffer.setLen 0
```

Initializing `minSpread` from window `0` handles `pickCount == kidCount` and `pickCount == 1` with no extra branch.

## Complexity

This table summarizes time and space across every phase.

| phase | time | space |
|---|---|---|
| input read | one pass over input bytes | input bytes |
| sort per case | `O(N log N)` | `O(N)` reusable buffer |
| window sweep | `O(N)` | constant |
| output write | one write per 128 KiB block | 128 KiB |

This table states the asymptotic bounds.

| measure | Big O |
|---|---|
| time | `O(T * N log N)` |
| space | `O(N + input bytes)` |

Enumerating subsets costs `O(C(N, K))` per case, whereas sorting collapses the search to `O(N)` windows.
