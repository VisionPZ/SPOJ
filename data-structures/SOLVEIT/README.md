# SOLVEIT — Next Marked Index (SPOJ)

https://www.spoj.com/problems/SOLVEIT/

## Problem

A zero array of `n` positions receives `q` queries. Type 1 turns position `k` into -1. Type 2 asks for the smallest position at least `y` that holds -1, or -1 when no such position exists.

Input starts with `n q`, then one line per query: `1 k` or `2 y`. Print one line for each type-2 query.

| Limit | Value |
|---|---|
| n, q | up to 10^6 |
| k, y | 1 to n |
| time | 1 s |
| memory | 1536 MB |
| source | 50000 B |

Sample input:

```
5 5
2 3
1 2
2 1
2 3
2 2
```

Sample output:

```
-1
2
-1
2
```

## Idea

Picture a row of numbered switches that flip on once and stay on, plus a counter that answers "first switch on at or after y" by counting the switches before y and then locating the one with the next rank.

The program keeps a Fenwick tree (a binary indexed tree) over positions, with 1 at every marked position. A type-1 query adds 1 at `k` in O(log n). A type-2 query counts the marks below `y`, then descends the tree to the position holding the next mark, also in O(log n).

A naive scan from `y` upward costs O(n) per query, which reaches 10^12 steps in the worst case. The tree turns each query into about 20 steps.

## Why It Works

1. `prefixCount(y - 1)` counts the marks strictly before `y`.
2. The first mark at or after `y` is the mark ranked `prefixCount(y - 1) + 1`.
3. `findByRank` tests powers of two from large to small. It moves to a block only when that block's count stays below the target rank, so it stops one position before the answer.
4. A repeated type-1 query at the same position inflates that position's count. The rank test still lands on that position, so duplicates stay correct.

The sample walkthrough shows each answer:

| Query | Marked positions | Answer |
|---|---|---|
| `2 3` | none | -1 |
| `1 2` | {2} | |
| `2 1` | {2} | 2 |
| `2 3` | {2} | -1 |
| `2 2` | {2} | 2 |

Every answer is the smallest marked position at or above `y`.

## Code

Mark one position. `position & -position` is the low bit that walks up the tree, and the loop runs O(log n) times:

```cpp
void addPosition(int position) {
  for (; position <= sizeLimit; position += position & -position) {
    fenwick[position] += 1;
  }
}
```

Find the position of the mark with a given rank. `step` starts at the largest power of two below `sizeLimit`, and each accepted block subtracts its count from the target:

```cpp
int findByRank(int rank) {
  int position = 0;
  int remaining = rank;
  int step = 1;
  while (step <= sizeLimit) step <<= 1;
  for (step >>= 1; step > 0; step >>= 1) {
    int candidate = position + step;
    if (candidate <= sizeLimit && fenwick[candidate] < remaining) {
      position = candidate;
      remaining -= fenwick[candidate];
    }
  }
  return position + 1;
}
```

Answer one query. The rank is the count below `y` plus one, and a result past `n` means no mark exists:

```cpp
    if (type == 1) {
      addPosition(argument);
    } else {
      int rank = prefixCount(argument - 1) + 1;
      int position = findByRank(rank);
      writeInt(position <= arraySize ? position : -1);
    }
```

## Complexity

| Phase | Time | Space |
|---|---|---|
| type-1 update | O(log n) | O(1) |
| type-2 query | O(log n) | O(1) |
| all q queries | O(q log n) | O(n) for the tree |

Total: O(q log n) time and O(n) space, against O(nq) for the scan-from-y approach.
