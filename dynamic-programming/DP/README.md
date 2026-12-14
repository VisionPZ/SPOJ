# DP - Delivery (SPOJ)

<https://www.spoj.com/problems/DP/>

## Problem

A rectangular grid holds buildings (`$`), the pizza place (`X`) and empty squares with heights `0`-`9`. Moving between adjacent empty squares is allowed when their heights differ by at most 1: a step of equal height costs 1 minute, a step of height difference 1 costs 3 minutes. Moving into or out of a building always costs 2 minutes, whatever the neighbouring height. Two delivery boys each carry one pizza at a time, so every delivery except a boy's last one needs a round trip back to `X`. Print the earliest time the last delivery can be made, or `-1` when some building cannot be reached.

| item | bound |
|---|---|
| test cases C | 30 |
| rows M, columns N | 50 each |
| buildings | at most 20 |
| heights | 0 to 9 |

Sample:

```
2
3 7
3442211
34$221X
3442211
3 7
001000$
$010X0$
0010000
```

Output:

```
8
13
```

## Idea

Run one Dijkstra from `X` over the grid graph, where an edge touching a building weighs 2 and an empty-empty edge weighs 1 or 3 by height difference. This yields `d[i]`, the shortest time between `X` and each building. A boy who delivers a set `S` finishes in `2*sum(S) - max(S)` minutes: every delivery is a round trip except the final one, which is chosen as the farthest. Assign every building to one of the two boys, i.e. enumerate all subsets of the at most 20 buildings, and take the minimum over partitions of the larger of the two finishing times.

## Why It Works

1. Each trip between `X` and a building is independent: a boy must return to `X` between deliveries, and shortest paths are symmetric, so a delivery to building `i` costs `2*d[i]` unless it is that boy's last delivery, which costs `d[i]`.
2. For a fixed set of deliveries the best order puts the farthest building last, giving exactly `2*sum(S) - max(S)`.
3. Enumerating every subset `S` and evaluating `max(cost(S), cost(complement))` covers every possible split of the work between the two boys, so the minimum is the exact answer.
4. Dijkstra is valid because all edge weights are positive (1, 2 or 3), and buildings are ordinary pass-through nodes, matching the rule that boys may enter any building.

| term | meaning |
|---|---|
| `d[i]` | shortest time from `X` to building `i` |
| `S` | deliveries assigned to one boy |

## Code

```cpp
        if (from == 'X' || from == '$' || to == 'X' || to == '$') {
          weight = 2;
        } else {
          int difference = std::abs(from - to);
          if (difference > 1) continue;
          weight = difference == 0 ? 1 : 3;
        }
```

```cpp
    for (int mask = 0; mask < total; mask++) {
      int other = full ^ mask;
      int first = mask ? 2 * sum[mask] - maximum[mask] : 0;
      int second = other ? 2 * sum[other] - maximum[other] : 0;
      best = std::min(best, std::max(first, second));
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one Dijkstra | O(M*N*log(M*N)) | O(M*N) |
| one partition scan | O(2^B) | O(2^B) |

| measure | Big O |
|---|---|
| time | O(M*N*log(M*N) + 2^B) per test case |
| space | O(M*N + 2^B) |

`B` is the number of buildings, at most 20.
