# MB1 — PP numbers (SPOJ)

<https://www.spoj.com/problems/MB1/>

## Problem

A PP number is a number that is prime and a decimal palindrome at once. For each
query `n`, take the `n`-th PP number in ascending order, let `m` be the product of
its non-zero digits, and print the PP number together with the `m`-th prime.

Input: `Z`, then `Z` lines of `n`. Output: per line, the `n`-th PP number and the
`m`-th prime.

| item | bound |
|---|---|
| test cases `Z` | at most 1000 |
| query `n` | 1 ≤ n ≤ 113 |
| 113-th PP number | 98 689 |
| largest digit product `m` | 35 721, at `n = 94` |
| 35 721-st prime | 424 243 |
| digits of any needed PP number | at most 5 |

Sample in, sample out:

```
3
1
5
2
```

```
2 3
11 2
3 5
```

## Idea

Build the PP sequence instead of scanning integers. Every decimal palindrome is
determined by its first half: `head = 12` gives `121`, `12321` for lengths 3 and 5.
Enumerate heads per length, mirror the head, and keep the value when it is prime.
Lengths advance by two, because beyond `11` only odd lengths can contribute.

Primality is trial division by the primes up to 100 000, which covers every square
root that can appear. The digit product `m` is then a short loop over at most five
digits, and the `m`-th prime comes from a sieve that doubles its limit until it
holds `max(m)` primes.

## Why It Works

1. A palindrome with an even number of digits is divisible by 11: its alternating
   digit sum is zero. So no even-length value above 11 is prime, and length 2 is
   handled by the single entry 11.
2. Every palindrome of a fixed odd length is `head` followed by the reverse of
   `head` without its last digit. Heads run over exactly the values with that many
   digits, so each palindrome is generated exactly once, in ascending order.
3. Within a length all values share the digit count, so ascending lengths followed
   by ascending heads give the global ascending order of PP numbers.
4. Trial division by every prime `p` with `p * p <= x` decides primality of `x`
   exactly: a composite has a prime factor in that range.
5. The sieve marks multiples from `p * p`, so a number survives exactly when no
   smaller prime divides it, which is the definition of prime.

```
length 1: 2 3 5 7
length 2: 11
length 3: 101 131 151 181 191 313 ...
length 5: 10301 ... 98689   <- 113-th PP number
```

## Code

`isPrime` stops as soon as the square of the next base prime exceeds the value.

```cpp
static bool isPrime(long long value, const vector<int> &small)
{
    if (value < 2) {
        return false;
    }
    for (int prime : small) {
        long long square = 1LL * prime * prime;
        if (square > value) {
            return true;
        }
        if (value % prime == 0) {
            return value == prime;
        }
    }
    return true;
}
```

The palindrome loop mirrors each head and stops at 113 entries.

```cpp
for (int length = 3; (int)pp.size() < PP_LIMIT; length += 2) {
    int half = (length + 1) / 2;
    long long low = 1;
    for (int digit = 1; digit < half; ++digit) {
        low *= 10;
    }
    long long high = low * 10;
    for (long long head = low; head < high && (int)pp.size() < PP_LIMIT; ++head) {
        long long value = head;
        long long rest = head / 10;
        while (rest > 0) {
            value = value * 10 + rest % 10;
            rest /= 10;
        }
        if (isPrime(value, small)) {
            pp.push_back(value);
        }
    }
}
```

The prime sieve grows until it covers the largest digit product.

```cpp
while ((int)primes.size() < maxM) {
    limit *= 2;
    vector<char> composite2(limit + 1, 0);
    primes.clear();
    for (int value = 2; value <= limit; ++value) {
        if (!composite2[value]) {
            primes.push_back(value);
            for (long long multiple = 1LL * value * value; multiple <= limit; multiple += value) {
                composite2[(size_t)multiple] = 1;
            }
        }
    }
}
```

## Complexity

| phase | time | space |
|---|---|---|
| small-prime sieve to 100 000 | O(10^5 log log 10^5) | 100 KB |
| PP generation | one trial division per mirrored head | 113 values |
| digit products | 113 values × at most 5 digits | 113 ints |
| prime sieve | O(L log log L), L the doubled limit | L bytes |
| each query | one lookup and one print | O(1) |

| measure | Big O |
|---|---|
| time | O(S log log S) for the sieves plus one trial division per mirrored head |
| space | O(S), with S = 100 000 fixed |

The per-query work is constant: both tables are built once, before reading any
test case.
