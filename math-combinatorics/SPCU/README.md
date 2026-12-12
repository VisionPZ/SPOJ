# SPCU (SPOJ)

<https://www.spoj.com/problems/SPCU/>

## Problem

N people stand in a line with distinct heights 1..N. A[i] is the number of people before position i whose height is greater than the height at position i. Given A, decide whether it comes from some arrangement. A valid A fixes the arrangement uniquely, so print YES when it is valid and NO otherwise.

| item | bound |
|---|---|
| cases T | up to 20 |
| N | up to 100000 |
| A[i] | 0 to N |

Sample:

```
2
2
0 1
2
1 1
```

Output:

```
YES
NO
```

## Idea

A is the inversion sequence of the arrangement: A[i] counts the inversions whose right endpoint is i. Inversion sequences are exactly the tuples with 0 ≤ A[i] ≤ i, and the map from arrangement to A is a bijection, so A is valid exactly when every A[i] ≤ i (which forces A[0] = 0), and in that case the arrangement is unique.

## Why It Works

1. Each inversion has one right endpoint, so A[i] = #{ j < i : height[j] > height[i] } lies in 0..i.
2. Conversely, with A[i] ≤ i, rebuild from right to left: at position i take the (A[i]+1)-th tallest remaining height.
3. At that step exactly the earlier positions are still unplaced, so the remaining heights above the chosen one are exactly the A[i] earlier taller people; the choice is forced at every position.
4. Every valid A therefore yields one arrangement and any arrangement with that A must be it: validity already implies uniqueness.

| term | meaning |
|---|---|
| `index` | 0-based position i |
| `tallerBefore` | A[i] |

## Code

```cpp
      if (tallerBefore > index) possible = false;
```

```cpp
    std::printf("%s\n", possible ? "YES" : "NO");
```

## Complexity

| phase | time | space |
|---|---|---|
| one test case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
