# MBINGO - Bingo (SPOJ)

<https://www.spoj.com/problems/MBINGO/>

## Problem

Balls numbered 0 to N are in a bag; a subset of B balls remains (2 <= B <= N+1). Two balls are drawn with replacement and their absolute difference is called. Decide for each case whether every number 0..N can still be called. Input ends with `0 0`.

| item | bound |
|---|---|
| N | 1 to 90 |
| B | 2 to N+1 |
| ball values | 0 to N, distinct |
| source limit | 50000 bytes |

Sample:

```
6 7
2 1 3 4 0 6 5
5 4
5 3 0 1
5 3
1 5 0
0 0
```

Output:

```
Y
Y
N
```

## Idea

A number d can be called exactly when two remaining balls differ by d; drawing the same ball twice always yields 0. So mark 0, mark `|bi - bj|` for every pair, and answer `Y` only if all of 0..N are marked.

## Why It Works

1. Both draws return the ball to the bag, so the two draws may use the same ball and 0 is always callable.
2. Any other called number is the absolute difference of two distinct balls, and every pair of balls is a legal pair of draws.
3. Therefore the callable set is exactly `{0} union {|bi - bj|}` over the remaining balls.
4. N <= 90, so a 91-slot boolean array holds the whole callable set and the answer is a full scan of it.

| term | meaning |
|---|---|
| `n` | largest callable number required |
| `b` | number of balls left in the bag |
| `reachable[d]` | difference d can be called |

## Code

```cpp
        for (int first = 0; first < b; ++first) {
            for (int second = first + 1; second < b; ++second) {
                int difference = values[first] - values[second];
                if (difference < 0) {
                    difference = -difference;
                }
                if (difference <= n) {
                    reachable[difference] = true;
                }
            }
        }
```

```cpp
        bool complete = true;
        for (int value = 0; value <= n; ++value) {
            if (!reachable[value]) {
                complete = false;
                break;
            }
        }
        std::printf("%c\n", complete ? 'Y' : 'N');
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(B^2) | O(N) |
| whole input | O(cases * B^2) | O(1) |

| measure | Big O |
|---|---|
| time | quadratic in the balls per case, at most 91 |
| space | constant, 91 booleans and 91 integers |
