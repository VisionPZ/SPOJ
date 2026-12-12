#include <algorithm>
#include <cstdio>

using u64 = unsigned long long;
using u128 = unsigned __int128;

namespace {

u64 mulmod(u64 a, u64 b, u64 m) {
  return static_cast<u64>(static_cast<u128>(a) * b % m);
}

u64 powmod(u64 a, u64 d, u64 m) {
  u64 r = 1;
  while (d != 0) {
    if ((d & 1) != 0) r = mulmod(r, a, m);
    a = mulmod(a, a, m);
    d >>= 1;
  }
  return r;
}

bool isPrime(u64 n) {
  if (n < 2) return false;
  const u64 small[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  for (u64 p : small) {
    if (n % p == 0) return n == p;
  }
  u64 d = n - 1;
  int s = 0;
  while ((d & 1) == 0) {
    d >>= 1;
    ++s;
  }
  const u64 bases[] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (u64 a : bases) {
    if (a % n == 0) continue;
    u64 x = powmod(a % n, d, n);
    if (x == 1 || x == n - 1) continue;
    bool composite = true;
    for (int r = 1; r < s; ++r) {
      x = mulmod(x, x, n);
      if (x == n - 1) {
        composite = false;
        break;
      }
    }
    if (composite) return false;
  }
  return true;
}

u64 gcd64(u64 a, u64 b) {
  while (b != 0) {
    u64 t = a % b;
    a = b;
    b = t;
  }
  return a;
}

u64 pollard(u64 n) {
  if ((n & 1) == 0) return 2;
  if (n % 3 == 0) return 3;
  for (u64 c = 1;; ++c) {
    u64 x = 2, y = 2, g = 1, q = 1, xs = 2;
    u64 len = 1;
    const u64 block = 128;
    while (g == 1) {
      y = x;
      for (u64 i = 1; i < len; ++i) x = (mulmod(x, x, n) + c) % n;
      u64 k = 0;
      while (k < len && g == 1) {
        xs = x;
        for (u64 i = 0; i < block && i < len - k; ++i) {
          x = (mulmod(x, x, n) + c) % n;
          q = mulmod(q, x > y ? x - y : y - x, n);
        }
        g = gcd64(q, n);
        k += block;
      }
      len <<= 1;
    }
    if (g == n) {
      do {
        xs = (mulmod(xs, xs, n) + c) % n;
        g = gcd64(xs > y ? xs - y : y - xs, n);
      } while (g == 1);
    }
    if (g != n) return g;
  }
}

u64 factors[64];
int factorCount;

void factorize(u64 n) {
  if (n == 1) return;
  if (isPrime(n)) {
    factors[factorCount++] = n;
    return;
  }
  u64 d = pollard(n);
  factorize(d);
  factorize(n / d);
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  while (caseCount-- > 0) {
    u64 n;
    if (std::scanf("%llu", &n) != 1) return 0;
    factorCount = 0;
    factorize(n);
    std::sort(factors, factors + factorCount);
    u128 sigma = 1;
    for (int i = 0; i < factorCount;) {
      int j = i;
      while (j < factorCount && factors[j] == factors[i]) ++j;
      u128 term = 0;
      u128 power = 1;
      for (int e = 0; e <= j - i; ++e) {
        term += power;
        power *= factors[i];
      }
      sigma *= term;
      i = j;
    }
    std::printf("%llu\n", static_cast<u64>(sigma - n));
  }
  return 0;
}
