#include <algorithm>
#include <cstdio>
#include <vector>

namespace {

using U64 = unsigned long long;

U64 multiplyMod(U64 left, U64 right, U64 modulus) {
  return static_cast<U64>(static_cast<unsigned __int128>(left) * right % modulus);
}

U64 powerMod(U64 base, U64 exponent, U64 modulus) {
  U64 result = 1 % modulus;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1ULL) result = multiplyMod(result, base, modulus);
    base = multiplyMod(base, base, modulus);
    exponent >>= 1;
  }
  return result;
}

bool isPrime(U64 value) {
  if (value < 2) return false;
  static const U64 small[12] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  for (U64 prime : small) {
    if (value % prime == 0) return value == prime;
  }
  U64 odd = value - 1;
  int twos = 0;
  while ((odd & 1ULL) == 0) {
    odd >>= 1;
    ++twos;
  }
  static const U64 bases[7] = {2, 325, 9375, 28178, 450775, 9780504, 1795265022};
  for (U64 base : bases) {
    if (base % value == 0) continue;
    U64 current = powerMod(base, odd, value);
    if (current == 1 || current == value - 1) continue;
    bool witness = true;
    for (int step = 1; step < twos; ++step) {
      current = multiplyMod(current, current, value);
      if (current == value - 1) {
        witness = false;
        break;
      }
    }
    if (witness) return false;
  }
  return true;
}

U64 gcdValue(U64 left, U64 right) {
  while (right != 0) {
    U64 remainder = left % right;
    left = right;
    right = remainder;
  }
  return left;
}

U64 pollard(U64 value) {
  if ((value & 1ULL) == 0) return 2;
  if (value % 3 == 0) return 3;
  for (U64 constant = 1;; ++constant) {
    U64 slow = 2;
    U64 fast = 2;
    U64 divisor = 1;
    while (divisor == 1) {
      slow = (multiplyMod(slow, slow, value) + constant) % value;
      fast = (multiplyMod(fast, fast, value) + constant) % value;
      fast = (multiplyMod(fast, fast, value) + constant) % value;
      U64 difference = slow > fast ? slow - fast : fast - slow;
      divisor = gcdValue(difference, value);
    }
    if (divisor != value) return divisor;
  }
}

void collect(U64 value, std::vector<U64> &primes) {
  if (value == 1) return;
  if (isPrime(value)) {
    primes.push_back(value);
    return;
  }
  U64 divisor = pollard(value);
  collect(divisor, primes);
  collect(value / divisor, primes);
}

}

int main() {
  int caseCount;
  if (std::scanf("%d", &caseCount) != 1) return 0;
  for (int caseIndex = 1; caseIndex <= caseCount; ++caseIndex) {
    int count;
    if (std::scanf("%d", &count) != 1) return 0;
    std::vector<U64> primes;
    for (int index = 0; index < count; ++index) {
      U64 value;
      if (std::scanf("%llu", &value) != 1) return 0;
      collect(value, primes);
    }
    std::sort(primes.begin(), primes.end());
    primes.erase(std::unique(primes.begin(), primes.end()), primes.end());
    std::printf("Case #%d: %d\n", caseIndex, static_cast<int>(primes.size()));
    for (U64 prime : primes) std::printf("%llu\n", prime);
  }
  return 0;
}
