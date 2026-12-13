# APIO10A - Commando (SPOJ)

<https://www.spoj.com/problems/APIO10A/>

## Problem

An army of n soldiers, soldier i with effectiveness x_i, is split into contiguous commando units. A unit with original effectiveness x (the sum of its soldiers) is worth a*x^2 + b*x + c, where a < 0. Maximize the total adjusted effectiveness over all splits.

Input: T cases; each case is n, then a b c, then n values x_i. Output: one maximum per case.

| item | bound |
|---|---|
| T | at most 3 |
| n | 1 to 1,000,000 |
| a | -5 to -1 |
| b, c | -10,000,000 to 10,000,000 |
| x_i | 1 to 100 |
| time limit | 0.3 s to 0.8 s |
| source limit | 50000 B |
| memory limit | 1536 MB |

Sample:

```
3
4
-1 10 -20
2 2 3 4
5
-1 10 -20
1 2 3 4 5
8
-2 4 3
100 12 3 4 5 2 4 2
```

Output:

```
9
13
-19884
```

## Idea

Let S_i be the prefix sum of the effectiveness values. With dp[0] = 0, the best split of the first i soldiers is

```
dp[i] = max over j < i of dp[j] + a*(S_i - S_j)^2 + b*(S_i - S_j) + c
```

Expanding the square separates the terms that depend on i from those that depend on j:

```
dp[i] = a*S_i^2 + b*S_i + c + max over j of ( (-2a*S_j) * S_i + dp[j] + a*S_j^2 - b*S_j )
```

Each earlier cut j is a line with slope -2a*S_j and intercept dp[j] + a*S_j^2 - b*S_j, queried at x = S_i. Because x_i >= 1, both the slopes and the queries are strictly increasing, so a monotone deque holds the upper envelope: the best line only moves forward, and a line that stops being on the envelope is dropped from the back forever.

## Why It Works

1. Any split of a prefix ends with a last unit (j, i], so conditioning on j enumerates every split exactly once.
2. The adjusted value of that last unit is a*(S_i-S_j)^2 + b*(S_i-S_j) + c, and the earlier soldiers are optimal on their own at dp[j].
3. Expanding the square leaves a line in S_i per j; the term independent of j is added once per i.
4. Slopes -2a*S_j increase with S_j (a < 0) and queries S_i increase, so the argmax line index never decreases; popping the front while the second line is at least as good is safe.
5. For three lines with increasing slopes, the middle one is useless exactly when the first intersection is not before the second; the cross-multiplied test below decides that without division.
6. Intercepts reach about 10^17 and slope gaps about 10^9, so the cross product reaches 10^26 and needs 128-bit arithmetic; the line values themselves stay below 2^63.

| term | meaning |
|---|---|
| S_i | prefix effectiveness, the query x |
| -2a*S_j | slope of line j |
| dp[j] + a*S_j^2 - b*S_j | intercept of line j |
| dp[i] | best total for the first i soldiers |

## Code

Keeping the best line at the front of the deque:

```cpp
      while (head + 1 < slopes.size() &&
             slopes[head] * prefix + intercepts[head] <=
                 slopes[head + 1] * prefix + intercepts[head + 1]) {
        ++head;
      }
```

Adding the line for the current prefix:

```cpp
      const long long nextSlope = -2LL * a * prefix;
      const long long nextIntercept = answer + static_cast<long long>(a) * square -
                                      static_cast<long long>(b) * prefix;
```

The overflow-safe redundancy test:

```cpp
  return static_cast<__int128>(firstIntercept - secondIntercept) *
             (thirdSlope - secondSlope) >=
         static_cast<__int128>(secondIntercept - thirdIntercept) *
             (secondSlope - firstSlope);
```

Input is read through a buffered byte scanner, since a case can hold a million values:

```cpp
bool nextInt(int& value) {
  int ch = 0;
  while (true) {
    if (bufferPosition >= bufferLength && !refill()) return false;
    ch = buffer[bufferPosition];
    if (ch > ' ') break;
    ++bufferPosition;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| per soldier | O(1) amortized | O(1) |
| one case | O(n) | O(n) |
| all cases | O(sum n) | O(max n) |

Big O: time O(sum n), space O(max n). The naive DP tries every cut for every prefix, O(n^2) per case, which is 10^12 steps at n = 1,000,000.
