# SOLDIERS - Soldiers (SPOJ)

<https://www.spoj.com/problems/SOLDIERS/>

## Problem

Place the maximum number of soldiers on an m x n chess board so that no two
attack each other. A soldier attacks the immediate diagonal neighbours.

| item | bound |
|---|---|
| cases t | up to 100 |
| m, n | 1 to 10^30 |

Sample:

```
4
10 10
3 3
5 5
3 6
```

Output:

```
50
6
15
12
```

## Idea

A soldier only attacks diagonally, so moving from (r, c) always changes r and c
by one each and preserves the parity of r + c: the board splits into two
independent sub-boards. Inside one parity class the map
(r, c) -> ((r + c) / 2, (r - c) / 2) turns diagonal adjacency into ordinary
4-neighbour adjacency, so each class is a grid graph. A grid graph is
bipartite and its maximum independent set is its larger colour class, which
leaves two candidate patterns on the original board: every other row filled,
or every other column filled. With a = min(m, n) and b = max(m, n) the answer
is max(b * ceil(a / 2), a * ceil(b / 2)).

## Why It Works

1. Two soldiers attack each other exactly when their rows differ by one and
   their columns differ by one, so r + c parity never crosses a conflict.
2. In rotated coordinates each parity class is a grid graph, and a grid graph
   has a matching saturating its smaller colour class, hence its maximum
   independent set is the larger colour class.
3. The colour classes of the two components have sizes
   ceil(m/2)ceil(n/2), floor(m/2)floor(n/2), ceil(m/2)floor(n/2) and
   floor(m/2)ceil(n/2); summing the larger class of each component simplifies
   to max(b * ceil(a / 2), a * ceil(b / 2)).
4. Both patterns are realizable on the board, so the bound is tight.

| term | meaning |
|---|---|
| `shortSide` | min(m, n) |
| `longSide` | max(m, n) |

## Code

```cpp
    string byLongSide = multiplyBig(halfCeil(shortSide), longSide);
    string byShortSide = multiplyBig(shortSide, halfCeil(longSide));
    string answer = compareBig(byLongSide, byShortSide) >= 0 ? byLongSide : byShortSide;
```

```cpp
  for (int index = static_cast<int>(buffer.size()) - 1; index > 0; index--) {
    buffer[index - 1] += buffer[index] / 10;
    buffer[index] %= 10;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(D^2) | O(D) |

| measure | Big O |
|---|---|
| time | quadratic in D, the number of digits of m and n (D <= 31) |
| space | O(D) |
