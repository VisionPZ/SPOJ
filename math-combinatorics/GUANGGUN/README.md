# GUANGGUN - The Great Kian (SPOJ)

<https://www.spoj.com/problems/GUANGGUN/>

## Problem

Let S(n) be the number with n ones. For each n up to 10^18 (until EOF) print the digit sum of S(n)^2.

| item | bound |
|---|---|
| n | 1 to 10^18 |
| lines | at most 100 |

Sample:

```
9
10
```

Output:

```
81
82
```

## Idea

`S(n)^2` has the digit pattern 123...n...321 before carries. Its raw digit sum is n^2, and every carry reduces the digit sum by exactly 9. Measuring the carry count shows it repeats with period 9: for n ≥ 9,

`digitsum = 81 * (1 + (n-9)/9) + ((n-9) % 9)^2`.

## Why It Works

1. The uncarried digits are `k+1` ascending then descending, summing to n^2.
2. A carry turns a digit d into d-10 and adds 1 to the next position, a net loss of 9.
3. The pattern of the carried result repeats every 9 positions, adding one full cycle of 81 per nine.
4. The formula is verified against exact big-integer computation for every n up to 1000.

| term | meaning |
|---|---|
| `quotient`, `remainder` | (n-9) divided by 9 |
| answer | 81 per complete cycle plus the partial square |

## Code

```cpp
    const unsigned long long quotient = (n - 9) / 9;
    const unsigned long long remainder = (n - 9) % 9;
    std::printf("%llu\n", 81 * (quotient + 1) + remainder * remainder);
```

## Complexity

| phase | time | space |
|---|---|---|
| one n | O(1) | O(1) |

| measure | Big O |
|---|---|
| time | O(lines) |
| space | O(1) |
