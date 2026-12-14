# FACT1 - Integer Factorization (SPOJ)

<https://www.spoj.com/problems/FACT1/>

## Problem

Each input line holds one integer; the input ends with a line containing 0. For every integer print its prime factorization as `p^e` terms in increasing prime order, separated by single spaces.

| item | bound |
|---|---|
| value | up to 20 digits (needs `unsigned __int128`) |
| test cases | about 10 |
| time limit | 3.065 s |
| source limit | 50000 B |

Sample input:

```
3111989
13091989
2432902008176640000
77145199750673
0
```

Sample output:

```
317^1 9817^1
17^2 89^1 509^1
2^18 3^8 5^4 7^2 11^1 13^1 17^1 19^1
328439^1 234884407^1
```

## Idea

Values are parsed from decimal tokens into `unsigned __int128`. Primality is decided with a deterministic Miller-Rabin test using the twelve bases 2 through 37, exact below 3.3e24. A composite is split with Brent's variant of Pollard's rho, whose inner loop uses Montgomery multiplication on 64-bit limbs, and the halves are factored recursively. The prime factors are sorted and equal runs are printed as one `p^e` term.

## Why It Works

1. Trial division by the twelve witness primes returns immediately for small factors; otherwise the strong probable prime test with those bases has no composite 128-bit pseudoprime below 3.3e24.
2. Pollard's rho iterates a quadratic map modulo the composite; a collision modulo an unknown prime factor makes the gcd of the difference with the number a proper divisor.
3. Montgomery arithmetic keeps the hot loop free of 128-bit division: `gcd` of a Montgomery residue with the modulus equals `gcd` of the value itself because the Montgomery base is coprime to the odd modulus.
4. Every split reduces the value, so the recursion terminates with exactly the multiset of prime factors, which sorting groups into `p^e` runs.

| term | meaning |
|---|---|
| `multiplyMod` | shift-and-add product modulo the value |
| `witnesses` | Miller-Rabin bases |
| `negInverse` | `-m^-1 mod 2^64` for Montgomery reduction |
| `divisor` | proper factor returned by Pollard's rho |

## Code

```cpp
static Whole montgomeryStep(Whole current, Whole constant, Whole modulus,
                            unsigned long long negInverse) {
  Whole squared = montgomeryMultiply(current, current, modulus, negInverse);
  squared += constant;
  if (squared >= modulus) squared -= modulus;
  return squared;
}
```

```cpp
      if (index > 0) std::putchar(' ');
      printNumber(factors[index]);
      std::putchar('^');
      printNumber(static_cast<Whole>(end - index));
      index = end;
```

## Complexity

| phase | time | space |
|---|---|---|
| Miller-Rabin | O(log^3 n) per witness round | O(1) |
| Pollard's rho | expected O(n^(1/4)) modular steps | O(1) |
| sorting | O(k log k) for k prime factors | O(k) |
