# SAMER08G - Pole Position (SPOJ)

<https://www.spoj.com/problems/SAMER08G/>

## Problem

During a race the pole shows each car's current position together with the number of positions it has won (positive) or lost (negative) relative to the starting grid. Reconstruct the starting grid, or print `-1` when the pole data cannot come from any grid.

| item | bound |
|---|---|
| cars per race N | 2 to 1000 |
| car number C | 1 to 10000, all different |
| position change P | -1000000 to 1000000 |
| test cases | until a line containing only 0 |

Sample:

```
4
1 0
3 1
2 -1
4 0
0
```

Output:

```
1 2 3 4
```

## Idea

A car listed at current position `i` with change `P` started at position `i + P`. Write each car into that starting slot. If the slot lies outside `1..N` or is already taken, no starting grid exists; otherwise the filled slots, read from 1 to N, are the grid.

## Why It Works

1. Winning `P` positions means the car moved up by `P`, so `start = current + P`; losing positions give a negative `P` and a smaller start.
2. A starting grid is a permutation of the N cars, so every slot `1..N` must be claimed exactly once.
3. A slot outside `1..N` or claimed by two cars contradicts that permutation, so the answer is `-1`.
4. When all N slots are filled exactly once, the assignment is a valid grid and it is the only one consistent with the pole.

| term | meaning |
|---|---|
| `position` | current place of the car on the pole |
| `delta` | positions won (positive) or lost (negative) |
| `start` | reconstructed starting place |
| `placed` | car number stored per starting slot |

## Code

```cpp
      int start = position + delta;
      if (start < 1 || start > carCount || placed[start] != 0) {
        valid = false;
      } else {
        placed[start] = car;
      }
```

```cpp
    for (int position = 1; position <= carCount; position++) {
      if (position > 1) std::printf(" ");
      std::printf("%d", placed[position]);
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(N) |
| all cases | O(total input) | O(N) |

| measure | Big O |
|---|---|
| time | linear in the number of cars |
| space | one slot array of N+1 integers |
