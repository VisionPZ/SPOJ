# PIZZALOC - Pizza locations (SPOJ)

<https://www.spoj.com/problems/PIZZALOC/>

## Problem

Pick K of M candidate restaurant locations so that the delivery circles of
radius R cover the maximum number of people living in N solitaires. A
solitaire is covered when its Euclidean distance to some chosen location is at
most R, and its people are counted once even when several restaurants cover it.

| item | bound |
|---|---|
| restaurants K | 1 to 10 |
| radius R | 1 to 500 |
| locations M | K to 20 |
| solitaires N | 1 to 100 |
| coordinates | -1000 to 1000 |
| people per solitaire | 1 to 100 |

Sample:

```
2 2
3
1 0
4 0
7 0
4
0 0 1
3 0 7
5 0 9
8 0 1
```

Output:

```
18
```

## Idea

For every location, precompute a bitset of the solitaires inside its delivery
circle: squared distance `dx*dx + dy*dy <= R*R` avoids floating point, and two
64-bit words hold the at most 100 solitaires. Then enumerate every K-subset of
the M locations with Gosper's hack, OR the bitsets of the chosen locations and
add the people of the set bits. The largest sum over all subsets is the answer.

## Why It Works

1. A set of restaurants covers exactly the union of the individual bitsets, so
   a solitaire covered twice contributes its people once.
2. Squared integer distance preserves the `distance <= R` comparison, since
   both sides are non-negative.
3. Gosper's hack visits each bit pattern with exactly K set bits once, so every
   possible choice of K locations is examined, and the maximum is exact.
4. With M at most 20 the largest family is `C(20,10) = 184756` subsets, and
   each union only touches two machine words.

| term | meaning |
|---|---|
| `coverLow`, `coverHigh` | solitaires covered by one location |
| `radiusSquared` | `R * R` for the inclusive distance test |

## Code

```cpp
      if (dx * dx + dy * dy <= radiusSquared) {
        if (j < 64) {
          coverLow[i] |= 1ULL << j;
        } else {
          coverHigh[i] |= 1ULL << (j - 64);
        }
      }
```

```cpp
    while (low != 0) {
      const int index = __builtin_ctzll(low);
      low &= low - 1;
      total += solitairePeople[index];
    }
```

```cpp
    const unsigned int lowest = combination & (~combination + 1u);
    const unsigned int next = combination + lowest;
    combination = (((next ^ combination) >> 2) / lowest) | next;
```

## Complexity

| phase | time | space |
|---|---|---|
| coverage masks | O(M * N) | O(M) words |
| subset enumeration | O(C(M,K) * (K + N/64)) | O(1) |

| measure | Big O |
|---|---|
| time | `C(M,K) * (K + N/64)` |
| space | `O(M + N)` |
