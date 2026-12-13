# PCPC12J - The Luckiest Divisor (SPOJ)

<https://www.spoj.com/problems/PCPC12J/>

## Problem

Given a list of n numbers (n up to 10000, each at most 100), each distinct value D has frequency f. D is lucky when D divides f. Among lucky divisors pick the one with the largest f, breaking ties by the smallest D; print -1 when none is lucky.

| item | bound |
|---|---|
| cases t | up to 100 |
| n per case | up to 10000 |
| values | 1 to 100 |

Sample:

```
2
5
2 2 3 3 3
7
2 2 2 2 3 3 3
```

Output:

```
3
2
```

## Idea

Count how often each value 1..100 appears, then scan the values in increasing order and keep a value only when its count is a multiple of the value and strictly larger than the best count so far. Because the scan is increasing, a later value with an equal count never replaces the smaller one already kept.

## Why It Works

1. D is lucky exactly when its frequency f satisfies f mod D = 0, so the 101-entry frequency array holds all the information.
2. Scanning D upward and accepting only strictly larger f keeps the smallest D for the maximum f.
3. Absent values have f = 0 and are skipped, matching the requirement f > 0.
4. If no value passes the divisibility test, the answer stays -1.

| term | meaning |
|---|---|
| `frequency[value]` | f, how many times value appears |
| `bestFrequency` | largest lucky f found so far |

## Code

```cpp
    int frequency[101] = {0};
    for (int index = 0; index < elementCount; index++) {
      int value;
      if (std::scanf("%d", &value) != 1) return 0;
      frequency[value]++;
    }
```

```cpp
      if (count > 0 && count % divisor == 0 && count > bestFrequency) {
        bestFrequency = count;
        bestValue = divisor;
      }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(n + 100) | O(100) |

| measure | Big O |
|---|---|
| time | linear in the input |
| space | O(1) |
