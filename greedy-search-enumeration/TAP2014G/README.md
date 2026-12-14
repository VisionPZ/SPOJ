# TAP2014G - Gallantry (SPOJ)

<https://www.spoj.com/problems/TAP2014G/>

## Problem

Two coaches draft N players with scores, N even, over N/2 turns of two picks
each. Germán wins the coin flip and takes the first pick of a turn unless he
yields it to Gianina. Both play optimally. Print the maximum number of turns
Germán can yield and still win, or -1 when he cannot guarantee a victory.

| item | bound |
|---|---|
| N | 2 to 1000, even |
| scores | 1 to 1000 |

Sample:

```
6
7 8 2 10 1 4
```

Output:

```
1
```

## Idea

Both coaches always take the highest remaining score, so after sorting the
scores descending the i-th turn consumes `a[2i-1]` and `a[2i]`. Germán takes the
odd element when he picks first and the even element when he yields. His sum is
the base `B = sum a[2i]` plus the gap `d[i] = a[2i-1] - a[2i]` of every turn he
does not yield. He wins exactly when the kept gaps exceed half of the total gap,
so he keeps the fewest largest gaps that exceed half and yields the rest.

## Why It Works

1. Taking the largest remaining score is optimal for both coaches: every score
   is worth the same to either team, and the opponent would take it otherwise.
2. The total score is fixed, so maximizing one's own sum is the same as
   maximizing the difference.
3. In sorted order turn i offers exactly `a[2i-1]` and `a[2i]`; Germán gets the
   odd one when he goes first and the even one when he yields.
4. Therefore Germán wins iff `2 * kept > total`, that is iff the kept gaps
   exceed half of the total gap.
5. Keeping the m largest gaps maximizes the kept sum for m turns, so the
   smallest m that exceeds half leaves `N/2 - m` yields.
6. If every gap is zero, every score is paired equal and every game is a draw,
   so no victory is possible and the answer is -1.

| term | meaning |
|---|---|
| `scores` | scores sorted descending |
| `gaps` | per-turn `a[2i-1] - a[2i]` |
| `total` | sum of all gaps |
| `kept` | turns Germán does not yield |

## Code

```cpp
    std::sort(scores.begin(), scores.end(), [](int left, int right) {
      return left > right;
    });
```

```cpp
    for (int i = 0; i + 1 < n; i += 2) {
      gaps.push_back(scores[i] - scores[i + 1]);
      total += gaps.back();
    }
```

```cpp
    while (2 * prefix <= total) {
      prefix += gaps[kept];
      kept++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| sort scores | O(N log N) | O(N) |
| sort gaps | O(N log N) | O(N) |
| scan gaps | O(N) | O(1) |
| total | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
