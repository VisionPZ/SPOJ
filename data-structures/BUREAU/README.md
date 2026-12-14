# BUREAU - Law archive (SPOJ)

<https://www.spoj.com/problems/BUREAU/>

## Problem

A kingdom records every law passed. A law is either a `declare` (a new norm) or a `cancel i` (it cancels law i). A law is active if and only if no active law cancels it. After all n laws, print the number of active laws and their numbers in increasing order.

| item | bound |
|---|---|
| cases T | not bounded by the statement |
| laws per case n | 1 to 100000 |
| law number i in `cancel i` | 1 to n, always a previous law |
| time limit | 1 s |
| source limit | 50000 B |

Sample:

```
1
5
declare
cancel 1
declare
cancel 2
cancel 3
```

Output:

```
3
1 4 5
```

## Idea

A `cancel i` law removes law i only while the cancelling law itself is active, and a cancelled canceller brings its victim back. Every law points only at an earlier law, so the dependency graph is a forest directed from higher to lower indices. Start with every law active and sweep laws from n down to 1: an active law deactivates its target. By the time law i is visited, every law that could cancel i has already been decided.

## Why It Works

1. A law j can only cancel a law i with i < j, so processing in decreasing index order visits each target after all of its cancellers.
2. `active[i]` is true exactly while no processed canceller of i was active; a canceller that is itself cancelled never deactivates i, which matches the recursive definition.
3. The statement's rule is well founded for the same reason: the activity of a law depends only on laws with larger indices, so the descending sweep computes the unique assignment satisfying it.
4. The output scan keeps increasing indices, so the active list is printed in the required order.

| term | meaning |
|---|---|
| `cancelled[law]` | target of a cancel law, 0 for declare |
| `active[law]` | whether the law survives in the final archive |

## Code

```cpp
    for (int law = lawCount; law >= 1; law--) {
      if (active[law] && cancelled[law] != 0) active[cancelled[law]] = 0;
    }
```

```cpp
      bool isCancel = pos < data.size() && data[pos] == 'c';
      while (pos < data.size() && data[pos] > ' ') pos++;
      if (isCancel) cancelled[law] = nextInt(data, pos);
```

## Complexity

| phase | time | space |
|---|---|---|
| read and parse | O(input) | O(input) |
| one case | O(n) | O(n) |
| output | O(active laws) | O(output) |

| measure | Big O |
|---|---|
| time | linear in the total number of laws |
| space | O(n) per test case |
