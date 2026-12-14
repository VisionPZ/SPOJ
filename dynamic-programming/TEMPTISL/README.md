# TEMPTISL - Temptation Island (SPOJ)

<https://www.spoj.com/problems/TEMPTISL/>

## Problem

A student stands on vertex A of an N-gon fence and must reach the prize on vertex B
in exactly K moves, each move going to a neighbouring vertex (forward or backward).
The student contacts one vertex per move (the start vertex counts only on return).
Count the routes for every case, terminated by `-1 -1`.

| item | bound |
|---|---|
| N | at most 50 vertices |
| K | at most 50 moves |
| answer | below 2^63 - 1 |
| cases per file | until `-1 -1` |

Sample:

```
8 5
1 4
-1 -1
```

Output:

```
6
```

## Idea

Let `dp[v]` be the number of walks of the current length that end on vertex `v`.
Initially `dp[A] = 1`. Every step moves each walk to both neighbours
`(v+1) mod N` and `(v-1) mod N`; after K steps `dp[B]` is the answer.

## Why It Works

1. A legal route is exactly a length-K walk on the cycle: one move contacts one vertex,
   so exactly K vertices are contacted and the endpoint must be B.
2. The transition pours every walk ending at `v` into both neighbours, so by induction
   on the step count `dp[v]` equals the number of walks from A to `v` of that length.
3. On tiny polygons the two directions can land on the same vertex; both choices are
   added, which is why N=2 doubles the count every step.
4. Every count is at most 2^K ≤ 2^50, so signed 64-bit arithmetic is exact.

## Code

```cpp
        next[(vertex + 1) % vertexCount] += current[vertex];
        next[(vertex + vertexCount - 1) % vertexCount] += current[vertex];
```

```cpp
      for (int vertex = 0; vertex < vertexCount; vertex++) next[vertex] = 0;
```

```cpp
    std::printf("%lld\n", current[target]);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(K·N) | O(N) |
| whole file | O(sum of K·N) | O(N) |
