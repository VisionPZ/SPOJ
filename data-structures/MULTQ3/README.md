# MULTQ3 — Multiples of 3 (SPOJ)

<https://www.spoj.com/problems/MULTQ3/>

## Problem

N zeros support two operations: add 1 to every index in [A, B], or report how many values in [A, B] are divisible by 3. N and Q are up to 100000.

| item | bound |
|---|---|
| N | up to 100000 |
| operations Q | up to 100000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
4 7
1 0 3
0 1 2
0 1 3
1 0 0
0 0 3
1 3 3
1 0 3
```

Output:

```
4
1
0
2
```

## Idea

A lazy segment tree storing for each segment how many elements have remainder 0, 1 and 2 modulo 3. Adding one rotates the three counts, so an update is a rotation plus a lazy flag, and a query reads the remainder-0 count.

## Why It Works

1. Adding 1 turns remainder 0 into 1, 1 into 2 and 2 into 0, which is exactly a rotation of the three counters.
2. Rotations compose, so the lazy flag is the number of pending additions modulo 3.
3. Pushing before descending keeps every stored counter correct.
4. A query over a range sums the fully covered segments, which partition the range.

| term | meaning |
|---|---|
| `remainder0/1/2[node]` | counts per residue |
| `lazy[node]` | pending additions modulo 3 |

## Code

```cpp
static void apply(int node) {
  const int saved = remainder2[node];
  remainder2[node] = remainder1[node];
  remainder1[node] = remainder0[node];
  remainder0[node] = saved;
  lazy[node] = (lazy[node] + 1) % 3;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one operation | O(log N) | O(1) |
| all operations | O(Q log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(Q log N) |
| space | O(N) |
