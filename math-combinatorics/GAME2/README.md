# GAME2 — Looks like Nim - but it is not (SPOJ)

https://www.spoj.com/problems/GAME2/

## Problem

Goran and Stjepan play a turn-based game on `N` skyscrapers of bricks. Each move picks one tallest skyscraper and removes a positive number of bricks from it. The player who removes the last brick wins.

Input starts with `T`, the test case count. Each case gives `N`, followed by `N` integer heights in `[0, 10^6]`. Output prints the number of winning first moves for Goran on each line.

| Item | Limit |
| :--- | :--- |
| Test cases `T` | `T <= 3` |
| Skyscrapers `N` | `1 <= N <= 300000` |
| Heights `h_i` | `0 <= h_i <= 10^6` |
| Time / Memory / Source | 1000 ms / 1536 MB / 50000 B |

Two moves differ if they pick different skyscrapers or leave different heights.

Sample input:

```text
3
5
0 1 0 1 0
3
0 7 0
5
1 0 1 0 1
```

Sample output:

```text
0
1
3
```

## Idea

The game depends only on the top two positive heights and their counts. Standard Nim XOR fails because moves must target the tallest skyscraper.

A position is losing when the largest positive height appears an even number of times. When the largest positive height appears an odd number of times, Goran can always leave an even count of the new maximum.

One streaming pass tracks those four numbers in constant space.

## Why It Works

Call a state losing if the current player has no winning move, and winning otherwise. The all-zero state is losing because no move exists. We claim a state is losing if and only if its maximum positive height has even multiplicity.

1. If the maximum `M` has even multiplicity `c >= 2`, every move lowers one `M` below `M`. The new maximum is still `M` with odd count `c - 1`, so every move hands over a winning state.
2. If the maximum `M` has odd multiplicity `c >= 3`, lowering any `M` to any `x` in `0 .. M - 1` keeps `M` as maximum with even count `c - 1`. Every legal move wins, giving `c * M` winning moves.
3. If `c = 1` and all other heights are `0`, the only winning move lowers `M` to `0`. That leaves the all-zero state, giving `1` winning move.
4. If `c = 1` and the second-highest positive height `S` has odd count `c2`, lowering `M` to `S` gives maximum `S` with even count `c2 + 1`. Any other target leaves either `x` with count `1` or `S` with odd count `c2`, giving `1` winning move.
5. If `c = 1` and `S` has even count `c2`, lowering `M` to any `x` in `0 .. S - 1` keeps `S` as maximum with even count `c2`. Higher targets leave `x` with count `1` or `S` with odd count `c2 + 1`, giving `S` winning moves.

By induction on the maximum height and its multiplicity, the claim holds for every state.

| Case | Condition | Winning first moves |
| :--- | :--- | :--- |
| All zeros | `maxHeight == 0` | `0` |
| Even top count | `maxCount % 2 == 0` | `0` |
| Odd top count, tied | `maxCount >= 3` and odd | `maxCount * maxHeight` |
| Unique max, no second | `maxCount == 1`, `secondHeight == 0` | `1` |
| Unique max, odd second | `maxCount == 1`, `secondCount % 2 == 1` | `1` |
| Unique max, even second | `maxCount == 1`, `secondCount % 2 == 0` | `secondHeight` |

## Code

Each block below comes verbatim from `solution.nim`.

The buffered scanner reads non-negative 64-bit integers across chunk boundaries without allocating per-token strings:

```nim
proc readInt64(value: var int64): bool =
  var ch = 0
  while true:
    if inPos >= inLen:
      if not refillInput():
        return false
    ch = ord(inBuf[inPos])
    inc inPos
    if ch > 32:
      break
  var acc: int64 = 0
  if ch >= DigitZero and ch <= DigitNine:
    acc = int64(ch - DigitZero)
  while true:
    if inPos >= inLen:
      if not refillInput():
        break
    ch = ord(inBuf[inPos])
    if ch < DigitZero or ch > DigitNine:
      inc inPos
      break
    acc = acc * 10'i64 + int64(ch - DigitZero)
    inc inPos
  value = acc
  result = true
```

Skipping bytes with code at most `32` handles spaces, tabs, blank lines, and CRLF endings.

The case solver scans all `N` heights once, maintains the top two positive values with counts, and applies the formula:

```nim
proc countWinningFirstMoves(skyscraperCount: int64): int64 =
  var maxHeight: int64 = 0'i64
  var maxCount: int64 = 0'i64
  var secondHeight: int64 = 0'i64
  var secondCount: int64 = 0'i64
  var remaining = skyscraperCount
  while remaining > 0'i64:
    var height: int64 = 0'i64
    if not readInt64(height):
      break
    dec remaining
    if height == 0'i64:
      continue
    if height > maxHeight:
      secondHeight = maxHeight
      secondCount = maxCount
      maxHeight = height
      maxCount = 1'i64
    elif height == maxHeight:
      inc maxCount
    elif height > secondHeight:
      secondHeight = height
      secondCount = 1'i64
    elif height == secondHeight:
      inc secondCount
  if maxHeight == 0'i64 or (maxCount and 1'i64) == 0'i64:
    return 0'i64
  if maxCount >= 3'i64:
    return maxCount * maxHeight
  if secondHeight == 0'i64 or (secondCount and 1'i64) == 1'i64:
    return 1'i64
  result = secondHeight
```

Using `int64` prevents overflow because `maxCount * maxHeight` reaches `299999 * 10^6 = 299999000000`.

## Complexity

| Phase | Time | Space |
| :--- | :--- | :--- |
| Input scan | `O(bytes)` | `O(InBufSize)` |
| Case tracking | `O(N)` per case | `O(1)` |
| Output buffer | `O(T)` | `O(OutBufSize)` |
| Total | `O(bytes + sum(N))` | `O(1)` extra |

For `T = 3` and `N = 300000`, the input stays near `7.2 MB` and finishes in a single linear pass. Sorting or hashing would add extra work and memory without changing the result.
