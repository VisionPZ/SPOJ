# AKBAR - Akbar, the Great Emperor (SPOJ)

<https://www.spoj.com/problems/AKBAR/>

## Problem

A connected kingdom of N cities and R two-way roads receives M soldiers at cities K with strength S: a soldier protects every city within distance S of his base. Decide whether every city is protected by exactly one soldier.

| item | bound |
|---|---|
| cases T | up to 10 |
| cities N | up to 10^6 |
| roads R | N-1 to 10^7 |
| soldiers M | at least 1 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
3 2 2
1 2
2 3
1 2
2 0
4 5 2
1 4
1 2
1 3
4 2
3 4
2 1
3 0
```

Output:

```
No
Yes
```

## Idea

Multi-source breadth-first search where each city remembers which soldier claimed it. Start all soldiers at once with their strengths, expand only while strength remains, and report a conflict whenever a wave touches a city claimed by another soldier. The answer is Yes when there is no conflict and every city is claimed.

## Why It Works

1. A soldier protects exactly the cities at distance at most his strength, which is his BFS ball.
2. Two soldiers protecting one city means their balls overlap, so the waves must meet at a claimed city, which is flagged.
3. Every city must be claimed, otherwise someone is unprotected.
4. Each city and road is processed once, so the work is linear.

| term | meaning |
|---|---|
| `claimed` | soldier id owning each city, -1 if none |
| `pending` | (city, remaining strength) |
| `conflict` | a city protected twice |

## Code

```cpp
      for (const int next : adjacency[node]) {
        if (claimed[next] == -1) {
          claimed[next] = claimed[node];
          covered++;
          pending.push_back({next, remaining - 1});
        } else if (claimed[next] != claimed[node]) {
          conflict = true;
        }
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N + R) | O(N + R) |

| measure | Big O |
|---|---|
| time | O(N + R) per case |
| space | O(N + R) |
