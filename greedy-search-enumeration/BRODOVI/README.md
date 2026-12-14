# BRODOVI - Brodovi (SPOJ)

<https://www.spoj.com/problems/BRODOVI/>

## Problem

Every ship visits the harbour on day 1 and afterwards periodically, every d days. Mirko wrote down each day on which at least one ship appeared, in ascending order, and the list is complete. Given that list, what is the minimum number of ships?

| item | bound |
|---|---|
| N (entertaining days) | 2 to 5000 |
| day index | below 10^9 |
| first index | always 1 |

Sample:

```
5
1
7
10
13
19
```

Output:

```
2
```

## Idea

A ship with interval d visits exactly the days 1, 1+d, 1+2d, ... Sweep the list in ascending order and remember the intervals chosen so far. A day a is already covered when a-1 is divisible by one of them. Otherwise no interval can cover a except a-1, so add that interval and count one more ship.

## Why It Works

1. A ship with interval d covers exactly the days 1+kd; it is usable only when all of those days up to the last entertaining day are on the list, so a picked interval never invents a day.
2. Let a be the smallest day not yet covered. Any ship covering a has an interval d dividing a-1.
3. If d < a-1, then 1+d is an entertaining day smaller than a, so it is covered by some picked interval e; then e divides d, hence e divides a-1, and a would already be covered - contradiction.
4. So the only interval that can cover a is a-1: the choice is forced, every pick is necessary, and the greedy count is the minimum.

## Code

```cpp
    for (long long period : periods) {
      if ((day - 1) % period == 0) {
        covered = true;
        break;
      }
    }
```

```cpp
    if (!covered) {
      periods.push_back(day - 1);
      ships++;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one day | O(ships) | O(1) |
| full sweep | O(N * ships) | O(N) |

| measure | Big O |
|---|---|
| time | O(N^2), at most about 12.5M divisibility tests for N = 5000 |
| space | O(N) for the chosen intervals |
