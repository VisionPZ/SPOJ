# LUCIFER - Lucifer Number (SPOJ)

<https://www.spoj.com/problems/LUCIFER/>

## Problem

Count the numbers in [a, b] whose digit difference is prime: the sum of digits at even locations (from the right, the units digit is location 1) minus the sum at odd locations. t test cases, a and b between 0 and 10^9.

| item | bound |
|---|---|
| t | below 100 |
| a, b | 0 to 10^9 |
| digit difference | -90 to 90 |

Sample:

```
5
200 250
150 200
100 150
50 100
0 50
```

Output:

```
2
16
3
18
6
```

## Idea

Digit DP over the decimal representation of the bound. The state is the position, the running difference, whether the prefix is tight against the bound, and whether a nonzero digit has appeared yet. `countUpTo(b) - countUpTo(a - 1)` answers each query.

## Why It Works

1. Every number is processed left to right, and its digit at index i of a length-L string sits at location L - i from the right, so the sign of its contribution is fixed by parity alone.
2. Leading zeros do not count because a digit contributes only after the first nonzero digit has been placed; zeros after it count normally.
3. The tight flag restricts the next digit to the bound's digit or less, which enumerates exactly the numbers from 0 to the bound.
4. A difference is prime only when the shifted table entry is set, so summing the final states over prime differences gives the count.

| term | meaning |
|---|---|
| `difference` | even-location digit sum minus odd-location digit sum, offset by 100 |
| `tight` | the prefix equals the bound's prefix |
| `started` | a nonzero digit has been placed |
| `primeDifference` | prime test for the offset difference |

## Code

The per-position sign and the transition:

```cpp
    int sign = ((length - index) % 2 == 0) ? 1 : -1;
```

```cpp
            int nextTight = tight && digit == bound;
            int nextStarted = started || digit != 0;
            int nextDifference = difference;
            if (started || digit != 0) nextDifference += sign * digit;
            next[nextStarted][nextTight][nextDifference] += ways;
```

## Complexity

| phase | time | space |
|---|---|---|
| one bound | O(digits * differences * 10) | O(differences) |
| one query | two bounds | O(1) extra |

| measure | Big O |
|---|---|
| time | O(t * 10 * 201 * 10) |
| space | O(201) |
