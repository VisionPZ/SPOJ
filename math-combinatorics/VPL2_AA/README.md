# VPL2_AA - Exponential growth (SPOJ)

<https://www.spoj.com/problems/VPL2_AA/>

## Problem

A colony of amoeba-like creatures grows at a rate proportional to its size, so its count is exponential in time. Luis records `p0` creatures at time 0 and `p1` creatures after `t` time units. For a wanted count `p`, find the time at which the colony reaches it, and print `Scenario #i: ` followed by the answer rounded to two decimals.

| item | bound |
|---|---|
| cases T | up to 100 |
| p0, p1, t, p | 1 to 100 |

Sample:

```
4
10 15 3 15
10 15 3 20
5 12 2 50
5 12 2 7
```

Output:

```
Scenario #1: 3.00
Scenario #2: 5.13
Scenario #3: 5.26
Scenario #4: 0.77
```

## Idea

The count is `p(t) = p0 * e^(k*t)` for a fixed rate `k`. The two observations give `k = ln(p1/p0) / t`, so the time to reach `p` is `T = t * ln(p/p0) / ln(p1/p0)`. If `p0 == p1` the colony does not change, and the answer is `0.00`.

## Why It Works

1. Growth proportional to the count means `p(t) = p0 * e^(k*t)` for one constant `k`.
2. From `p1 = p0 * e^(k*t)` we get `e^k = (p1/p0)^(1/t)`.
3. Solving `p = p0 * e^(k*T)` for `T` yields `T = t * ln(p/p0) / ln(p1/p0)`.
4. The sample check `t=3, p0=10, p1=15, p=20` gives `3 * ln(2) / ln(1.5) = 5.13`, matching the statement.

| term | meaning |
|---|---|
| `initial` | p0, the count at time 0 |
| `observed` | p1, the count after `elapsed` |
| `elapsed` | t, the time between the two observations |
| `target` | p, the wanted count |

## Code

```cpp
    if (initial != observed) {
      answer = elapsed * std::log(static_cast<double>(target) / initial) /
               std::log(static_cast<double>(observed) / initial);
    }
```

```cpp
    std::printf("Scenario #%d: %.2f\n", index, answer);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(T) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
