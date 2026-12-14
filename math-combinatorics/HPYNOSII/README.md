# HPYNOSII - Happy Numbers II (SPOJ)

<https://www.spoj.com/problems/HPYNOSII/>

## Problem

T numbers are given. For each one, break it (sum of squared digits) repeatedly and print how many breaks it takes to reach 1, or -1 when the sequence never reaches 1.

| item | bound |
|---|---|
| cases T | up to 1080000 |
| N | 2 to 2147483647 |
| judge limit | 1 s, 1536 MB, 50000 B source |

Sample:

```
2
19
204
```

Output:

```
4
-1
```

## Idea

A break of any legal N lands in 0..999: ten digits of 9 give at most 810, and the bound 2147483647 gives at most 730. So the step count for every value in 0..999 is precomputed once with cycle detection, and each query costs one break plus a table lookup.

## Why It Works

1. After the first break the value is at most 810, so the whole tail of every sequence lives in the precomputed range.
2. The precomputation walks each unknown chain, assigns counts backwards from a known value, and marks a whole chain -1 when it closes a cycle, since a cycle can never reach 1.
3. A query is therefore `1 + steps[break(N)]`, or -1 when that entry is -1, and the count includes the break that produces 1.
4. Reading all input into one buffer and formatting output into one buffer keeps the 1.08 million cases inside the 1 s limit.

| term | meaning |
|---|---|
| `steps[x]` | breaks from x to 1, -1 if x is unhappy |
| `sum` | digit-square sum of the queried N |

## Code

```cpp
    int sum = 0;
    for (int rest = value; rest > 0; rest /= 10) {
      const int digit = rest % 10;
      sum += digit * digit;
    }
    writeInt(steps[sum] >= 0 ? steps[sum] + 1 : -1);
```

```cpp
    if (steps[current] == -2 || steps[current] < 0) {
      for (int index = 0; index < length; ++index) {
        steps[path[index]] = -1;
      }
    } else {
      int base = steps[current];
      for (int index = length - 1; index >= 0; --index) {
        steps[path[index]] = ++base;
      }
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| precompute | O(1000 chains) | O(1000) |
| per query | O(digits) | O(1) |

| measure | Big O |
|---|---|
| time | O(T log N) |
| space | O(1) beyond the fixed I/O buffers |
