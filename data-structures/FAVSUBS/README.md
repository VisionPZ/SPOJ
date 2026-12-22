# FAVSUBS — Favorite Sub Hair (SPOJ)

https://www.spoj.com/problems/FAVSUBS/

## Problem

Given an array `A` of `N` colored beads and a list `B` of `K` favorite colors, count contiguous subarrays (slices) of `A` that contain every color in `B` at least once. Two subarrays differ when their start or end index differs.

The input gives `T` test cases, each preceded by a blank line. Output one integer per test case on its own line.

This table lists the input bounds and judge limits.

| Constraint | Value |
|---|---|
| `T` | around 10 |
| `N` | 1 to 100,000 |
| `K` | 1 to 1,000 |
| `A[i]`, `B[j]` | -2,000,000 to 2,000,000 |
| Time limit | 0.306 s |
| Memory limit | 1536 MB |
| Source limit | 50000 B |

The tight 0.306 s limit and 5,000,050,000 possible subarrays force linear time and 64-bit answers.

Sample input:

```text
3

4
1 2 3 1
2
1 2

6
10 20 30 40 50 60
1
20

5
1 2 3 4 5
2
2 6
```

Sample output:

```text
4
10
0
```

## Idea

Slide a paper frame along the bead string and mark off each favorite color as it enters the right edge. Whenever the frame holds every favorite color, pull the left edge forward until one favorite color drops out. That is the sliding-window (two-pointer) algorithm, and each bead enters and leaves the frame at most once.

Checking every start-end pair tests `O(N^2)` subarrays and times out at `N = 100,000`. Because every color fits in `-2,000,000..2,000,000`, a direct lookup array maps each color to a compact favorite slot in constant time.

When the left edge stops, every start index strictly before it still forms a valid subarray ending at the current right edge.

## Why It Works

1. The array `colorSlot` shifts every color by `ColorOffset` (2,000,000) into `0..4,000,000`. Favorite colors receive unique slot ids `1..distinctFav`, and all other colors hold `0`.
2. As `rightIdx` advances, `slotFreq` counts occurrences of each favorite slot inside the current window, and `covered` tracks how many slots have a nonzero count.
3. While `covered == distinctFav`, the window covers every favorite color, so the loop advances `leftIdx` and decrements the departing bead's slot count.
4. When the loop stops, `leftIdx` is the smallest index whose suffix ending at `rightIdx` misses a favorite color. Every start index in `0..leftIdx - 1` covers all favorite colors, adding `leftIdx` to `totalWays`.

This table traces sample case 1 (`A = [1, 2, 3, 1]`, `B = [1, 2]`).

| `rightIdx` | Bead | `covered` after shrink | `leftIdx` after shrink | Added | Running `totalWays` |
|---|---|---|---|---|---|
| 0 | 1 | 1 | 0 | 0 | 0 |
| 1 | 2 | 1 | 1 | 1 | 1 |
| 2 | 3 | 1 | 1 | 1 | 2 |
| 3 | 1 | 1 | 2 | 2 | 4 |

At the end of the trace, `totalWays` equals `4`, matching the sample output.

## Code

Shift colors into a static table and reset only active entries between cases.

```nim
var
  colorSlot: array[ColorRange, int16]
  hairColors: array[MaxHair, int32]
  favoriteSlots: array[MaxFavorites, int32]
  slotFreq: array[MaxFavorites, int32]
  outputBuffer = newString(OutChunk)
  outputPos = 0
```

- `colorSlot` holds `4,000,001` signed 16-bit entries, fitting in 8 MB of zero-initialized static memory.
- `hairColors` buffers the bead array because `B` appears after `A` in the input stream.
- `favoriteSlots` records active slot indices so cleanup touches only `distinctFav` cells instead of clearing 8 MB per case.

Advance the right pointer and shrink from the left while every favorite color stays covered.

```nim
proc countFavoriteSubarrays(hairLen: int; distinctFav: int): int64 =
  if distinctFav == 0 or hairLen < distinctFav:
    return 0'i64
  var leftIdx = 0
  var covered = 0
  var totalWays = 0'i64
  for rightIdx in 0 ..< hairLen:
    let rightSlot = int(colorSlot[int(hairColors[rightIdx])])
    if rightSlot != 0:
      let prevCount = slotFreq[rightSlot]
      if prevCount == 0'i32:
        inc covered
      slotFreq[rightSlot] = prevCount + 1'i32
      while covered == distinctFav:
        let leftSlot = int(colorSlot[int(hairColors[leftIdx])])
        inc leftIdx
        if leftSlot != 0:
          let nextCount = slotFreq[leftSlot] - 1'i32
          slotFreq[leftSlot] = nextCount
          if nextCount == 0'i32:
            dec covered
    totalWays += int64(leftIdx)
  return totalWays
```

- `rightSlot` skips non-favorite colors without touching `slotFreq` or `covered`.
- `while covered == distinctFav` moves `leftIdx` one step past the shortest valid suffix ending at `rightIdx`.
- `totalWays` uses `int64` because `N = 100,000` allows up to `5,000,050,000` subarrays, exceeding 32-bit integers.

## Complexity

Let `N` be the bead count, `K` the favorite count, and `C = 4,000,001` the color span.

This table breaks down time and space per test case.

| Phase | Time | Space |
|---|---|---|
| Bulk read and parse | `O(N + K)` | `O(N)` |
| Register favorite slots | `O(K)` | `O(K)` |
| Two-pointer scan | `O(N)` | `O(1)` extra |
| Reset favorite slots | `O(K)` | `O(1)` |
| Static color table | `O(1)` amortized | `O(C)` |

Each test case runs in `O(N + K)` time with `O(N + C)` total space, avoiding both `O(N^2)` scanning and `O(C)` per-case clearing.
