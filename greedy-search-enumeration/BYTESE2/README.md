# BYTESE2 — The Great Ball (SPOJ)

<https://www.spoj.com/problems/BYTESE2/>

## Problem

Given N entry and exit times of dancers, find the maximum number of dancers in the hall at any moment. Times are distinct and up to 10^7.

| item | bound |
|---|---|
| cases T | up to 100 |
| records N | up to 100 |
| time | up to 10000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
1
5
1 7
2 4
6 9
3 8
5 10
```

Output:

```
4
```

## Idea

Turn each interval into two events, +1 at entry and -1 at exit, sort them by time, and take the maximum running sum.

## Why It Works

1. The running sum after processing all events up to time t is exactly the number of dancers present.
2. The maximum over the sorted sweep is therefore the maximum occupancy.
3. Distinct times mean no event ordering ambiguity.

| term | meaning |
|---|---|
| `events` | (time, delta) pairs |
| `current`, `best` | running and maximum occupancy |

## Code

```cpp
    std::sort(events.begin(), events.end());
    int current = 0;
    int best = 0;
    for (const auto &event : events) {
      current += event.second;
      best = std::max(best, current);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log N) per case |
| space | O(N) |
