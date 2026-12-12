# BORW - Black or White (SPOJ)

<https://www.spoj.com/problems/BORW/>

## Problem

Paint each integer of a sequence black, white or nothing. Black integers must appear in strictly ascending order and white integers in strictly descending order. Minimize the number of unpainted integers. Several cases per file, each `N` followed by `N` values, terminated by a lone `-1`.

| item | bound |
|---|---|
| N | 1 to 200 |
| values | 1 to 1000000 |
| cases | unbounded, until `-1` |
| judge limit | 9.584 s, 1536 MB, 50000 B source |

Sample:

```
8
1 4 2 3 3 2 4 1
12
7 8 1 2 4 6 3 5 2 1 8 7
-1
```

Output:

```
0
2
```

## Idea

Keep the last black index `b` and the last white index `w`. The next painted element may be any `q > max(b, w)`, since everything before it can stay unpainted: paint it black when `value[q] > value[b]`, white when `value[q] < value[w]`, and maximize the painted count over all pairs. The answer is `N` minus that maximum.

## Why It Works

1. A painted element only has to beat the last element of its own color, so the pair `(b, w)` is the whole state.
2. Skipping elements never changes the state, so jumping from `max(b, w)` to any later `q` covers every possible next paint.
3. Every state is filled from states whose larger index is smaller, so processing `last = 1..N` fills the table in dependency order.
4. The optimum is the best reachable pair; all remaining elements are unpainted.

| term | meaning |
|---|---|
| `dp[black][white]` | most elements painted ending with these last black and white indices |
| `value[0]` | unused sentinel, index 0 means "no element of that color yet" |

## Code

```cpp
        for (int last = 1; last <= n; ++last) {
            for (int white = 0; white < last; ++white) {
                int best = NEG;
                for (int black = 0; black < last; ++black) {
                    if (black != 0 && value[black] >= value[last]) {
                        continue;
                    }
                    best = std::max(best, dp[black][white]);
                }
```

```cpp
        std::printf("%d\n", n - painted);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N^3) | O(N^2) |

| measure | Big O |
|---|---|
| time | cubic in N |
| space | quadratic in N |
