# RESTACK - Restacking (SPOJ)

<https://www.spoj.com/problems/RESTACK/>

## Problem

N piles sit in a circle. Pile i holds A_i bales and should hold B_i. Moving one bale x piles around the circle costs x. Find the minimum total work.

| item | bound |
|---|---|
| N | 1 to 100000 |
| A_i, B_i | 1 to 1000 |
| sums | equal |

Sample:

```
4
7 1
3 4
9 2
1 13
```

Output:

```
13
```

## Idea

Let `d_i = A_i - B_i` and let `x_i` be the net bales crossing the edge from pile i to pile i+1. Conservation forces `x_i = x_{i-1} + d_i`, hence `x_i = c + P_i` for the prefix sums `P_i` of `d`. The work is `sum |x_i|`, so the answer is `sum |P_i - median(P)|`.

## Why It Works

1. A flow assignment `x` costs exactly `sum |x_i|`: bales can always be pushed along each edge in the direction of its net flow.
2. `x_i - x_{i-1} = A_i - B_i` for every pile i, so every feasible flow has the form `x_i = c + P_i`, and every such choice is feasible because `P_N = 0`.
3. `f(c) = sum |c + P_i|` is convex and piecewise linear; its slope changes sign where `c` passes the median of `-P`, so the minimum is at `c = -median(P)`.
4. The edges are exactly the N values `P_1..P_N`, and `P_N = 0 = P_0`, so minimizing over `P_1..P_N` is the same as over `P_0..P_{N-1}`.

| term | meaning |
|---|---|
| `running` | prefix sum `P_i` |
| `median` | minimizing shift `-c` |

## Code

```cpp
      running += static_cast<long long>(current) - target;
      prefixes.push_back(running);
```

```cpp
    std::nth_element(prefixes.begin(), prefixes.begin() + pileCount / 2,
                     prefixes.end());
    long long median = prefixes[static_cast<std::size_t>(pileCount / 2)];
```

```cpp
    for (long long value : prefixes) work += std::llabs(value - median);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) expected | O(N) |

| measure | Big O |
|---|---|
| time | linear in N |
| space | O(N) for the prefix sums |
