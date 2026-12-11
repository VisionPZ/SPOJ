#include <algorithm>
#include <cstdio>
#include <vector>

typedef unsigned long long Whole;
typedef __int128 Wide;

static Whole multiplyMod(Whole first, Whole second, Whole modulus) {
  return static_cast<Whole>(static_cast<Wide>(first) * second % modulus);
}

static Whole powerMod(Whole base, Whole exponent, Whole modulus) {
  Whole result = 1 % modulus;
  base %= modulus;
  while (exponent) {
    if (exponent & 1) result = multiplyMod(result, base, modulus);
    base = multiplyMod(base, base, modulus);
    exponent >>= 1;
  }
  return result;
}

static bool isPrime(Whole value) {
  if (value < 2) return false;
  static const Whole witnesses[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  for (const Whole prime : witnesses) {
    if (value % prime == 0) return value == prime;
  }
  Whole oddPart = value - 1;
  int twos = 0;
  while (!(oddPart & 1)) {
    oddPart >>= 1;
    twos++;
  }
  for (const Whole base : witnesses) {
    Whole current = powerMod(base, oddPart, value);
    if (current == 1 || current == value - 1) continue;
    bool witness = true;
    for (int round = 1; round < twos; round++) {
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

static Whole greatestCommonDivisor(Whole first, Whole second) {
  while (second) {
    const Whole rest = first % second;
    first = second;
    second = rest;
  }
  return first;
}

static Whole pollard(Whole value) {
  if (value % 2 == 0) return 2;
  static Whole seed = 12345;
  while (true) {
    seed = seed * 6364136223846793005ULL + 1442695040888963407ULL;
    Whole x = seed % value;
    Whole y = x;
    const Whole constant = seed % (value - 1) + 1;
    Whole divisor = 1;
    while (divisor == 1) {
      x = (multiplyMod(x, x, value) + constant) % value;
      y = (multiplyMod(y, y, value) + constant) % value;
      y = (multiplyMod(y, y, value) + constant) % value;
      divisor = greatestCommonDivisor(x > y ? x - y : y - x, value);
    }
    if (divisor != value) return divisor;
  }
}

static void factorInto(Whole value, std::vector<Whole> &factors) {
  if (value == 1) return;
  if (isPrime(value)) {
    factors.push_back(value);
    return;
  }
  const Whole divisor = pollard(value);
  factorInto(divisor, factors);
  factorInto(value / divisor, factors);
}

int main() {
  Whole value;
  while (std::scanf("%llu", &value) == 1 && value != 0) {
    std::vector<Whole> factors;
    factorInto(value, factors);
    std::sort(factors.begin(), factors.end());
    bool first = true;
    for (std::size_t index = 0; index < factors.size();) {
      std::size_t end = index;
      while (end < factors.size() && factors[end] == factors[index]) end++;
      if (!first) std::printf(" ");
      first = false;
      std::printf("%llu^%llu", factors[index], static_cast<Whole>(end - index));
      index = end;
    }
    std::printf("\n");
  }
  return 0;
}
