# RDINNER — A Romantic Dinner Outing (SPOJ)

https://www.spoj.com/problems/RDINNER/

## Problem

Brian orders `N` distinct dishes once each. The waiter visits at strictly increasing times `W_1 < W_2 < ... < W_N` minutes after dinner begins, and takes one dish order per visit.

Dish `j` takes `T_j` minutes to prepare. Meals arrive in the exact order they were ordered: if a later meal finishes before an earlier one, it is held and arrives at the same time as the earlier meal.

Idle time is the gap from minute `0` until the first meal arrives, plus each gap between consecutive meal arrivals. Find the smallest possible value for the longest single idle stretch.

Input has three lines: `N`, then `W_1..W_N`, then `T_1..T_N`. Output a single integer.

Constraints and judge limits appear below.

| Item | Value |
| --- | --- |
| Dishes `N` | `1 <= N <= 15` |
| Waiter times `W_i` | `1 <= W_1 < W_2 < ... < W_N <= 10^9` |
| Prep times `T_i` | `1 <= T_i <= 10^9` |
| Time limit | `2 s` |
| Memory limit | `1536 MB` |
| Source limit | `50000 B` |

The sample input and output are copied verbatim below.

Input:
```
3
1 5 6
4 2 3
```

Output:
```
4
```

## Idea

Binary search on the longest allowed idle stretch `L`, then ask whether some ordering of the dishes fits inside `L`.

For a fixed `L`, every subset of dishes already ordered only needs one number: the largest arrival time reachable among all valid orderings of that subset. A later arrival time leaves strictly more room for every future dish, so smaller arrival times for the same subset can be discarded.

Sorting `T` ascending lets the DP stop trying dishes at a state as soon as the next prep time exceeds the deadline. Testing all `N!` orders fails at `N = 15`, while bitmask DP checks at most `2^15` subsets per binary search step.

## Why It Works

1. If dish `p_i` is ordered at time `W_i`, its arrival time is `A_i = max(A_{i-1}, W_i + T_{p_i})`, with `A_{-1} = 0`.
2. Requiring every idle stretch to stay within `L` means `A_i - A_{i-1} <= L`, which simplifies to `W_i + T_{p_i} <= A_{i-1} + L`.
3. Feasibility is monotone in `L`: any valid ordering for `L` also works for every `L' > L`. So binary search finds the exact minimum `L`.
4. Within `[lo, hi]`, `lo = W_0 + min(T)` is a lower bound because the first dish cannot arrive earlier. `hi = W_{N-1} + max(T)` is always feasible because no arrival time ever exceeds it.
5. Dominance holds for the DP state: given the same subset `mask` placed in slots `0..popcount(mask)-1`, if two valid prefixes end at `A >= A'`, every suffix valid after `A'` satisfies `W_k + T_d <= A' + L <= A + L` and produces arrival times at least as large after `A`.
6. Because `W_i` and `T_i` can reach `10^9`, `curArr` can reach `2 * 10^9` and `curArr + L` can reach `4 * 10^9`. Using `int64` prevents signed 32-bit overflow.
7. A greedy rule that picks the largest feasible `T` at each visit fails. For `W = [6, 13, 17]` and `T = [1, 3, 11]` with `L = 12`, picking `3` then `1` reaches arrivals `9` and `14`, leaving no room for `17 + 11 = 28 > 26`. Picking `1`, `3`, `11` reaches arrivals `7`, `16`, `28` with gaps `7`, `9`, `12`, so `L = 12` succeeds.

The table below lists each term used in the DP.

| Term | Meaning |
| --- | --- |
| `mask` | Bitset of dishes already ordered in the first `slot` visits |
| `slot` | Number of set bits in `mask`, giving the current waiter visit index |
| `dp[mask]` | Maximum valid arrival time of the last dish in `mask`, or `-1` if unreachable |
| `maxFinish` | `dp[mask] + L`, the latest allowed raw finish time for the next dish |

The sample `W = [1, 5, 6]`, `T = [4, 2, 3]` checks `L = 4`:

- Start at `mask = 0`, `dp[0] = 0`, `slot = 0`, `maxFinish = 4`.
- Ordering dish 3 (`T = 3`) gives `A_0 = 1 + 3 = 4 <= 4`.
- Next, `slot = 1`, `W_1 = 5`, `maxFinish = 4 + 4 = 8`. Ordering dish 2 (`T = 2`) gives `A_1 = max(4, 5 + 2) = 7 <= 8`.
- Last, `slot = 2`, `W_2 = 6`, `maxFinish = 7 + 4 = 11`. Ordering dish 1 (`T = 4`) gives `A_2 = max(7, 6 + 4) = 10 <= 11`.

For `L = 3`, `W_0 + min(T) = 1 + 2 = 3`, and no second dish fits within `3 + 3 = 6` since `W_1 + min_remaining(T) = 5 + 3 = 8 > 6`. Thus the answer is `4`.

## Code

Each block below comes verbatim from [solution.nim](solution.nim).

Role: test whether a candidate idle limit `limitIdle` admits a valid ordering.

```nim
proc canAchieve(count: int, limitIdle: int64): bool =
  let fullMask = (1 shl count) - 1
  for mask in 1 .. fullMask:
    dp[mask] = Unreachable
  dp[0] = 0'i64

  for mask in 0 ..< fullMask:
    let curArr = dp[mask]
    if curArr < 0'i64:
      continue
    let slot = popc[mask]
    let orderTime = waiter[slot]
    let maxFinish = curArr + limitIdle
    for dish in 0 ..< count:
      let finishTime = orderTime + prep[dish]
      if finishTime > maxFinish:
        break
      let bit = 1 shl dish
      if (mask and bit) != 0:
        continue
      let nextMask = mask or bit
      if nextMask == fullMask:
        return true
      let nextArr = if curArr > finishTime: curArr else: finishTime
      if nextArr > dp[nextMask]:
        dp[nextMask] = nextArr

  result = dp[fullMask] >= 0'i64
```

Masks are scanned in increasing integer order, so every subset is finalized before any superset reads it. Because `prep` is sorted ascending, the loop breaks as soon as `orderTime + prep[dish]` exceeds `maxFinish`. Reaching `fullMask` returns `true` immediately.

Role: binary search over `[W_0 + min(T), W_{N-1} + max(T)]`.

```nim
  sortPrep(n)

  let fullMask = (1 shl n) - 1
  for mask in 1 .. fullMask:
    popc[mask] = popc[mask shr 1] + (mask and 1)

  var lo = waiter[0] + prep[0]
  var hi = waiter[n - 1] + prep[n - 1]
  while lo < hi:
    let mid = lo + ((hi - lo) shr 1)
    if canAchieve(n, mid):
      hi = mid
    else:
      lo = mid + 1'i64
```

Precomputing `popc` avoids version-specific bit-count helpers. Each step halves the search range using overflow-safe midpoint arithmetic and finishes in at most `31` calls to `canAchieve`.

Role: read integers in `256 KiB` chunks and flush output in a `256 KiB` buffer.

```nim
proc refillInput(): bool =
  inputPos = 0
  inputLen = readBuffer(stdin, addr inputBuf[0], InputBufSize)
  result = inputLen > 0
```

Buffered `readBuffer` and `writeBuffer` handle arbitrary whitespace, leading zeros, optional signs, CRLF endings, and missing final newlines with fixed static memory.

## Complexity

Let `U = W_{N-1} + max(T) <= 2 * 10^9`.

| Phase | Time | Space |
| --- | --- | --- |
| Parse input and sort `T` | `O(N^2)` | `O(N)` |
| Precompute `popc` table | `O(2^N)` | `O(2^N)` |
| Single `canAchieve` DP pass | `O(N * 2^N)` | `O(2^N)` |
| Binary search over `O(log U)` steps | `O(N * 2^N * log U)` | `O(2^N)` |
| Total | `O(N * 2^N * log U)` | `O(2^N)` |

At `N = 15`, `2^15 = 32768`, so the static DP array uses `256 KiB`. A direct `O(N!)` search explores up to `1.3 * 10^{12}` permutations and times out.
