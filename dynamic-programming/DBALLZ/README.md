# DBALLZ - Help the Heroes (SPOJ)

<https://www.spoj.com/problems/DBALLZ/>

## Problem

Vegeta fights MajinBuu with `L` blasts; blast `i` spends `energy[i]` and buys `time[i]` of distraction. His total energy is `E` and it can never drop below zero. Each blast may be repeated any number of times. For each test case print the maximum total distraction time.

| item | bound |
|---|---|
| cases T | up to 50 |
| energy E | below 1000000 |
| blasts L | up to 1000 |
| time values | 0 to 1000000 |

This is an unbounded knapsack: capacity `E`, item weights `energy[i]`, item values `time[i]`.

Sample:

```
1
100 4
20 30 40 60
2 4 5 6
```

Output:

```
13
```

## Idea

Only blasts with increasing weight and increasing time can matter, so keep the Pareto frontier: a blast is dropped when an earlier (lighter) blast already gives at least as much time. On that frontier pick the blast `b` with the best time/energy ratio, breaking ties toward the smallest weight.

For a capacity `C` at least `w_b + (w_b - 1) * w_max`, some optimal solution contains `b`, so `best[C] = best[C - w_b] + v_b`. The table is therefore filled only up to that threshold plus one period, and the rest of the capacity is covered with copies of `b`.

## Why It Works

1. A dominated blast can be exchanged for the lighter blast with no less time, so the Pareto frontier keeps an optimum.
2. Take an optimal solution without `b` when `C` is at least the threshold. Its weight exceeds `C - w_b`, hence it holds at least `w_b` blasts (each weighs at most `w_max`).
3. Among `w_b + 1` prefix sums of those blasts two are equal modulo `w_b`, so some sub-multiset weighs exactly `m * w_b`.
4. That sub-multiset is worth at most `m * v_b` (ratio of `b`), so replacing it with `m` copies of `b` keeps the solution optimal.
5. Repeating the argument gives `best[C] = best[C - w_b] + v_b` for all capacities from the threshold on, and the leftover is a plain unbounded knapsack table below it.

| term | meaning |
|---|---|
| `front` | Pareto frontier of (energy, time) |
| `ratioWeight`, `ratioValue` | best time/energy blast |
| `bound` | first capacity where the period is exact |

## Code

```cpp
    std::vector<std::pair<long long, long long>> front;
    long long bestValue = -1;
    for (std::size_t i = 0; i < unique.size(); i++) {
      if (unique[i].second > bestValue) {
        front.push_back(unique[i]);
        bestValue = unique[i].second;
      }
    }
```

```cpp
    for (std::size_t i = 0; i < front.size(); i++) {
      long long weight = front[i].first;
      long long value = front[i].second;
      for (long long c = weight; c <= limit; c++) {
        long long candidate = dp[static_cast<std::size_t>(c - weight)] + value;
        if (candidate > dp[static_cast<std::size_t>(c)]) {
          dp[static_cast<std::size_t>(c)] = candidate;
        }
      }
    }
```

```cpp
    if (capacity >= bound) {
      long long index = bound + (capacity - bound) % ratioWeight;
      answer = dp[static_cast<std::size_t>(index)] +
               ((capacity - index) / ratioWeight) * ratioValue;
    } else {
      answer = dp[static_cast<std::size_t>(capacity)];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| filter | O(L log L) | O(L) |
| table | O(L' * min(E, bound)) | O(min(E, bound)) |
| one case | O(L log L + L' * min(E, w_b * w_max)) | O(E) |
