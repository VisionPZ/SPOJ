# TAP2015H - Hugo's homework (SPOJ)

<https://www.spoj.com/problems/TAP2015H/>

## Problem

For each integer N, form M by sorting N's digits in increasing order and replace N by N - M, counting one subtraction. Hugo stops as soon as N becomes 0. Print the number of subtractions for every N in the input, which lists test cases until EOF.

| item | bound |
|---|---|
| N | 1 to 1000000000 |
| test cases | until EOF |

Sample:

```
321
20
960687301
```

Output:

```
3
2
91
```

## Idea

Simulate the process directly. Count the ten possible digits of N in an array, rebuild M by appending each digit as many times as it occurs, subtract, and increment a counter. Repeat while N is positive.

## Why It Works

1. M is a permutation of N's digits, so it is the smallest number with exactly those digits.
2. Sorting by counting reconstructs that smallest permutation exactly: digits are emitted from 0 to 9, repeated by their frequency.
3. M is at most N, and M equals N only when the digits are already increasing, in which case N - M = 0; otherwise M < N. So the sequence strictly decreases and must reach 0.
4. The counter is incremented once per performed subtraction and the loop stops before subtracting 0 - 0, so it equals the number of subtractions Hugo performs.

| term | meaning |
|---|---|
| `digits` | frequency of each decimal digit |
| `m` | N's digits in increasing order |
| `steps` | subtractions performed so far |

## Code

```cpp
      int digits[10] = {0};
      long long x = n;
      while (x > 0) {
        digits[x % 10]++;
        x /= 10;
      }
```

```cpp
      for (int digit = 0; digit < 10; digit++) {
        for (int repeat = 0; repeat < digits[digit]; repeat++) {
          m = m * 10 + digit;
        }
      }
      n -= m;
      steps++;
```

```cpp
    std::printf("%d\n", steps);
```

## Complexity

| phase | time | space |
|---|---|---|
| one subtraction | O(10 + number of digits) | O(1) |
| one test case | O(S * 10) | O(1) |
| whole input | O(total digits + 10 * sum of S) | O(1) |

| measure | Big O |
|---|---|
| time | O(10 * S) per test case, S = subtractions until zero |
| space | O(1) |
