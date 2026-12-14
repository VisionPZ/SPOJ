# CURDPROD - Curd Producers (SPOJ)

<https://www.spoj.com/problems/CURDPROD/>

## Problem

Machines of quality q each make one unit of curd every q time units. Given n machines and a target T, find the earliest time at which the machines together have made T units. A machine never makes a fraction: quality 5 has 1 unit at time 5 and 10, and only 1 unit at time 9.

The input starts with the number of test cases. Each test case gives n and T, then the n machine qualities.

| item | bound |
|---|---|
| test cases | up to 100 |
| machines n | up to 10000 |
| target T | up to 10^9 |
| quality q | 1 to 10^9 |
| answer | up to 10^18 |

Sample:

```
3
2 3
5
10
3 1000000
1
2
3
1 1000000000
1000000000
```

Output:

```
10
545455
1000000000000000000
```

## Idea

At time t a machine of quality q has finished `floor(t / q)` units, so the whole factory has made `F(t) = sum floor(t / q_i)` units. `F` never decreases as t grows, so the answer is the smallest t with `F(t) >= T`, found by binary search. The search runs from 1 to `min(q_i) * T`, because at that time the fastest machine alone has made T units. Machines that share a quality are merged into one value with a count, so duplicates cost a single division per check.

The naive way tries every time value in order; with an answer up to 10^18 that is hopeless, while binary search needs only about 60 capacity checks.

## Why It Works

1. A machine of quality q completes unit number k exactly at time `k * q`, so by time t it has completed `floor(t / q)` units.
2. Summing over machines gives the exact total `F(t)`.
3. Each term is non-decreasing in t, so `F` is non-decreasing, and the set of times with `F(t) >= T` is an upward-closed range.
4. `F(min(q_i) * T) >= T` because the fastest machine alone reaches T, so the upper bound is legal.
5. Binary search keeps the invariant that the answer lies in `[low, high]`: a feasible `middle` moves `high` down, an infeasible one moves `low` up.

| term | meaning |
|---|---|
| `F(t)` | units made by time t |
| `q_i` | quality of machine i |
| `T` | target units |
| `min(q_i) * T` | safe upper bound on the answer |

For the sample case n = 3, T = 1000000, qualities 1, 2, 3:

| time t | t/1 | t/2 | t/3 | F(t) |
|---|---|---|---|---|
| 545454 | 545454 | 272727 | 181818 | 999999 |
| 545455 | 545455 | 272727 | 181818 | 1000000 |

Time 545454 is one unit short, so 545455 is the first feasible time.

## Code

Merging equal qualities into one value with a count:

```cpp
      if (!values.empty() && values.back() == qualities[index]) {
        counts.back() += 1;
      } else {
        values.push_back(qualities[index]);
        counts.push_back(1);
      }
```

Binary search bounds; `high` is legal because the fastest machine reaches the target alone:

```cpp
    long long low = 1;
    long long high = values.front() * target;
    while (low < high) {
      long long middle = low + (high - low) / 2;
```

Capacity check with an overflow guard: a term is clamped once it alone would pass the target:

```cpp
        long long term = middle / values[index];
        if (term > target / counts[index]) {
          produced = target;
          break;
        }
        produced += term * counts[index];
```

## Complexity

| phase | time | space |
|---|---|---|
| sort and merge | O(n log n) | O(n) |
| binary search | O(n log(min(q) * T)) | O(n) |

| measure | Big O |
|---|---|
| time per test case | O(n log n + n log(min(q) * T)) |
| space | O(n) |

The answer range spans at most 10^18, about 60 halvings, and each check scans at most n merged qualities.
