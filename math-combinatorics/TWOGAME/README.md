# TWOGAME - Two Game (SPOJ)

<https://www.spoj.com/problems/TWOGAME/>

## Problem

Alice starts at the pair (1, 1) and repeatedly either duplicates one number or subtracts the smaller number from the larger one. Given T pairs (A, B), decide for each whether it is reachable.

| item | bound |
|---|---|
| cases T | up to 500 |
| A, B | up to 10^18 |

Sample:

```
3
6 2
5 1
3 3
```

Output:

```
Y
Y
N
```

## Idea

A pair is reachable exactly when `gcd(A, B)` is a power of two. The gcd can only stay the same or double along the game, and any coprime pair can be reduced back to (1, 1) by the reverse of the moves.

## Why It Works

1. Subtracting the smaller number from the larger one leaves the gcd unchanged.
2. Duplicating one number either keeps the gcd or doubles it, so from gcd 1 every reachable pair has a gcd of the form 2^k.
3. Conversely, if gcd(A, B) = 2^k, then A/2^k and B/2^k are coprime, and the reverse moves (halve an even number, or add the smaller to the larger when both are odd) are exactly the steps of the binary gcd algorithm, which ends at (1, 1). Reversing that path builds the pair from (1, 1), and k duplications restore the factor 2^k.
4. A positive integer g is a power of two exactly when `g & (g - 1)` is zero.

## Code

```cpp
  while (second != 0) {
    unsigned long long remainder = first % second;
    first = second;
    second = remainder;
  }
  return first;
```

```cpp
    unsigned long long divisor = commonDivisor(first, second);
    std::printf("%c\n", (divisor & (divisor - 1)) == 0 ? 'Y' : 'N');
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(log min(A, B)) | O(1) |
| whole input | O(T log 10^18) | O(1) |
