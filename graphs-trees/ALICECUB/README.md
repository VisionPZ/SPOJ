# ALICECUB - Alice’s Cube (SPOJ)

<https://www.spoj.com/problems/ALICECUB/>

## Problem

A hypercube has 16 vertices, numbered 1 to 16, each holding one light bulb; exactly 8 bulbs are on and 8 are off. One operation swaps the states of two adjacent bulbs that differ. For each case, print the minimum operations needed to reach the target state where vertices 1 to 8 are off and 9 to 16 are on, as `Case #k: d`, or `Case #k: more` when the minimum is larger than 3.

| item | bound |
|---|---|
| test cases | about 13000 in total |
| bulbs per case | 16 |
| on bulbs per case | exactly 8 |
| printed distances | 0 to 3, otherwise `more` |

Sample input:

```
3
0 0 0 0 0 0 0 0 1 1 1 1 1 1 1 1
0 1 0 0 0 0 0 0 1 0 1 1 1 1 1 1
0 0 0 0 0 0 1 0 1 0 1 1 1 1 1 1
```

Sample output:

```
Case #1: 0
Case #2: 1
Case #3: more
```

## Idea

Only the set of lit vertices matters, and a move slides one on bulb along an edge into an off neighbour, so the states are the 8-subsets of the 16 vertices and the moves are the edges of the hypercube restricted to them. Precompute the distance from the target state with a breadth-first search that stops at depth 3, then answer each case with one table lookup.

## Why It Works

1. A move preserves the number of on bulbs and exchanges one set bit with one clear adjacent bit, which is exactly an edge of the state graph.
2. Every legal sequence is a path in that graph, so the breadth-first distance from the target is the exact minimum for each state.
3. Every distance above 3 prints `more`, so stopping the search at depth 3 loses nothing; unvisited states are reported as `more`.
4. The picture numbering is the standard 4-bit labelling of the cube: vertex `i` is adjacent to `i` with one bit flipped, which makes 1 to 8 one 3-dimensional sub cube and 9 to 16 the opposite one.

| term | meaning |
|---|---|
| `state` | 16-bit mask of the lit vertices |
| `target` | mask with vertices 9 to 16 set |
| `distance` | breadth-first distance from `target`, -1 when above 3 or unreachable |

## Code

```cpp
  int target = 0;
  for (int vertex = 8; vertex < 16; vertex++) target |= 1 << vertex;
```

```cpp
        int other = vertex ^ (1 << bit);
        if (other < vertex) continue;
        if (((state >> vertex) & 1) == ((state >> other) & 1)) continue;
        int next = state ^ (1 << vertex) ^ (1 << other);
        if (distance[next] != -1) continue;
        distance[next] = distance[state] + 1;
        queue[tail++] = next;
```

```cpp
    if (steps >= 0 && steps <= 3)
      std::printf("Case #%d: %d\n", caseIndex, steps);
    else
      std::printf("Case #%d: more\n", caseIndex);
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(2^16 · 16) | O(2^16) |
| one case | O(16) | O(1) |

| measure | Big O |
|---|---|
| time | O(2^16 · 16 + T · 16) |
| space | O(2^16) |
