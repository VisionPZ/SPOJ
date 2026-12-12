# ADV04J - Invisible point (SPOJ)

<https://www.spoj.com/problems/ADV04J/>

## Problem

A convex regular n-gon is drawn and a point is marked invisibly. Each question is a line, answered with the side of the line the point lies on. What is the minimum number of questions, in the worst case, that decide whether the point is inside the n-gon?

| item | bound |
|---|---|
| cases t | up to 100 |
| sides n | 3 to 1000000 |

Sample (n = 4):

```
1
4
```

Output:

```
3
```

## Idea

First locate the point's sector: the n rays from the centre through the vertices cut the plane into n sectors, and a line through the centre splits those sectors into two contiguous halves, so `ceil(log2 n)` questions binary-search the sector. Inside the sector the point lies between two adjacent rays, and the single side joining their vertices decides inside versus outside with one more question. The answer is `1 + ceil(log2 n)`.

## Why It Works

1. Each question has two answers, so `k` questions distinguish at most `2^k` cases; the n sectors are symmetric and a line through the centre can only split them into two contiguous arcs, which forces at least `ceil(log2 n)` questions to know the sector.
2. Once the sector between rays to vertices `v` and `v+1` is known, the polygon locally lies on one side of the edge `v, v+1`, so one question about that edge decides membership.
3. A point just inside and a point just outside that edge answer every earlier question identically, so the extra question is necessary too.
4. The code computes `1 + ceil(log2 n)` by doubling `covered` from 1 until it reaches n, which uses exact integers for n up to 1000000.

| term | meaning |
|---|---|
| `sideCount` | n, the number of sides |
| `covered` | largest power of two reached so far |

## Code

```cpp
    int questions = 1;
    int covered = 1;
    while (covered < sideCount) {
      covered <<= 1;
      questions++;
    }
```

```cpp
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount--) {
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log n) | O(1) |
| whole input | O(t log n) | O(1) |

| measure | Big O |
|---|---|
| time | logarithmic in n per test case |
| space | constant |
