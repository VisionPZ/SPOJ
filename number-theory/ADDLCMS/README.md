# ADDLCMS — lcm addition (SPOJ)

<https://www.spoj.com/problems/ADDLCMS/>

## Problem

For each query pair `(a, b)` with `a <= b`, compute the sum of `LCM(k, b)` for every integer `k` from `a` to `b`. Report each sum modulo `10^9 + 7`.

The input starts with `T`, followed by `T` lines containing two integers `a` and `b`. Output one line per query with the modular sum.

The bounds from the statement:

| Item | Bound |
|---|---|
| Test cases `T` | `1` to `100000` |
| Pair values `a`, `b` | `1 <= a <= b <= 1000000` |
| Modulus `MOD` | `1000000007` |
| Judge limit | `1s`, `1536MB`, `50000B` source |

Because `T` reaches `10^5` and `b` reaches `10^6`, looping from `a` to `b` times out.

The sample input from the statement:

```
3
1 6
10 15
41 90
```

The sample output from the statement:

```
66
675
139860
```

## Idea

Rather than summing every `k` from `a` to `b`, group terms by divisors of `b`, like sorting coins into stacks. A Mobius weight over each divisor replaces up to `10^6` steps with at most 240 steps using a smallest-prime-factor table. Picking the shorter side between `a - 1` and `b - a` finishes each query fast modulo `10^9 + 7`.

## Why It Works

Five facts reduce the range sum to a short divisor walk.

1. Factoring out `b` writes `sum LCM(k, b)` as `b` times `sum k / gcd(k, b)`.
2. Define the multiplicative weight `f(g) = product of (1 - p)` over distinct primes `p` dividing `g`.
3. For every positive integer `D`, the sum of `f(g) / g` over divisors `g` of `D` equals `1 / D`.
4. Swapping sums gives `G(n, b) = sum f(g) * T(floor(n / g))` over divisors `g` of `b`, where `T(q) = q * (q + 1) / 2`.
5. For `b - a < a - 1`, mirroring `k = b - j` evaluates the shorter suffix using `u = b / g` without needing `G(b, b)`.

The main terms and formulas:

| Term | Meaning |
|---|---|
| `spf` | Smallest prime factor for every integer up to `MAX_B` |
| `f(g)` | Product of `(1 - p)` over distinct primes `p` dividing `g` |
| `G(n, b)` | Sum of `k / gcd(k, b)` for `k` from `1` to `n` |
| `h` | Multiplicative sum `sum d * phi(d)` over divisors `d` of `b` |
| `total` | Full prefix sum `G(b, b) = (h + 1) / 2` |
| `acc` | Twice the divisor sum accumulated across the DFS |

Every value stays under `10^13` before the final remainder, so 64-bit integer math never overflows.

A script-traced worked example from `gen.py --trace`:

```
pair a=10 b=15 n=9
  g= 1 f=  1 q_b=15 T_b=120 q_n= 9 T_n=45 diff= 75 term=  75
  g= 3 f= -2 q_b= 5 T_b= 15 q_n= 3 T_n= 6 diff=  9 term= -18
  g= 5 f= -4 q_b= 3 T_b=  6 q_n= 1 T_n= 1 diff=  5 term= -20
  g=15 f=  8 q_b= 1 T_b=  1 q_n= 0 T_n= 0 diff=  1 term=   8
  G(b,b)=74 G(a-1,b)=29 ans=675
```

Adding the four weighted differences yields `75 - 18 - 20 + 8 = 45`, and multiplying by `b = 15` matches `675`.

## Code

**Smallest-prime-factor sieve.** This routine fills `spf` once before reading queries.

```cpp
static void build_spf() {
  for (int i = 2; i <= MAX_B; ++i) {
    if (spf[i] == 0) {
      spf[i] = i;
      if ((long long)i * i <= MAX_B) {
        for (int j = i * i; j <= MAX_B; j += i) {
          if (spf[j] == 0) {
            spf[j] = i;
          }
        }
      }
    }
  }
}
```

The cast prevents 32-bit overflow when squaring `i`. Only unmarked composites receive `i`, keeping the first prime factor found. It runs once in linear-like time up to `MAX_B`.

**Prefix divisor walk.** This function accumulates twice `G(a - 1, b)` over divisors of `b`.

```cpp
static void dfs_prefix(int idx, unsigned int q, long long weight) {
  if (idx == 0) {
    unsigned int p = (unsigned int)primes[0];
    int e = exps[0];
    acc += weight * ((long long)q * (q + 1));
    long long nw = weight * (1 - (int)p);
    if (p == 2) {
      for (int c = 1; c <= e; ++c) {
        q >>= 1;
        if (q == 0) {
          break;
        }
        acc += nw * ((long long)q * (q + 1));
      }
    } else {
      for (int c = 1; c <= e; ++c) {
        q /= p;
        if (q == 0) {
          break;
        }
        acc += nw * ((long long)q * (q + 1));
      }
    }
    return;
  }
  unsigned int p = (unsigned int)primes[idx];
  int e = exps[idx];
  dfs_prefix(idx - 1, q, weight);
  long long nw = weight * (1 - (int)p);
  for (int c = 1; c <= e; ++c) {
    q /= p;
    if (q == 0) {
      break;
    }
    dfs_prefix(idx - 1, q, nw);
  }
}
```

Stopping when `q` hits zero skips all larger divisors automatically. Putting `primes[0]` at the leaf turns divisions by `2` into bit shifts. Recursion depth is at most `7` because `b <= 10^6`.

**Query dispatcher.** This function picks the shorter side and returns the modular answer.

```cpp
static int solve_query(int a, int b) {
  if (a == b) {
    return b;
  }
  int x = b;
  int k = 0;
  int low_len = a - 1;
  int high_len = b - a;
  if (high_len < low_len) {
    while (x > 1) {
      int p = spf[x];
      int c = 1;
      x /= p;
      while (x % p == 0) {
        x /= p;
        ++c;
      }
      primes[k] = p;
      exps[k] = c;
      ++k;
    }
    acc = 0;
    dfs_suffix(k - 1, (unsigned int)high_len, 1, (unsigned int)b);
    return (int)((((acc >> 1) + 1) % MOD) * b % MOD);
  }
  long long h = 1;
  while (x > 1) {
    int p = spf[x];
    int c = 1;
    x /= p;
    long long term = (long long)p * (p - 1);
    long long hp = 1 + term;
    while (x % p == 0) {
      x /= p;
      ++c;
      term *= (long long)p * p;
      hp += term;
    }
    primes[k] = p;
    exps[k] = c;
    ++k;
    h *= hp;
  }
  long long total = (h + 1) >> 1;
  if (a == 1) {
    return (int)((total % MOD) * b % MOD);
  }
  acc = 0;
  dfs_prefix(k - 1, (unsigned int)low_len, 1);
  return (int)(((total - (acc >> 1)) % MOD) * b % MOD);
}
```

When `high_len < low_len`, the suffix branch avoids computing `h` and `total`. Both `acc` and `total - (acc >> 1)` stay non-negative and even before shifting. Taking `% MOD` before multiplying by `b` keeps the product under `10^15`.

## Complexity

The cost breaks down into sieve setup, query processing, and buffered I/O.

| Phase | Time | Space |
|---|---|---|
| Input read | One pass over input bytes | 64 KB buffer |
| Sieve (`build_spf`) | `O(MAX_B log log MAX_B)` | `O(MAX_B)` |
| Queries (`solve_query`) | `O(log b + d(b))` per query | `O(1)` |
| Output write | One pass over output bytes | 64 KB buffer |

Each query inspects at most `d(b) <= 240` divisors and recurses at most `7` levels deep.

The overall asymptotic bounds:

| Measure | Big O |
|---|---|
| Time | `O(MAX_B log log MAX_B + T * d(MAX_B))` |
| Space | `O(MAX_B)` |

Summing `LCM(k, b)` directly takes `O(T * b)`, whereas grouping by divisors cuts each query to at most 240 steps.
