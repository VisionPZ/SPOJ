# NOSQ - No Squares Numbers (SPOJ)

<https://www.spoj.com/problems/NOSQ/>

## Problem

Count the integers in `[a, b]` that are square-free and whose decimal representation contains the digit `d`.

| item | bound |
|---|---|
| cases T | up to 20000 |
| a, b | 1 to 100000 |
| digit d | 0 to 9 |

Sample:

```
3
10 40 3
1 100 4
1 100000 7
```

Output:

```
10
9
26318
```

## Idea

Every query range ends at most at 100000, so precompute a prefix table `prefix[d][n]`: how many square-free numbers in `[1, n]` contain digit `d`. A number is square-free when no prime square divides it, marked by a sieve over multiples of `p*p`. Each query is then one subtraction.

## Why It Works

1. A number is not square-free exactly when some prime p has p² dividing it, so crossing out multiples of every prime square leaves precisely the square-free values.
2. The digit mask of a value is built once from its decimal digits, and the prefix table accumulates `squareFree[n] && mask has d` for each digit d.
3. `prefix[d][b] - prefix[d][a-1]` counts exactly the values in `[a, b]` satisfying both conditions, for every query independently.
4. The table is fixed before any input is read, so queries never interfere with each other.

| term | meaning |
|---|---|
| `squareFree[value]` | no prime square divides the value |
| `prefix[digit][value]` | qualifying numbers in `[1, value]` |

## Code

```cpp
  for (int base = 2; base * base <= limit; base++) {
    const int square = base * base;
    for (int multiple = square; multiple <= limit; multiple += square)
      squareFree[multiple] = false;
  }
```

```cpp
      prefix[digit][value] = prefix[digit][value - 1] +
                             ((squareFree[value] && ((mask >> digit) & 1)) ? 1 : 0);
```

```cpp
    std::printf("%d\n", prefix[digit][high] - prefix[digit][low - 1]);
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(limit log limit) | O(10 * limit) |
| one query | O(1) | O(1) |

With `limit = 100000`: about 4 MB of table and constant time per query.
