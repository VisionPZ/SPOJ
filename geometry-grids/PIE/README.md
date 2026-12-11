# PIE — Pie (SPOJ)

<https://www.spoj.com/problems/PIE/>

## Problem

N cylindrical pies of height 1 and radii up to 10000 must be cut into F+1 equal pieces (F friends and me), each piece from a single pie. Maximize the piece volume, printed with four decimals.

| item | bound |
|---|---|
| pies N | 1 to 10000 |
| friends F | 1 to 10000 |
| radius | 1 to 10000 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
3
3 3
4 3 3
1 24
5
10 5
1 4 2 3 4 5 6 5 4 2
```

Output:

```
25.1327
3.1416
50.2655
```

## Idea

Binary search the piece volume v. A pie of area a yields `floor(a/v)` pieces, so v is feasible when the total is at least F+1. A hundred halvings pin the largest feasible v well inside 1e-3.

## Why It Works

1. Each piece comes from one pie, so the number of pieces of size v is the sum of the floors.
2. That count decreases as v grows, so feasibility is monotone and bisection applies.
3. The largest feasible v is the answer, since a bigger piece would not leave enough pieces.
3. The volume of a pie is `pi r^2` because the height is 1.

| term | meaning |
|---|---|
| `areas` | `pi r^2` per pie |
| `piecesNeeded` | F + 1 |
| `low`, `high` | bisection bounds |

## Code

```cpp
    for (int iteration = 0; iteration < 100; iteration++) {
      const double middle = (low + high) / 2;
      int pieces = 0;
      for (int index = 0; index < pieCount && pieces < piecesNeeded; index++) {
        const double available = areas[index] / middle;
        pieces += available >= piecesNeeded ? piecesNeeded : static_cast<int>(available);
      }
      if (pieces >= piecesNeeded) {
        low = middle;
      } else {
        high = middle;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(100 N) | O(N) |

| measure | Big O |
|---|---|
| time | O(N log(1/eps)) per case |
| space | O(N) |
