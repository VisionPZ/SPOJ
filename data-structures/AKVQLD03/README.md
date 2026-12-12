# AKVQLD03 - Trey and Matt (SPOJ)

<https://www.spoj.com/problems/AKVQLD03/>

## Problem

N offices in a line, each holding a number of fans. Two operations arrive in Q queries. `add P F` adds F fans to office P. `find A B` asks for the total fans in offices A through B inclusive. Print one total per `find`.

| item | bound |
|---|---|
| offices N | up to 1000000 |
| queries Q | up to 100000 |
| fans per add F | up to 10000 |
| positions | 1 to N |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
10 10
find 1 5
add 5 8
add 6 2
find 4 5
find 4 6
add 2 4
find 2 6
add 6 7
find 1 6
find 7 10
```

Output:

```
0
8
10
14
21
0
```

## Idea

Keep a Fenwick tree over the offices. An `add` climbs from its position to the right, adding to every node that covers it. A `find` answers with two prefix sums, `prefix(B) - prefix(A - 1)`, each walking left through the same nodes. Both operations touch about log N nodes.

## Why It Works

1. Node i stores the sum of the block ending at i with length `i and -i`.
2. Adding at position p visits exactly the nodes whose block contains p, once each.
3. A prefix sum at x visits exactly the disjoint blocks that tile `[1, x]`, so it adds each office once.
4. Subtracting the prefix at A-1 from the prefix at B leaves the offices in `[A, B]`.
5. Every fan count is a non-negative integer below 10^9, so a 64-bit sum is exact.

| term | meaning |
|---|---|
| `tree` | Fenwick array, one entry per office |
| `employeeCount` | N, the offices |
| `first`, `second` | query positions P and F, or A and B |

## Code

**Update: climb with the low bit.**
```cpp
        for (int index = first; index <= employeeCount; index += index & -index) {
          tree[index] += second;
        }
```

**Range sum: two prefix walks.**
```cpp
        for (int index = second; index > 0; index -= index & -index) total += tree[index];
        for (int index = first - 1; index > 0; index -= index & -index) total -= tree[index];
```

**Query dispatch.**
```cpp
      if (std::scanf("%7s %d %d", operation, &first, &second) != 3) return 0;
      if (operation[0] == 'a') {
```

## Complexity

| phase | time | space |
|---|---|---|
| one add | O(log N) | O(1) |
| one find | O(log N) | O(1) |
| whole input | O((N + Q) log N) | O(N) |

| measure | Big O |
|---|---|
| time | O(Q log N) |
| space | O(N) |

A direct scan of each range would cost O(QN); the Fenwick tree removes that factor.
