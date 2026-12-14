# C1LJUTNJ - Candy (SPOJ)

<https://www.spoj.com/problems/C1LJUTNJ/>

## Problem

M candies are shared among N children. Child i wants a_i candies; receiving x_i instead leaves it angry by (a_i - x_i)^2. Every candy must be handed out, and the wishes always exceed M, so the task is to minimize the total anger.

| item | bound |
|---|---|
| M | 1 to 2*10^9 |
| N | 1 to 100000 |
| wishes a_i | strictly less than 2*10^9, sum exceeds M |
| answer | fits a 64-bit unsigned integer |

Sample:

```
5 3
1
3
2
```

Output:

```
1
```

## Idea

Write d_i = a_i - x_i for the number of candies child i is deprived of. The deprivations are non-negative, bounded by d_i <= a_i, and their sum is fixed: D = sum(a_i) - M. Minimizing sum(d_i^2) under a fixed sum is a water-filling problem: squares are convex, so the marginal cost 2*d_i + 1 of one more deprived candy grows with d_i, and equalizing the deprivations is optimal until a child's wish caps it. Sort the wishes, cap the smallest ones one by one, and split the remaining deficit as evenly as possible over the rest.

## Why It Works

1. Any distribution corresponds to deprivations d_i in [0, a_i] with sum D, and total anger is sum(d_i^2), so the two problems are the same.
2. Moving one candy of deprivation from a child with d_i > d_j + 1 to a child with smaller d_j changes the cost by (d_j)^2 + (d_i-1)^2 - d_j^2 - d_i^2 < 0, so an optimum has all uncapped d_i within 1 of each other.
3. The smallest wish is the first to be capped: if the even level exceeds a_i, that child must take exactly a_i, and the argument repeats on the rest with D reduced by a_i.
4. Once cap * remaining > D, no cap binds, and the exact split is q = D / k with r = D % k children at q + 1.

| term | meaning |
|---|---|
| `deficit` | D = sum(wishes) - M |
| `left` | children still sharing the deficit |
| `level`, `extra` | floor and remainder of the even split |

## Code

```cpp
  std::sort(wishes.begin(), wishes.end());
  unsigned long long deficit = static_cast<unsigned long long>(total - candies);
```

```cpp
    if (cap * left <= deficit) {
      anger += cap * cap;
      deficit -= cap;
    } else {
      unsigned long long level = deficit / left;
      unsigned long long extra = deficit % left;
      anger += extra * (level + 1) * (level + 1) + (left - extra) * level * level;
      break;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| read and sum | O(N) | O(N) |
| sort | O(N log N) | O(N) |
| water filling | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N log N) |
| space | O(N) |
