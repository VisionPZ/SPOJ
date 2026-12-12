# WTK - Soup Boys (SPOJ)

<https://www.spoj.com/problems/WTK/>

## Problem

N girls stand in a circle. The leader removes girl 1, then skips one girl and removes the next, then skips two girls and removes the next, and so on with the skip growing by one after every removal. The last girl left is free. For each test case print the initial 1-based position of that girl.

| item | bound |
|---|---|
| cases T | up to 250 |
| girls N | up to 100000 |

Sample:

```
3
2
1
5
```

Output:

```
2
1
4
```

## Idea

This is the Josephus elimination with a step that grows by one per removal. With `m` girls left the step is `j = N - m + 1` (the first removal uses step 1). Let `S(m)` be the survivor's 0-based position among `m` girls under steps `j, j+1, ...`. Removing the girl at offset `(j-1) mod m` leaves `m-1` girls counted from the next one, so `S(m) = (S(m-1) + j) mod m` and `S(1) = 0`. Iterating `m = 2..N` and adding one gives the 1-based answer.

## Why It Works

1. After one removal the remaining circle is the same game with one fewer girl, a step one larger, and the count starting at the girl after the removed one.
2. Re-indexing from that start rotates the circle, so the survivor among the `m-1` girls is `S(m-1)` in the rotated frame.
3. Rotating back adds the removed offset plus one, i.e. `j`, modulo `m`, which is exactly the recurrence.
4. Induction from `S(1) = 0` gives the survivor for every `m`, and the final `m = N` value is the answer for the full circle.

| term | meaning |
|---|---|
| `girlCount` | N, the size of the circle |
| `survivor` | 0-based position of the survivor |
| `size` | current circle size `m` |

## Code

```cpp
    int survivor = 0;
    for (int size = 2; size <= girlCount; size++) {
      survivor = (survivor + girlCount - size + 1) % size;
    }
```

```cpp
    std::printf("%d\n", survivor + 1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |
| all cases | O(sum of N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in N per test case |
| space | O(1) |
