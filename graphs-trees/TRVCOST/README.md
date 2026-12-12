# TRVCOST - Travelling cost (SPOJ)

<https://www.spoj.com/problems/TRVCOST/>

## Problem

Locations are numbered 0 to 500. N undirected weighted roads connect pairs of
locations, then a source U and Q destinations V are given. For every query
print the minimum travel cost from U to V, or NO PATH when V is unreachable.

| item | bound |
|---|---|
| roads N | 1 to 500 |
| endpoints | 0 to 500 |
| road cost W | 1 to 100 |
| source U, destination V | 0 to 500 |
| queries Q | 1 to 500 |

Sample:

```
7
0 1 4
0 3 8
1 4 1
1 2 2
4 2 3
2 5 3
3 4 2
0
4
1
4
5
7
```

Output:

```
4
5
9
NO PATH
```

## Idea

All road costs are positive, so the shortest distances from U are computed once
with Dijkstra using a binary min-heap, and every query is a table lookup. The
graph has only 501 nodes, so a flat distance array and an adjacency list of
pairs is enough.

## Why It Works

1. A heap entry `(d, node)` is settled only when `d` is the final distance;
   entries popped with a larger distance are stale and skipped.
2. Relaxing every edge of a settled node keeps the invariant that the table
   never overestimates, and positive weights make Dijkstra exact.
3. Unreachable nodes keep the sentinel 10^9, which no legal path of at most 500
   roads of cost 100 can reach (the maximum is 50000), so the sentinel is a safe
   NO PATH test.
4. Parallel roads are all kept in the adjacency list, so the cheapest one wins
   automatically.

| term | meaning |
|---|---|
| `distance` | shortest cost from the source to each of the 501 nodes |
| `pending` | min-heap of `(cost, node)` candidates |

## Code

```cpp
  std::priority_queue<Entry, std::vector<Entry>, std::greater<Entry>> pending;
  pending.push({0, source});
  while (!pending.empty()) {
    Entry current = pending.top();
    pending.pop();
    if (current.first > distance[current.second]) continue;
    for (const Entry &edge : adjacency[current.second]) {
      int candidate = current.first + edge.second;
      if (candidate < distance[edge.first]) {
        distance[edge.first] = candidate;
        pending.push({candidate, edge.first});
      }
    }
  }
```

```cpp
    if (distance[target] == kInfinity) {
      std::printf("NO PATH\n");
    } else {
      std::printf("%d\n", distance[target]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| Dijkstra | O((N + 501) log 501) | O(N + 501) |
| queries | O(Q) | O(1) |

| measure | Big O |
|---|---|
| time | O((N + Q) log 501) |
| space | O(N + 501) |
