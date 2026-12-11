# ELEVTRBL — Elevator Trouble (SPOJ)

<https://www.spoj.com/problems/ELEVTRBL/>

## Problem

An elevator in a building of f floors starts at floor s, has an UP button of u floors and a DOWN button of d floors, and never leaves the building. Find the minimum button presses to reach floor g, or print `use the stairs`.

Input is one line `f s g u d`.

| item | bound |
|---|---|
| floors f | up to 1000000 |
| u, d | up to 1000000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10 1 10 2 1
```

Output:

```
6
```

## Idea

Breadth-first search over floors 1..f, where each floor has at most two successors, `floor+u` and `floor-d`, kept only inside the building. The first time floor g is dequeued, its distance is minimal.

## Why It Works

1. Each press is one edge of cost 1, so the number of presses is the path length.
2. Breadth-first search explores by nondecreasing distance, so the first arrival at g is optimal.
3. The distance array marks visited floors, so each floor enters the queue once.
4. A move that would leave the building is a no-op and is skipped, exactly as the statement describes.

| term | meaning |
|---|---|
| `distance[floor]` | presses needed, -1 if unvisited |
| `pending` | breadth-first queue |

## Code

```cpp
    const int nexts[2] = {floor + up, floor - down};
    for (const int next : nexts) {
      if (next < 1 || next > floors || distance[next] >= 0) continue;
      distance[next] = distance[floor] + 1;
      pending.push(next);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(f) | O(f) |

| measure | Big O |
|---|---|
| time | O(f) |
| space | O(f) |
