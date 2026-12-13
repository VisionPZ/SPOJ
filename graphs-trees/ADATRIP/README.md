# ADATRIP - Ada and Trip (SPOJ)

<https://www.spoj.com/problems/ADATRIP/>

## Problem

An undirected weighted graph of N cities and M roads (multi-edges and self-edges are legal) answers Q queries: for each arrival city, print the shortest-path distance to the most distant reachable city and how many cities sit at that distance. Unreachable cities are not counted.

| item | bound |
|---|---|
| N | 1 to 500000 |
| M | 0 to 1000000 |
| edge length L | 0 to 10 |
| queries Q | max(N, M) x Q ≤ 10000000 |

Sample:

```
10 10 10
1 1 1
1 2 1
1 2 3
3 1 1
5 4 10
8 5 10
5 6 5
6 7 3
6 9 3
9 7 4
0
1
2
3
4
5
6
7
8
9
```

Output:

```
0 1
1 2
2 1
2 1
20 1
10 2
15 2
18 2
20 1
18 2
```

## Idea

Each query is one single-source shortest path. With edge lengths only 0 to 10, Dial's algorithm replaces the heap with 11 circular buckets indexed by `distance % 11`: the next city is always taken from the bucket of the current distance, so every city is settled once and every road is relaxed once. The answer pass then scans the settled distances for the maximum and its multiplicity, and repeated queries are answered from two cached arrays.

## Why It Works

1. All road lengths are at most 10, so any city pushed while processing distance `d` has a tentative distance in `[d, d + 10]`; 11 buckets therefore never mix an unsettled city with one that is already settled.
2. Buckets are processed in nondecreasing distance order, which is exactly Dijkstra's order; a stale entry is discarded when `distance[node] != current`.
3. A city is settled with its final distance the first time the bucket of that distance is processed, so the full distance array is exact after the loop.
4. Cities with `INF` distance are skipped, which matches the sample: query `0` answers `0 1` although the rest of the graph is unreachable.
5. Caching a query's answer in arrays indexed by city keeps repeated queries O(1), and the guarantee `max(N, M) x Q ≤ 10^7` bounds the total work.

| term | meaning |
|---|---|
| `distance` | shortest distance from the current query city |
| `pending` | entries still stored in the buckets |
| `count` | number of cities at the maximum distance |

## Code

```cpp
            int node = buckets[index].back();
            buckets[index].pop_back();
            --pending;
            if (distance[node] != current) {
                continue;
            }
            for (int edge = start[node]; edge < start[node + 1]; ++edge) {
                int other = target[edge];
                int candidate = current + weight[edge];
                if (candidate < distance[other]) {
                    distance[other] = candidate;
                    buckets[candidate % BUCKET_COUNT].push_back(other);
                    ++pending;
                }
            }
```

```cpp
        int best = 0;
        int count = 0;
        for (int node = 0; node < n; ++node) {
            if (distance[node] == INF) {
                continue;
            }
            if (distance[node] > best) {
                best = distance[node];
                count = 1;
            } else if (distance[node] == best) {
                ++count;
            }
        }
```

```cpp
        if (cachedDistance[source] >= 0) {
            writeInt(cachedDistance[source]);
            writeSeparator(' ');
            writeInt(cachedCount[source]);
            writeSeparator('\n');
            continue;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one query | O(M + N + D), D ≤ 10(N-1) | O(N + M) |
| all queries | O(Q x (M + 10N)) | O(N + M) |

| measure | Big O |
|---|---|
| time | bounded by the `max(N, M) x Q ≤ 10^7` guarantee |
| space | adjacency O(N + M), buckets and caches O(N) |
