# EGYPIZZA - Pizza (SPOJ)

<https://www.spoj.com/problems/EGYPIZZA/>

## Problem

Friends each want exactly `1/4`, `1/2` or `3/4` of a pizza, and Abotrika eats one whole pizza. Find the minimum number of pizzas to order so every request fits in slices.

Input: `N`, then `N` lines with a fraction.

| item | bound |
|---|---|
| friends `N` | 0 to 10000 |
| time limit | 0.204 s |
| memory limit | 1536 MB |

Sample:

```
3
1/2
3/4
3/4
```

Output:

```
4
```

## Idea

Count everything in quarter slices: a pizza holds 4. A `3/4` slice leaves one free quarter, a lone `1/2` leaves two, and the rest are quarters packed four at a time.

That is a greedy count, O(N). Trying every arrangement of slices would be exponential.

## Why It Works

1. Two `3/4` slices cannot share a pizza, so each starts its own.
2. A `1/4` fits free in a `3/4` pizza, so pairing them never costs extra.
3. Halves pair two per pizza; an odd half leaves two quarters free.
4. Remaining quarters need `ceil(count/4)` pizzas.
5. Add one pizza for Abotrika.

| term | meaning |
|---|---|
| `threeQuarterCount` | friends wanting 3/4 |
| `halfCount` | friends wanting 1/2 |
| `quarterCount` | friends wanting 1/4 |
| `freeQuarters` | unused quarter slices in opened pizzas |

Example `1/2, 3/4, 3/4`: two pizzas for the `3/4` slices, one for the half, one for Abotrika: 4.

## Code

Starting pizzas from the `3/4` slices and pairing quarters into their free space:

```cpp
  int pizzas = threeQuarterCount;
  int paired = quarterCount < threeQuarterCount ? quarterCount : threeQuarterCount;
```

Halves: two per pizza, and an odd half frees two quarters:

```cpp
  pizzas += halfCount / 2;
  if (halfCount % 2 != 0) {
    pizzas++;
    freeQuarters += 2;
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| counting | O(N) | O(1) |
| packing | O(1) | O(1) |

Big O: time O(N), space O(1).
