# UCV2013E - Greedy Walking (SPOJ)

<https://www.spoj.com/problems/UCV2013E/>

## Problem

An N-dimensional walker starts at (x1i ... xni) and must reach (x1f ... xnf). Each step is one unit in exactly one dimension, always in the positive direction. Count the distinct travels between the two points modulo 1000000007. Several test cases per file, ended by `N = 0`.

| item | bound |
|---|---|
| N | 1 to 50 |
| coordinates | 0 to 500 |
| total distance | up to 500 |
| terminator | `0` |

Sample:

```
2
2 1
5 5
4
0 0 0 0
1 2 3 4
0
```

Output:

```
35
12600
```

## Idea

A travel is a sequence of unit steps: exactly `dk = xkf - xki` steps along dimension k. Its length is `T = sum(dk)`, and the number of distinct sequences is the multinomial coefficient `T! / (d1! d2! ... dn!)`. Precompute factorials and inverse factorials modulo the prime 1000000007, then multiply `T!` by `inv(dk!)` for each dimension.

## Why It Works

1. Every travel uses each dimension k exactly `dk` times, because coordinates only increase and must end at the target.
2. Two travels differ exactly in the order of their steps, so counting travels is counting orderings of a multiset with `dk` copies of each symbol.
3. The multiset ordering count is `T! / (d1! ... dn!)`, a multinomial coefficient.
4. The modulus 1000000007 is prime and every `dk` and `T` is below it, so each factorial is invertible and the division becomes multiplication by an inverse factorial via Fermat's little theorem.

| term | meaning |
|---|---|
| `dk` | steps along dimension k |
| `T` | total steps |

## Code

```cpp
  factorial[0] = 1;
  for (int index = 1; index <= kMaxSteps; index++) {
    factorial[index] = factorial[index - 1] * index % kMod;
  }
```

```cpp
      int difference = target[index] - start[index];
      if (difference < 0) {
        blocked = true;
      } else {
        total += difference;
        answer = answer * inverseFactorial[difference] % kMod;
      }
```

```cpp
      std::printf("%lld\n", answer * factorial[total] % kMod);
```

## Complexity

| phase | time | space |
|---|---|---|
| precomputation | O(M) | O(M) |
| one test case | O(N) | O(1) |

| measure | Big O |
|---|---|
| time | O(M + N) per case |
| space | O(M) |

M = 25000 is the largest possible total distance (50 dimensions times 500 units).
