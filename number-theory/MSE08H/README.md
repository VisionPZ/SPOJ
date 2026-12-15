# MSE08H - GCD Determinant (SPOJ)

<https://www.spoj.com/problems/MSE08H/>

## Problem

A set S = {x1, ..., xn} is factor closed when every divisor of every member is also a member. Given such a set, build the matrix `sij = gcd(xi, xj)` and print `det(S) mod 1000000007` for each test case, until EOF.

| item | bound |
|---|---|
| test cases | until end of file |
| n | 1 to 999 |
| xi | 1 to 2*10^9 - 1 |

Sample:

```
2 
1 2 
3 
1 3 9 
4 
1 2 3 6 
```

Output:

```
1 
12 
4 
```

## Idea

Smith's determinant theorem gives the closed form: for a factor-closed set, `det(gcd(xi, xj)) = phi(x1) * ... * phi(xn)`. So each test case is just a product of Euler totients modulo 1000000007, and each totient comes from factoring one value with a prime sieve up to `sqrt(2*10^9) = 44722` plus a Miller-Rabin shortcut for large primes.

## Why It Works

1. Every divisor d of gcd(xi, xj) satisfies d | xi and d | xj, so `gcd(xi, xj) = sum over d dividing both of phi(d)`.
2. Ordering S by divisibility makes the incidence matrix Z (rows xi, columns d | xi) lower triangular with ones on the diagonal, so det Z = 1.
3. The GCD matrix is `Z * diag(phi(xi)) * Z^T`, hence its determinant is `prod phi(xi)`.
4. Any x below 2*10^9 has at most one prime factor above 44722, because 44722^2 > 2*10^9, so trial division by the sieved primes leaves only 1 or a prime.
5. Bases {2, 3, 5, 7} make Miller-Rabin deterministic below 3.2*10^9, so a large prime is detected without scanning all 4602 sieved primes.
6. The product is reduced modulo 1000000007 after every factor, and each multiplication of two residues stays below 10^18, inside 64-bit range.

| term | meaning |
|---|---|
| `totient` | Euler phi of one set member |
| `answer` | running product of totients modulo 1000000007 |

## Code

```cpp
long long totient(long long number, const std::vector<int>& primes) {
  if (number == 1) return 1;
  if (isPrime(number)) return number - 1;
  long long result = number;
  long long rest = number;
  for (int prime : primes) {
    if (1LL * prime * prime > rest) break;
    if (rest % prime != 0) continue;
    result -= result / prime;
    while (rest % prime == 0) rest /= prime;
  }
  if (rest > 1) result -= result / rest;
  return result;
}
```

```cpp
  while (std::scanf("%d", &elementCount) == 1) {
    long long answer = 1;
    for (int index = 0; index < elementCount; ++index) {
      long long value = 0;
      if (std::scanf("%lld", &value) != 1) return 0;
      answer = answer * (totient(value, primes) % MOD) % MOD;
    }
    std::printf("%lld\n", answer);
  }
```

## Complexity

| phase | time | space |
|---|---|---|
| sieve once | O(sqrt(X) log log X) | O(sqrt(X)) |
| one value | O(pi(sqrt(X)) + log X) | O(1) |
| one test case | O(n (pi(sqrt(X)) + log X)) | O(1) |

| measure | Big O |
|---|---|
| time | linear in the input, times the prime count below sqrt(X) |
| space | O(sqrt(X)) for the sieve |

X is 2*10^9 and pi(44722) = 4602.
