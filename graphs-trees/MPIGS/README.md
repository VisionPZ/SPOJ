# MPIGS - Pigs (SPOJ)

<https://www.spoj.com/problems/MPIGS/>

## Problem

M locked pig-houses hold initial pig counts, and N customers arrive in order. Customer i holds keys to A houses and wants at most B pigs. When he arrives, every house he can open is unlocked; Mirko sells him some pigs, then may redistribute the remaining pigs among those unlocked houses. Maximize the total number of pigs sold.

| item | bound |
|---|---|
| houses M | 1 to 1000 |
| customers N | 1 to 100 |
| pigs per house | 0 to 1000 |
| keys A per customer | 0 to M |
| wanted B | can be 0 (and up to the 32-bit range) |

Sample:

```
3 3
3 1 10
2 1 2 2
2 1 3 3
1 2 6
```

Output:

```
7
```

## Idea

Once a customer opens a set of houses, all remaining pigs in them form one pool that Mirko may place in any of them. Any later customer who opens one house of that pool can therefore reach the whole pool. Build a flow network:

| edge | capacity |
|---|---|
| source -> customer | pigs of each house this customer is the first to open |
| previous opener -> customer | infinite, for every house opened before |
| customer -> sink | B |

The answer is the maximum flow from source to sink, computed with Dinic.

## Why It Works

1. Pigs only move when a customer unlocks houses, so they can only be sold through customers holding a key to some house of their pool.
2. After a customer leaves, his pool is fully mixed: unlimited house capacity lets Mirko put all of it in any unlocked house, so a later opener of any house in the pool gains access to all of it, which the infinite edge encodes.
3. A sale of s pigs to customer i is exactly s units of flow through the edge i -> sink, capped by B.
4. Every legal sales plan maps to a flow of the same value and every integral flow maps back to a legal plan, so the maximum flow equals the maximum number of pigs sold.

## Code

```cpp
static void addArc(int from, int to, int capacity) {
  adjacency[from].push_back({to, capacity, static_cast<int>(adjacency[to].size())});
  adjacency[to].push_back({from, 0, static_cast<int>(adjacency[from].size()) - 1});
}
```

```cpp
      if (lastOpened[house] == 0) {
        addArc(source, customer, pigs[house]);
      } else {
        addArc(lastOpened[house], customer, unbounded);
      }
      lastOpened[house] = customer;
```

```cpp
  while (buildLevels(source, sink)) {
    std::fill(next.begin(), next.end(), 0);
    while (true) {
      const int pushed = pushFlow(source, sink, unbounded);
      if (pushed == 0) break;
      total += pushed;
    }
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one Dinic run | O(V^2 E) | O(V + E) |
| whole input | O(V^2 E) with V = N + 2, E <= M + N | O(V + E) |

With N <= 100 and M <= 1000 the network has at most 102 vertices and about 1100 arcs, so the flow is computed in milliseconds.
