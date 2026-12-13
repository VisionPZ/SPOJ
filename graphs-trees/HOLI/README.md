# HOLI - Holiday Accommodation (SPOJ)

<https://www.spoj.com/problems/HOLI/>

## Problem

N people live in N cities joined by N-1 highways, so the cities form a weighted tree. Every person travels to a different person's city: the destinations are a permutation of the cities with no one staying home. Maximize the total travel distance.

| item | bound |
|---|---|
| cases T | up to 10 |
| N | 2 to 100000 |
| edge length Z | 1 to 1000000 |

Sample:

```
2
4
1 2 3
2 3 2
4 3 2
6
1 2 3
2 3 4
2 4 1
4 5 8
5 6 5
```

Output:

```
Case #1: 18
Case #2: 62
```

## Idea

Remove one highway: the cities fall into a subtree of size `s` and the rest of size `N - s`. The subtree holds `s` people and `s` houses, so the number of people leaving it equals the number entering it, and the highway is used `2k` times with `k <= min(s, N - s)`. Every trip distance is a sum of highway lengths, so the answer is at most `2 * min(s, N - s) * w` summed over the highways. The bound is attainable, so that sum is the answer.

## Why It Works

1. A permutation moves `k` people from the `s` side to the other side, and `k` houses on the `s` side are taken from outside, so the edge carries `2k` trips.
2. Each side can send at most its own size, hence `k <= min(s, N - s)` and the total distance is at most `sum 2 * min(s, N - s) * w`.
3. Root at a centroid: every subtree has at most `N / 2` cities. A permutation that sends every city outside its own subtree exists (a laminar system of distinct representatives), and it reaches `2s` trips on every edge.
4. Fixed points can be removed without losing distance: if `v` stays and `u` goes to `w`, swap them to `v -> w`, `u -> v`, which gains `d(v, w) + d(u, v) - d(u, w) >= 0` by the triangle inequality.

| term | meaning |
|---|---|
| `s` | cities on one side of a removed highway |
| `w` | length of that highway |

## Code

```cpp
      target[edgeCount] = second;
      weight[edgeCount] = length;
      next[edgeCount] = head[first];
      head[first] = edgeCount;
```

```cpp
    for (int position = nodeCount - 1; position >= 1; position--) {
      const int node = order[position];
      total += 2LL * std::min(size[node], nodeCount - size[node]) * parentWeight[node];
      size[parent[node]] += size[node];
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the edges |
| space | O(N) |
