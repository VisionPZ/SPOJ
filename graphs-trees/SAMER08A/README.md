# SAMER08A - Almost Shortest Path (SPOJ)

<https://www.spoj.com/problems/SAMER08A/>

## Problem

A directed weighted graph of N points and M one-way routes, with a start S and a destination D. Find the shortest S -> D path that uses no route belonging to any shortest S -> D path. Print its length, or -1 when no such path exists. Several test cases per file, ended by `0 0`.

| item | bound |
|---|---|
| N | 2 to 500 |
| M | 1 to 10^4 |
| route length P | 1 to 1000 |
| S, D | 0 to N-1, S != D |

Sample:

```
7 9
0 6
0 1 1
0 2 1
0 3 2
0 4 3
1 5 2
2 6 4
3 6 2
4 6 4
5 6 1
4 6
0 2
0 1 1
1 2 1
1 3 1
3 2 1
2 0 3
3 0 2
6 8
0 1
0 1 1
0 2 2
0 3 3
2 5 3
3 4 2
4 1 1
5 1 1
3 0 1
0 0
```

Output:

```
5
-1
6
```

## Idea

Run Dijkstra from S on the graph and from D on the reversed graph. A route `u -> v` of length `w` lies on some shortest path exactly when `fromSource[u] + w + toTarget[v] == fromSource[D]`. Drop every such route, then run Dijkstra once more on what remains and print the new distance, or -1 if D is unreachable.

## Why It Works

1. With positive route lengths, every shortest path is simple, and a route is on one exactly when a shortest prefix reaches `u` and a shortest suffix starts at `v`, i.e. the equality holds.
2. Removing all those routes leaves a graph whose S -> D paths use none of them, which is exactly the definition of the almost shortest path.
3. The shortest path in the remaining graph is therefore the required answer, and it is -1 exactly when D is unreachable there.
4. Distances fit comfortably in 64-bit integers: at most 499 routes of at most 1000, so below 5 * 10^5.

| term | meaning |
|---|---|
| `fromSource` | distance from S |
| `toTarget` | distance to D on the reversed graph |
| `best` | shortest S -> D distance |
| `remaining` | graph without the shortest-path routes |

## Code

```cpp
      if (fromSource[from[index]] < infinite && toTarget[to[index]] < infinite &&
          fromSource[from[index]] + length[index] + toTarget[to[index]] == best) {
        continue;
      }
      remaining[from[index]].push_back({to[index], length[index]});
```

```cpp
    const std::vector<long long> answer = shortestPaths(remaining, source);
    std::printf("%lld\n", answer[target] >= infinite ? -1LL : answer[target]);
```

## Complexity

| phase | time | space |
|---|---|---|
| two Dijkstras | O((N + M) log N) | O(N + M) |
| route filter | O(M) | O(M) |
| final Dijkstra | O((N + M) log N) | O(N + M) |

| measure | Big O |
|---|---|
| time | O((N + M) log N) per test case |
| space | O(N + M) per test case |
