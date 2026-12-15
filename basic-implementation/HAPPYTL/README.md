# HAPPYTL - Happy Telephone Lines (SPOJ)

<https://www.spoj.com/problems/HAPPYTL/>

## Problem

Each test case lists N phone calls as `Source Destination Start Duration`, then M police time intervals as `Start Duration`. For every interval, count the calls that are active during at least one second of it. The input ends with `N = M = 0`.

| item | bound |
|---|---|
| N | 1 to 9999 |
| M | 1 to 99 |
| Source, Destination | 0 to 10000000 |
| Start + Duration | fits in a signed 32-bit integer |

Sample:

```
3 2
3 4 2 5
1 2 0 10
6 5 5 8
0 6
8 2
1 2
8 9 0 10
9 1
10 1
0 0
```

Output:

```
3
2
1
0
```

## Idea

A call occupies the half-open span `[Start, Start + Duration)` and a police interval is a span of the same shape. They share at least one second exactly when each one starts before the other ends, so the program compares those two endpoints for every call-interval pair.

## Why It Works

1. Seconds are discrete: a call covers exactly the seconds `Start` through `Start + Duration - 1`.
2. Two such spans intersect when `callStart < intervalEnd` and `intervalStart < callEnd`; equality means they only touch, with no shared second.
3. N is below 10000 and M below 100, so checking every pair costs at most about one million comparisons per test case.
4. Source and Destination never affect activity, so they are read and discarded.

| term | meaning |
|---|---|
| `callStart`, `callEnd` | span of one phone call |
| `start`, `end` | span of one police interval |

## Code

```cpp
        for (int i = 0; i < n; ++i) {
            int source, destination, start, duration;
            if (std::scanf("%d %d %d %d", &source, &destination, &start, &duration) != 4) {
                return 0;
            }
            callStart[i] = start;
            callEnd[i] = start + duration;
        }
```

```cpp
            for (int i = 0; i < n; ++i) {
                if (callStart[i] < end && start < callEnd[i]) {
                    ++count;
                }
            }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N · M) | O(N) |
| whole input | O(total calls · intervals per case) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in the pair count |
| space | O(N) |

At most 9999 calls times 99 intervals is under one million endpoint checks per test case.
