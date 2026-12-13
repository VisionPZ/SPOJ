# ANARC09C — Prime Space (SPOJ)

<https://www.spoj.com/problems/ANARC09C/>

## Problem

Each test case gives two positive integers `A B` with `A, B < 1000000` and `A*B > 1`, until `0 0`. For each pair print `k. X:D`: `X` is the smallest number of axes (distinct primes) a space needs to hold both numbers, and `D` is the Manhattan distance between the two exponent vectors in that space.

| item | bound |
|---|---|
| A, B | below 1,000,000 |
| judge limit | 32.12 s, 1536 MB, 50000 B source |

Sample:

```
168 882
770 792
0 0
```

Output:

```
1. 3:4
2. 5:6
```

## Idea

Factor both numbers into prime powers. A space that holds a number must have an axis for every prime dividing it, so the minimal space is exactly the union of the primes of `A` and `B`, and its ordinal `X` is the size of that union. On each axis the distance is the absolute difference of the two exponents, taking exponent 0 when a prime divides only one of the numbers. `D` is the sum over the union.

## Why It Works

1. Prime factorization is unique, so a number's coordinates in a space are fixed once the axes are chosen.
2. A number can be plotted only if every prime dividing it is an axis, so the smallest valid set is the union of both factor sets and `X` is its size.
3. Grid distance is the sum of per-axis travel, and a missing axis means exponent 0, so `D = sum |eA(p) - eB(p)|` over the union.
4. A smallest-prime-factor sieve factors each value in `O(log v)`, and merging the two sorted factor lists visits each union prime once.

## Code

```cpp
    while (value > 1) {
        const int prime = smallest[value];
        int exponent = 0;
        while (value % prime == 0) {
            value /= prime;
            ++exponent;
        }
        factors.push_back(std::make_pair(prime, exponent));
    }
```

```cpp
        if (j == right.size() || (i < left.size() && left[i].first < right[j].first)) {
            distance += left[i].second;
            ++i;
        } else if (i == left.size() || right[j].first < left[i].first) {
            distance += right[j].second;
            ++j;
        } else {
            const int difference = left[i].second - right[j].second;
            distance += difference < 0 ? -difference : difference;
```

## Complexity

With `n = 1000000` and `T` test cases:

| phase | time | space |
|---|---|---|
| sieve | O(n log log n) | O(n) |
| one test case | O(log A + log B) | O(log A + log B) |
| whole input | O(n log log n + T log n) | O(n) |
