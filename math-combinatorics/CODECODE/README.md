# CODECODE - Coders (SPOJ)

<https://www.spoj.com/problems/CODECODE/>

## Problem

x% of the IUT students are coders and the rest are not. A coder student meets a random IUTian; he identifies a coder correctly with probability y% and a non-coder correctly with probability y%. Print the probability that he thinks the person he met is a coder, as a percentage rounded to two decimals followed by `%`.

| item | bound |
|---|---|
| cases t | 1 to 9999 |
| x, y | 0 to 100 |

Sample:

```
2
5 90
12 25
```

Output:

```
14.00%
69.00%
```

## Idea

Condition on the type of the person met. The student answers "coder" after meeting a coder with probability `(x/100)(y/100)`, and after meeting a non-coder with probability `((100-x)/100)((100-y)/100)`. Their sum is `W/10000` with the integer `W = x*y + (100-x)*(100-y)`, so the percentage is exactly `W/100` and always has two decimal digits. Printing `W/100` and `W%100` avoids any floating point rounding.

## Why It Works

1. The two types of person met are disjoint and cover the whole population, so the answer is the sum of the two branch probabilities.
2. In the coder branch the student says "coder" with probability `y/100`; in the non-coder branch he also says "coder" with probability `(100-y)/100`, because that is exactly his mistake rate.
3. `W` is an integer at most 10000, so `W/100` percent has exactly two decimals: `weight / 100` is the integer part and `weight % 100` the two decimal digits, with no rounding needed.
4. The sample checks: `(5*90 + 95*10)/10000 = 0.14` and `(12*25 + 88*75)/10000 = 0.69`.

| term | meaning |
|---|---|
| `weight` | numerator `W` over 10000 |
| `coderPercent` | x |
| `accuracyPercent` | y |

## Code

```cpp
    int weight = coderPercent * accuracyPercent +
                 (100 - coderPercent) * (100 - accuracyPercent);
```

```cpp
    std::printf("%d.%02d%%\n", weight / 100, weight % 100);
```

```cpp
    if (std::scanf("%d %d", &coderPercent, &accuracyPercent) != 2) return 0;
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(1) | O(1) |
| whole input | O(t) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the number of cases |
| space | O(1) |
