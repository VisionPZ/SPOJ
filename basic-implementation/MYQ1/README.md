# MYQ1 - The Blind Passenger (SPOJ)

<https://www.spoj.com/problems/MYQ1/>

## Problem

A bus numbers seat 1 for the conductor and then fills rows of five seats, two on the left (W, A) and three on the right (A, M, W). Odd rows are numbered left to right, even rows right to left. For each of t seat numbers, print the row, the seat position (W, A or M) and the side (L or R), or "poor conductor" for seat 1.

| item | bound |
|---|---|
| test cases t | up to 10^5 |
| seat number n | up to 10^9 |
| judge limit | 1 s, 1536 MB |

Layout of the first two rows:

```
      RowNo Left   Right
            W  A   A  M  W
      1     02 03  04 05 06
      2     11 10  09 08 07
```

Sample:

```
3
1
2
3
```

Output:

```
poor conductor
1 W L
1 A L
```

## Idea

Seat 1 is the conductor. Every later row holds exactly five seats, so seat n (n >= 2) sits in row `(n - 2) / 5 + 1` at slot `(n - 2) % 5` counted from the left of the numbering. The physical layout is always the same five spots, and even rows are numbered from the right, so the physical index is the slot for odd rows and `4 - slot` for even rows.

## Why It Works

1. After the conductor, seats are consecutive and five of them fill each row, so the row and slot follow from one division and one remainder.
2. The five physical spots are W L, A L, A R, M R, W R from left to right in every row.
3. Odd rows count left to right, even rows count right to left, which is exactly the reversal `4 - slot`.
4. Each test case needs one division, one remainder and a table lookup, independent of n.

| term | meaning |
|---|---|
| `index` | n - 2, the seat offset after the conductor |
| `row` | index / 5 + 1 |
| `slot` | index % 5, counted along the row's numbering |
| `physical` | slot for odd rows, 4 - slot for even rows |

## Code

```cpp
        const long long index = n - 2;
        const long long row = index / 5 + 1;
        const int slot = static_cast<int>(index % 5);
        const int physical = (row % 2 == 1) ? slot : 4 - slot;
```

```cpp
        if (n == 1) {
            std::printf("poor conductor\n");
            continue;
        }
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(1) | O(1) |
| all cases | O(t) | O(1) |
