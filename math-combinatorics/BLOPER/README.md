# BLOPER - Operators (SPOJ)

<https://www.spoj.com/problems/BLOPER/>

## Problem

Write the numbers 1 to N in order, put one sign (`+` or `-`) between each neighbor pair, and make the whole expression equal S. Print any valid expression, or `Impossible` when none exists.

Input is one line with N and S. Output is one line: the expression, or the word `Impossible`.

| item | bound |
|---|---|
| N | 1 to 500 |
| S | -125250 to 125250 |
| time limit | 0.1 s |

Statement sample:

```
9 5
```

One accepted answer is:

```
1-2+3-4+5-6+7-8+9
```

## Idea

The first number never gets a sign, so only 2 to N can flip between `+` and `-`. The problem is really a subset choice: the numbers that get `+` must add up to one fixed target.

Write T for the sum 1 + 2 + ... + N and R for the sum of the `+` numbers among 2..N. The expression is 1 + R - ((T - 1) - R), so it equals S exactly when R = (S + T - 2) / 2. If that value is not a whole number in [0, T - 1], the answer is `Impossible`. Otherwise we pick any subset of {2..N} summing to R and print `+` for its members.

The subset sums live in a bitset per number: bit v of row i says "the numbers 2..i can sum to v". Adding number i is one shift and one OR. A final walk from N down to 2 rebuilds the chosen subset.

## Why It Works

1. The expression equals 1 + R - (T - 1 - R) = 2R + 2 - T, so it hits S only when R = (S + T - 2) / 2.
2. R must be a whole number from 0 to T - 1; anything else prints `Impossible`.
3. Each row is the previous row OR-ed with itself shifted left by i: a sum v is new exactly when v - i was reachable before.
4. While walking down, if the remaining target is reachable without i, i gets `-`; otherwise i must be in the subset, so it gets `+` and leaves the target.
5. The walk keeps the invariant "remaining is reachable from 2..i-1", so it never gets stuck once the target is reachable.

| term | meaning |
|---|---|
| `totalSum` | T, the sum 1 + 2 + ... + N |
| `plusTarget` | R, the sum the `+` numbers among 2..N must reach |
| `reachable` | bitset rows, one per prefix 2..i |

Worked example, N = 9 and S = 5: T = 45 and R = 24. The walk marks 7, 6, 5, 4 and 2 as `+`, so the line is `1+2-3+4+5+6+7-8-9`, whose value is 1 + 24 - 20 = 5.

## Code

Target computation, with the parity and range guard before any table work:

```cpp
  const long long totalSum = 1LL * numberLimit * (numberLimit + 1) / 2;
  const long long plusTarget = (wantedSum + totalSum - 2) / 2;
```

Bitset recurrence, one shift and OR per number, each over T / 64 words:

```cpp
  for (int value = 2; value <= numberLimit; ++value) {
    reachable[value] = reachable[value - 1] | (reachable[value - 1] << value);
  }
```

Reconstruction, preferring `-` whenever the target stays reachable:

```cpp
    if (remaining >= 0 &&
        reachable[value - 1].test(static_cast<std::size_t>(remaining))) {
      hasPlusSign[value] = 0;
    } else {
      hasPlusSign[value] = 1;
      remaining -= value;
    }
```

## Complexity

| phase | time | space |
|---|---|---|
| checks | O(1) | O(1) |
| bitset table | O(N * T / 64) word operations | O(N * T / 64) words |
| reconstruction | O(N) | O(N) |
| printing | O(N log N) digits | O(N) |

| measure | Big O |
|---|---|
| time | O(N * T / 64) |
| space | O(N * T / 64) words |

Trying all 2^(N-1) sign strings is hopeless at N = 500; the bitset table settles the same question in about a million word operations.
