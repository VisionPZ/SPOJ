# TRAFFICN - Traffic Network (SPOJ)

<https://www.spoj.com/problems/TRAFFICN/>

## Problem

A directed weighted graph of n nodes (n up to 10000) and m roads, plus k proposed two-way roads. Choose one proposal to build in order to minimize the shortest path from s to t. Print the best length or -1. Up to 20 data sets.

| item | bound |
|---|---|
| n | up to 10000 |
| m | up to 100000 |
| k | below 300 |
| length | up to 1000 |

Sample:

```
1
4 5 3 1 4
1 2 13
2 3 19
3 1 25
3 4 17
4 1 18
1 3 23
2 3 5
2 4 25
```

Output:

```
35
```

## Idea

Run Dijkstra from s on the graph and from t on the reversed graph. Any shortest path using a new two-way road (u, v, q) either goes s -> u, crosses to v, then v -> t, or the symmetric route. Take the minimum over both directions for every proposal, and also keep the original distance.

## Why It Works

1. A path using the new road crosses it exactly once (it is a single edge), so it splits into a prefix to one endpoint and a suffix from the other.
2. Each part is shortest independently, given the distances.
3. Trying both directions covers either traversal.
4. If nothing is reachable, the answer is -1.

| term | meaning |
|---|---|
| `fromSource` | distance from s |
| `toTarget` | distance to t |
| `answer` | best over proposals and the baseline |

## Code

```cpp
      if (fromSource[first] < infinite && toTarget[second] < infinite) {
        const long long candidate = fromSource[first] + length + toTarget[second];
        if (candidate < answer) answer = candidate;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| two Dijkstras | O((n + m) log n) | O(n + m) |
| proposals | O(k) | O(1) |

| measure | Big O |
|---|---|
| time | O((n + m) log n + k) per data set |
| space | O(n + m) |
