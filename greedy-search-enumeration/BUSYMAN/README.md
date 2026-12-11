# BUSYMAN - I AM VERY BUSY (SPOJ)

<https://www.spoj.com/problems/BUSYMAN/>

## Problem

Given N activities with a start and an end time, pick the maximum number of
activities that do not overlap. An activity can start exactly when the previous
one ends.

| item | bound |
|---|---|
| test cases T | up to 10 |
| activities N per case | up to 100000 |
| start, end | 0 <= start < end <= 1000000 |

Sample:

```
3
3
3 9
2 8
6 9
4
1 7
5 8
7 8
1 8
6
7 9
0 10
4 5
8 9
4 10
5 7
```

Output:

```
1
2
3
```

## Idea

Sort the activities by end time and scan them once. Take an activity whenever
its start is at or after the end of the last taken one. This earliest-finish
choice leaves the most room for everything that follows.

## Why It Works

1. Sort by end time. The first activity ends no later than any other, so some
   optimal schedule can start with it: replacing the first pick of any optimal
   schedule by it never blocks a later activity.
2. The same exchange argument repeats after every pick, so the greedy prefix is
   always part of an optimal schedule.
3. `last` starts at -1 and every start is non-negative, so the first activity is
   always taken and the count is at least 1 whenever N >= 1.
4. Ties on the end time are harmless: after taking one, the other has
   `start < end = last` and is skipped, and either choice yields the same count.

| term | meaning |
|---|---|
| `last` | end time of the last taken activity |
| `activities` | pairs `(end, start)` sorted ascending |

## Code

```cpp
            activities[static_cast<size_t>(i)] = {end, start};
```

```cpp
        std::sort(activities.begin(), activities.end());
        int done = 0;
        int last = -1;
        for (const auto& activity : activities) {
            if (activity.second >= last) {
                ++done;
                last = activity.first;
            }
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | sorting dominates |
| space | one vector of N pairs |
