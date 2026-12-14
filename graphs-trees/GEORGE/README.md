# GEORGE - Mister George (SPOJ)

<https://www.spoj.com/problems/GEORGE/>

## Problem

A town of N intersections and M two-way streets. Mister George drives a given route of G intersections starting at minute 0, and while he is on a street nobody may enter it. Luka starts at intersection A exactly K minutes later and must reach B. Output the least driving time Luka needs.

A street that George enters at minute t and crosses in L minutes is closed for entry during minutes t through t+L-1; Luka may still enter at minute t-1 or at t+L, and a vehicle already on the street when George arrives keeps driving.

| item | bound |
|---|---|
| N | 2 to 1000 |
| M | 2 to 10000 |
| K | 0 to 1000 |
| G | 0 to 1000 |
| street length | 1 to 1000 |

Sample:

```
6 5
1 6 20 4
5 3 2 4
1 2 2
2 3 8
2 4 3
3 6 10
3 5 15
```

Output:

```
21
```

## Idea

George's route assigns one closed interval `[start, start + length)` to every street he uses. Luka's schedule is then an earliest-arrival Dijkstra: reaching an intersection earlier is never worse, because he may wait there, so one distance per intersection suffices. When an edge is entered inside its closed interval, the entry is delayed to the interval's end.

## Why It Works

1. Waiting at an intersection is free, so an arrival at time t dominates every later arrival at the same intersection.
2. For one street, the earliest legal entry time is monotone in the desired entry time, so relaxing an edge with the earliest arrival gives the earliest possible arrival at the other end.
3. Therefore Dijkstra's greedy order settles each intersection at its true earliest arrival.
4. George uses every street at most once, so each street carries at most one closed interval.

| term | meaning |
|---|---|
| `block` | minute George enters the street, or -1 |
| `entry` | first minute Luka may enter the street |
| `dist` | earliest arrival minute at an intersection |

## Code

```cpp
        for (size_t i = 0; i < adj[u].size(); i++) {
            const Edge &e = adj[u][i];
            long long entry = d;
            if (e.block >= 0) {
                long long stop = e.block + e.len;
                if (entry >= e.block && entry < stop) entry = stop;
            }
            long long next = entry + e.len;
            if (next < dist[e.to]) {
                dist[e.to] = next;
                pq.push(Item(next, e.to));
            }
        }
```

```cpp
    long long clock = 0;
    for (int i = 0; i + 1 < g; i++) {
        int u = route[i];
        int v = route[i + 1];
        long long key = (long long)min(u, v) * (n + 1) + max(u, v);
        auto it = length_of.find(key);
        int len = (it == length_of.end()) ? 0 : it->second;
        block_start[key] = clock;
        clock += len;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| George's schedule | O(M + G) | O(M) |
| Dijkstra | O((N + M) log N) | O(N + M) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) |
| space | O(N + M) |
