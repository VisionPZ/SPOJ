# DAVIDG (SPOJ)

<https://www.spoj.com/problems/DAVIDG/>

## Problem

King Enrique built a street between every pair of commercial points; King David restores only the "vital" ones, those whose removal would disconnect the city. The restored streets must still let villagers travel between any two points, and each street costs `ceil(P * length)`, where `length` is the Euclidean distance between its endpoints. Output the minimum total cost modulo 10^9+7 as `Scenario #i: j`.

| item | bound |
|---|---|
| cases T | not stated |
| points N | 1 to 1000 |
| coordinates | -1000 to 1000 |
| unit cost P | 1 to 1000 |
| judge limit | 0.1 s to 1 s |

Sample:

```
2
4 1
35 46
29 13
44 0
27 17
3 18
18 0
11 17
2 31
```

Output:

```
Scenario #1: 56
Scenario #2: 631
```

## Idea

A cheapest set of vital streets that keeps every point reachable is exactly a minimum spanning tree of the complete graph whose edge weights are `ceil(P * distance)`. With N up to 1000 the graph is dense, so Prim's algorithm with an O(N^2) scan runs in 10^6 steps per case without storing any edges.

Each weight is computed in integer arithmetic: `ceil(P * sqrt(S))` with `S = dx^2 + dy^2` equals `ceil(sqrt(P^2 * S))`, the smallest `k` with `k^2 >= P^2 * S`. A double square root gives a starting guess and two correction loops make it exact, so no rounding boundary can flip a weight. The ceiling is applied to every street before summing, as the statement note requires.

## Why It Works

1. A street is vital exactly when it is a bridge, so a restored set in which every street is vital and all points stay connected has no cycle: it is a spanning tree.
2. Minimizing the restored cost over spanning trees is the minimum spanning tree problem.
3. Prim repeatedly adds the cheapest edge leaving the joined set; the cut property guarantees this choice belongs to some MST.
4. `ceil(P * sqrt(S)) = ceil(sqrt(P^2 * S))` because P is a positive integer, and the smallest integer `k` with `k^2 >= value` is computed exactly by the corrected integer root.
5. Weights fit in 64 bits (`P^2 * S <= 10^6 * 8 * 10^6 = 8 * 10^12`), and the total is reduced modulo 10^9+7 only after each addition, which does not affect MST selection.

| term | meaning |
|---|---|
| `cheapest[i]` | cheapest edge from point i to the joined tree |
| `joined[i]` | point i is already in the tree |
| `squaredCost` | P^2 |
| `integerRoot` | floor(sqrt(value)) with exact corrections |

## Code

**Exact integer square root.** The double square root is only a guess; the loops fix it against integer squares.

```cpp
long long integerRoot(long long value) {
  long long root = static_cast<long long>(std::sqrt(static_cast<double>(value)));
  while (root > 0 && root * root > value) {
    root--;
  }
  while ((root + 1) * (root + 1) <= value) {
    root++;
  }
  return root;
}
```

**Prim step.** The chosen point joins the tree, and every remaining point relaxes its cheapest edge with the ceiling weight.

```cpp
      joined[chosen] = 1;
      total = (total + cheapest[chosen]) % kModulus;
      for (int index = 0; index < pointCount; index++) {
        if (joined[index] != 0) {
          continue;
        }
        long long dx = x[index] - x[chosen];
        long long dy = y[index] - y[chosen];
        long long value = squaredCost * (dx * dx + dy * dy);
        long long cost = integerRoot(value);
        if (cost * cost < value) {
          cost++;
        }
        if (cost < cheapest[index]) {
          cheapest[index] = cost;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N^2) | O(N) |
| all cases | O(T * N^2) | O(N) |

| measure | Big O |
|---|---|
| time | quadratic in N per case |
| space | linear in N |
