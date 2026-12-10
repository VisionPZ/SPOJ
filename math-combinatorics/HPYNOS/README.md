# HPYNOS — Happy Numbers I (SPOJ)

<https://www.spoj.com/problems/HPYNOS/>

## Problem

Repeat the digit-square sum of N until it reaches 1 or repeats. Print the number of repetitions needed to reach 1, or -1 if it never will.

| item | bound |
|---|---|
| N | 2 to 2147483647 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
19
204
```

Output:

```
4
-1
```

## Idea

Break the number (sum of squared digits) and remember every value seen in a set. Stop at 1 and print the count, or at a repeated value and print -1.

## Why It Works

1. The break function is deterministic, so a repeated value means the sequence is periodic forever and never reaches 1.
2. Every value after the first break is at most 810 (10 digits of 9), so the set stays tiny and the loop is short.
3. Counting each break including the one that produces 1 matches the sample.

| term | meaning |
|---|---|
| `seen` | values already visited |
| `steps` | number of breaks performed |

## Code

```cpp
    while (value != 1 && !seen.count(value)) {
      seen.insert(value);
      long long next = 0;
      while (value) {
        const long long digit = value % 10;
        next += digit * digit;
        value /= 10;
      }
      value = next;
      steps++;
    }
    std::printf("%lld\n", value == 1 ? steps : -1);
```

## Complexity

| phase | time | space |
|---|---|---|
| one number | O(digits times steps) | O(steps) |

| measure | Big O |
|---|---|
| time | O(log N) per break, a few hundred breaks at most |
| space | O(1) in practice |
