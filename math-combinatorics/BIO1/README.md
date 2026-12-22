# BIO1 — Rooks (SPOJ)

<https://www.spoj.com/problems/BIO1/>

## Problem

Count the ways to mark K squares of an N×M board so no two marked squares share a row or a column, modulo 1,000,000,007.

Input is one line with three integers N, M and K. Output is the single count.

| Item | Bound |
|---|---|
| Board sides N, M | 1 to 1,000,000 |
| Rooks K | 1 to N×M (up to 10^12) |
| Modulus | 1,000,000,007, prime |
| Judge limit | 1 s, 1536 MB, 50,000 B source |

K can be larger than a board side, so the zero case matters as much as the size.

The sample input:

```
4 4 4
```

The sample output:

```
24
```

## Idea

Place K rooks by picking K rows, picking K columns, then pairing each chosen row with one chosen column. It is like crossing names off two lists and matching the survivors.

The count is C(N,K) · C(M,K) · K!: choose the rows, choose the columns, then arrange the K pairs in K! orders. One pass over K indices computes the falling products, and one modular power divides out K!.

Trying every set of K cells instead costs about (N·M choose K) checks, which explodes long before the board reaches a million.

The takeaway: a placement is a matching between a row set and a column set, so the answer is a product of three simple counts.

## Why It Works

1. Rooks in one row attack each other, so K rooks use K different rows.
2. The rows can be any K of N, giving C(N,K) choices.
3. The same argument gives C(M,K) choices of columns.
4. With rows and columns fixed, each placement is a one-to-one matching, and there are K! matchings.
5. The choices are independent, so the three counts multiply.
6. If K is larger than min(N,M), no K distinct rows or columns exist, and the answer is 0.
7. The modulus is prime and K is below it, so K! has an inverse, equal to (K!)^(modulus-2) by Fermat's little theorem.

| Term | Meaning |
|---|---|
| `numerator` | product of (N-i)(M-i), equals K! · C(N,K) · C(M,K) |
| `denominator` | K! |
| `powMod(denominator, modulus - 2)` | modular inverse of K! |
| `answer` | `numerator` times that inverse, modulo `modulus` |

The numerator is the whole count multiplied by K!, and the inverse removes that factor.

A script trace of three boards:

| Board | C(N,K) · C(M,K) · K! | numerator | denominator | answer |
|---|---|---|---|---|
| N=4 M=4 K=4 | 1 · 1 · 24 | 576 | 24 | 24 |
| N=4 M=5 K=2 | 6 · 10 · 2 | 240 | 2 | 120 |
| N=6 M=6 K=3 | 20 · 20 · 6 | 14400 | 6 | 2400 |

The first row reproduces the sample answer 24.

## Code

**Input.** Read all of stdin once, then scan integers by hand.

```cpp
  char readBlock[1 << 16];
  size_t blockBytes;
  while ((blockBytes = std::fread(readBlock, 1, sizeof readBlock, stdin)) > 0) {
    inputData.append(readBlock, blockBytes);
  }
```

The whole stream lands in one string in 64 KiB blocks, so the cost is a few reads regardless of size.

**Scanner.** Walk the buffer by index and skip anything that is not a digit.

```cpp
long long nextInt(const std::string& data, size_t& position) {
  while (position < data.size() && (data[position] < '0' || data[position] > '9')) {
    ++position;
  }
  long long number = 0;
  while (position < data.size() && data[position] >= '0' && data[position] <= '9') {
    number = number * 10 + (data[position] - firstDigitValue);
    ++position;
  }
  return number;
}
```

Spaces, tabs, CRLF and blank lines all parse, and no token is allocated.

**The three values.**

```cpp
  size_t scanPos = 0;
  long long rows = nextInt(inputData, scanPos);
  long long columns = nextInt(inputData, scanPos);
  long long rookCount = nextInt(inputData, scanPos);
```

`rookCount` is a 64-bit `long long`, since K can reach 10^12.

**Modular power.** Square-and-multiply, used once for the inverse.

```cpp
long long powMod(long long base, long long exponent) {
  long long result = 1;
  long long current = base % modulus;
  long long remaining = exponent;
  while (remaining > 0) {
    if (remaining & 1) {
      result = result * current % modulus;
    }
    current = current * current % modulus;
    remaining >>= 1;
  }
  return result;
}
```

Each product stays below 10^18, inside the 64-bit range. The loop runs about 30 times.

**Zero guard.** More rooks than the smaller side can never fit.

```cpp
  long long smallerSide = rows < columns ? rows : columns;
  if (rookCount > smallerSide) {
    std::fputs("0\n", stdout);
    return 0;
  }
```

This branch also bounds the loops below, because K is then at most 10^6.

**Falling products.** The numerator multiplies one row factor and one column factor per rook.

```cpp
  long long numerator = 1;
  for (long long index = 0; index < rookCount; ++index) {
    numerator = numerator * (rows - index) % modulus;
    numerator = numerator * (columns - index) % modulus;
  }
```

**Divide and print.** Multiply by the inverse of K! and write one line.

```cpp
  long long denominator = 1;
  for (long long factor = 1; factor <= rookCount; ++factor) {
    denominator = denominator * factor % modulus;
  }
  long long answer = numerator * powMod(denominator, modulus - 2) % modulus;
  std::printf("%lld\n", answer);
```

The output is a single number, so one write is enough.

## Complexity

| Phase | Time | Space |
|---|---|---|
| Read input | O(input bytes) | O(input bytes) |
| Zero guard | O(1) | O(1) |
| Numerator product | O(K) | O(1) |
| Denominator product | O(K) | O(1) |
| Modular inverse | O(log modulus) | O(1) |
| Output | O(1) | O(1) |

Every phase is linear or better, and only the input buffer grows.

| Measure | Big O |
|---|---|
| Time | O(K + log modulus) |
| Space | O(input bytes) |

Enumerating all placements instead costs about (N·M choose K) checks, so the closed form is the only hope at these bounds.
