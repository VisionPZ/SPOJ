# TIPTOP - Tip Top Game (SPOJ)

<https://www.spoj.com/problems/TIPTOP/>

## Problem

Alim and Sufian list every divisor of N and take turns removing one divisor each; whoever removes the last divisor wins, and Alim moves first. For each of T cases decide whether Alim wins.

| item | bound |
|---|---|
| cases T | up to 10^5 |
| N | 1 to 10^18 |

Sample input:

```
2
4
5
```

Sample output:

```
Case 1: Yes
Case 2: No
```

## Idea

A game always removes all d(N) divisors, so the winner is fixed by the parity of the divisor count. d(N) is odd exactly when N is a perfect square, so Alim wins iff N is a perfect square. The test is an exact integer binary search for the floor square root.

## Why It Works

1. Every divisor of N is removable exactly once, so each game lasts exactly d(N) moves and the player making move d(N) takes the last divisor and wins.
2. Divisors pair as (d, N/d); the pairing has a fixed point exactly when d = N/d, that is N = d^2. Hence d(N) is odd iff N is a perfect square.
3. An odd move count gives the last move to the first player Alim; an even count gives it to Sufian.
4. `integerSqrt` searches [0, 2·10^9] with 128-bit products, so no rounding near a square can misclassify N.

| term | meaning |
|---|---|
| `d(N)` | number of divisors of N |
| `root` | floor square root of N |

## Code

Binary search for the floor square root:

```cpp
  while (low + 1 < high) {
    unsigned long long middle = low + (high - low) / 2;
    if (static_cast<unsigned __int128>(middle) * middle <= value) {
      low = middle;
    } else {
      high = middle;
    }
  }
```

Exact square test and output:

```cpp
    bool square = static_cast<unsigned __int128>(root) * root == number;
    std::printf("Case %d: %s\n", index, square ? "Yes" : "No");
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log N) | O(1) |
| all cases | O(T log N) | O(1) |

| measure | Big O |
|---|---|
| time | 31 binary-search steps per case |
| space | O(1) |
