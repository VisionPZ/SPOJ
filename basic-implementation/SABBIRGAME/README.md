# SABBIRGAME - Sabbir and Game (SPOJ)

<https://www.spoj.com/problems/SABBIRGAME/>

## Problem

A game has n levels. Each level changes the player's life points by a known amount, positive when the villain is defeated and negative when the player loses. Find the smallest starting life that keeps the total positive after every level.

Input: T test cases. Each case gives n, then n integers a1..an.

Output: one integer per case, the minimum starting life.

| item | bound |
|---|---|
| test cases T | 1 to 100 |
| levels n | 1 to 1000 |
| change a_i | -10000000 to 10000000 |
| time limit | 0.5 s |
| memory limit | 1536 MB |
| source limit | 50000 B |

Sample:

```
3
3
5 -8 3
4
1 2 -3 5
3
1 0 3
```

Output:

```
4
1
0
```

## Idea

Walk the levels once and keep the running total. The lowest point of that walk decides everything: if the lowest prefix is m, the starting life L must satisfy L + m >= 1, so L = max(0, 1 - m). Starting above that bound wastes points; starting below it dies at the lowest level. The scan costs O(1) per level.

## Why It Works

1. After level i the life is L + p_i, where p_i is the prefix sum of the first i changes.
2. The requirement is L + p_i >= 1 for every i, which is L >= 1 - p_i for every i.
3. The tightest of those inequalities is L >= 1 - m, where m is the minimum prefix.
4. Life cannot start negative, so the answer is max(0, 1 - m).

| term | meaning |
|---|---|
| `p_i` | sum of the first i changes |
| `m` | smallest `p_i` over all levels |
| `L` | starting life |

Worked example with changes `5 -8 3`: the prefixes are 5, -3, 0, so m = -3 and L = 4. Starting at 4 gives the lives 9, 1, 4, all positive. Starting at 3 dies at the second level with 0.

## Code

The prefix scan records the lowest running total:

```cpp
      runningLife += change;
      if (index == 0 || runningLife < lowestPrefix) lowestPrefix = runningLife;
```

The answer shifts the lowest prefix up to a positive life and clamps at zero:

```cpp
    long long answer = 1 - lowestPrefix;
    if (answer < 0) answer = 0;
    std::printf("%lld\n", answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(n) | O(1) |
| all cases | O(sum of n) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |

The 64-bit running total is needed because the prefix can reach 10^10, which overflows a 32-bit integer.
