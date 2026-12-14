# COINTOSS - Coin Tosses (SPOJ)

<https://www.spoj.com/problems/COINTOSS/>

## Problem

Toss an unbiased coin until N consecutive heads appear. M heads are already in hand. Give the expected number of tosses, to exactly 2 decimals.

| item | bound |
|---|---|
| cases T | up to 100 |
| N | 1 to 1000 |
| M | 0 to N |

Sample:

```
4
2 0
2 1
3 3
3 2
```

Output:

```
6.00
4.00
0.00
8.00
```

## Idea

Let `E[k]` be the expected remaining tosses with k consecutive heads. `E[N] = 0` and `E[k] = 1 + (E[k+1] + E[0]) / 2`. Solving gives `E[k] = 2^(N+1) - 2^(k+1)`, so the answer is `2^(N+1) - 2^(M+1)`.

## Why It Works

1. From state k, one toss either reaches k+1 or falls back to 0, giving `E[k] = 1 + (E[k+1] + E[0]) / 2`.
2. Substituting `E[k] = 2^(N+1) - 2^(k+1)` satisfies the recurrence and `E[N] = 0`, and the system has a unique solution.
3. The answer is therefore an exact integer, and only its decimal digits need big-number arithmetic before the fixed `.00` suffix.

| term | meaning |
|---|---|
| `E[k]` | expected remaining tosses with k heads already |
| `M` | heads already tossed |

## Code

```cpp
void raiseTwo(Big& value, int exponent) {
  setOne(value);
  for (int step = 0; step < exponent; step++) doubleBig(value);
}
```

```cpp
    raiseTwo(total, n + 1);
    raiseTwo(done, m + 1);
    subtractBig(total, done);
    printBig(total);
```

```cpp
void subtractBig(Big& value, const Big& other) {
  long long borrow = 0;
  for (int index = 0; index < value.length; index++) {
    long long current = static_cast<long long>(value.limb[index]) - borrow;
    if (index < other.length) current -= other.limb[index];
    if (current < 0) {
      current += BASE;
      borrow = 1;
    } else {
      borrow = 0;
    }
    value.limb[index] = static_cast<int>(current);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) limb operations | O(1), 40 limbs |

| measure | Big O |
|---|---|
| time | linear in N per case |
| space | O(1) |
