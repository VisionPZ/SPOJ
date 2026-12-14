# ADV04L - Miles to kilometers (SPOJ)

<https://www.spoj.com/problems/ADV04L/>

## Problem

Convert miles to kilometers with the Fibonacci trick: write m as a sum of distinct Fibonacci numbers using the largest ones possible, replace every term by the next Fibonacci number, and sum. t cases, m up to 10^15.

Sample input:

```
4
1
7
40
128
```

Sample output:

```
2
11
65
207
```

## Idea

The greedy decomposition into distinct Fibonacci numbers is the Zeckendorf representation, which is unique. Precompute Fibonacci numbers F1 = 1, F2 = 2, F3 = 3, ... up to beyond 10^15, then for each m scan from the largest term down: if F[i] fits, subtract it and add F[i+1] to the answer.

## Why It Works

1. Zeckendorf's theorem: every positive integer is a unique sum of non-consecutive Fibonacci numbers, and taking the largest term repeatedly produces exactly that sum.
2. Each term F[i] of the decomposition contributes F[i+1], so summing as the greedy scan subtracts terms gives the required next-Fibonacci total.
3. The largest m is 10^15 < F[74], so the answer stays below F[75] and fits comfortably in signed 64-bit arithmetic.

Precompute the table once:

```cpp
  fibonacci[0] = 1;
  fibonacci[1] = 2;
  for (int index = 2; index <= tableSize; index++) {
    fibonacci[index] = fibonacci[index - 1] + fibonacci[index - 2];
  }
```

Greedy conversion of one m:

```cpp
    for (int index = tableSize; index >= 0 && miles > 0; index--) {
      if (fibonacci[index] <= miles) {
        miles -= fibonacci[index];
        kilometers += fibonacci[index + 1];
      }
    }
```

Every read is checked:

```cpp
    if (std::scanf("%lld", &miles) != 1) return 0;
```

## Code

The full program is `solution.cpp`: build the 91-entry table, then for each case run the greedy loop and print `kilometers`.

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(91) | O(91) |
| one case | O(91) | O(1) |
| all cases | O(t * 91) | O(91) |
