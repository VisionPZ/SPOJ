# GOODB - Good Predictions (SPOJ)

<https://www.spoj.com/problems/GOODB/>

## Problem

The Team predicts exactly N wrong submissions: W WA, T TLE and R RE, with W+T+R=N. Count the ordered sequences of results, modulo 10^9+7.

| item | bound |
|---|---|
| N | 1 to 300 |
| W, T, R | 0 to 100 each |

Sample:

```
3 2 1 0
```

Output:

```
3
```

## Idea

Every ordered sequence is a word of length N over three symbols with fixed counts, so the answer is the multinomial coefficient N!/(W!T!R!) modulo 10^9+7. With N at most 300 the factorials are tiny, and the division becomes a multiplication by the modular inverse via Fermat: `denominator^(p-2) mod p`.

## Why It Works

1. Choose the W positions holding WA, then the T positions holding TLE among the rest; the R remaining positions are RE: C(N,W)*C(N-W,T) = N!/(W!T!R!).
2. Every ordered sequence with those counts corresponds to exactly one such choice, and every choice produces exactly one sequence.
3. The modulus 10^9+7 is prime and every factorial involved is below it and non-zero, so Fermat's inverse is exact.
4. Each multiplication is reduced modulo p at once, so the 64-bit product never overflows.

| term | meaning |
|---|---|
| `total` | N, the number of wrong submissions |
| `first`, `second`, `third` | W, T, R |

## Code

```cpp
long long multinomial(int total, int first, int second, int third) {
  if (first < 0 || second < 0 || third < 0) {
    return 0;
  }
  if (first + second + third != total) {
    return 0;
  }
  const long long denominator =
      factorial(first) * factorial(second) % kMod * factorial(third) % kMod;
  return factorial(total) * modPower(denominator, kMod - 2) % kMod;
}
```

```cpp
long long modPower(long long base, long long exponent) {
  long long result = 1;
  base %= kMod;
  while (exponent > 0) {
    if ((exponent & 1) != 0) {
      result = result * base % kMod;
    }
    base = base * base % kMod;
    exponent >>= 1;
  }
  return result;
}
```

## Complexity

| phase | time | space |
|---|---|---|
| one case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(N) |
| space | O(1) |
