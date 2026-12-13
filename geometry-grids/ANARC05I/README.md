# ANARC05I - Counting Polygons (SPOJ)

<https://www.spoj.com/problems/ANARC05I/>

## Problem

A pen starts at the origin and follows a sequence of `U`, `D`, `L`, `R` moves, drawing one unit segment per letter. Segments may touch at points but never overlap. For each sequence, count the closed polygons that contain no lines inside. Sequences end with `Q`; a line holding only `Q` ends the input.

| item | bound |
|---|---|
| sequence length | smaller than 1000 |
| letters | `U`, `D`, `L`, `R`, terminator `Q` |
| output | one integer per test case |

Sample:

```
UURDLLQ
UURRRDLLLLUURRRDDDQ
Q
```

Output:

```
1
3
```

## Idea

The drawing is a connected planar graph: the segments are edges and the lattice points they touch are vertices. Euler's formula gives `V - E + F = 2`, where `F` counts the outer face too, so the number of closed polygons is `E - V + 1`. A case is answered by counting its moves (`E`) and its distinct visited points (`V`).

## Why It Works

1. Every move adds exactly one edge, and every distinct lattice point visited is exactly one vertex; the walk is a single connected graph, so Euler's formula applies with one component.
2. Unit axis-aligned segments can only meet at lattice points, so `V` is simply the set of visited points and no crossing creates a vertex that the walk did not visit.
3. Because segments never overlap, each move is a distinct edge and `E` is the number of moves.
4. Every bounded face is a closed polygon with no line inside it, and every such polygon is a bounded face, so `E - V + 1` is the answer.

| term | meaning |
|---|---|
| `moves` | number of drawn segments (`E`) |
| `seen` | distinct lattice points visited (`V`) |

## Code

```cpp
while (std::scanf(" %c", &c) == 1) {
```

```cpp
            std::printf("%d\n", moves - static_cast<int>(seen.size()) + 1);
```

```cpp
            seen.insert((x + 1024) * 4096 + (y + 1024));
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(length) | O(length) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | linear in the longest sequence |
