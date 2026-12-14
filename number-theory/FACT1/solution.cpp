#include <algorithm>
#include <cstdio>
#include <vector>

typedef unsigned __int128 Whole;

static Whole multiplyMod(Whole first, Whole second, Whole modulus) {
  Whole result = 0;
  first %= modulus;
  while (second > 0) {
    if (second & 1) {
      result += first;
      if (result >= modulus) result -= modulus;
    }
    first += first;
    if (first >= modulus) first -= modulus;
    second >>= 1;
  }
  return result;
}

static Whole powerMod(Whole base, Whole exponent, Whole modulus) {
  Whole result = 1 % modulus;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1) result = multiplyMod(result, base, modulus);
    base = multiplyMod(base, base, modulus);
    exponent >>= 1;
  }
  return result;
}

static bool isPrime(Whole value) {
  if (value < 2) return false;
  static const unsigned int witnesses[] = {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37};
  for (const unsigned int prime : witnesses) {
    if (value % prime == 0) return value == prime;
  }
  Whole oddPart = value - 1;
  int twos = 0;
  while (!(oddPart & 1)) {
    oddPart >>= 1;
    twos++;
  }
  for (const unsigned int base : witnesses) {
    Whole current = powerMod(base, oddPart, value);
    if (current == 1 || current == value - 1) continue;
    bool composite = true;
    for (int round = 1; round < twos; round++) {
      current = multiplyMod(current, current, value);
      if (current == value - 1) {
        composite = false;
        break;
      }
    }
    if (composite) return false;
  }
  return true;
}

static Whole greatestCommonDivisor(Whole first, Whole second) {
  while (second > 0) {
    const Whole rest = first % second;
    first = second;
    second = rest;
  }
  return first;
}

static unsigned long long lowWord(Whole value) {
  return static_cast<unsigned long long>(value);
}

static unsigned long long highWord(Whole value) {
  return static_cast<unsigned long long>(value >> 64);
}

static unsigned long long inverseWord(unsigned long long value) {
  unsigned long long inverse = 1;
  for (int round = 0; round < 6; round++) {
    inverse *= 2 - value * inverse;
  }
  return 0 - inverse;
}

static Whole montgomeryMultiply(Whole first, Whole second, Whole modulus,
                                unsigned long long negInverse) {
  const unsigned long long modulusLow = lowWord(modulus);
  const unsigned long long modulusHigh = highWord(modulus);
  const unsigned long long firstLow = lowWord(first);
  const unsigned long long firstHigh = highWord(first);
  const unsigned long long secondLow = lowWord(second);
  const unsigned long long secondHigh = highWord(second);
  unsigned long long limb0;
  unsigned long long limb1;
  unsigned long long limb2;
  unsigned long long limb3;
  {
    unsigned __int128 product = static_cast<unsigned __int128>(firstLow) * secondLow;
    limb0 = static_cast<unsigned long long>(product);
    unsigned long long carry = static_cast<unsigned long long>(product >> 64);
    product = static_cast<unsigned __int128>(firstHigh) * secondLow + carry;
    limb1 = static_cast<unsigned long long>(product);
    limb2 = static_cast<unsigned long long>(product >> 64);
    limb3 = 0;
    product = static_cast<unsigned __int128>(firstLow) * secondHigh;
    unsigned __int128 total = static_cast<unsigned __int128>(limb1) +
                              static_cast<unsigned long long>(product);
    limb1 = static_cast<unsigned long long>(total);
    total = static_cast<unsigned __int128>(limb2) +
            static_cast<unsigned long long>(product >> 64) + (total >> 64);
    limb2 = static_cast<unsigned long long>(total);
    limb3 += static_cast<unsigned long long>(total >> 64);
    product = static_cast<unsigned __int128>(firstHigh) * secondHigh;
    total = static_cast<unsigned __int128>(limb2) +
            static_cast<unsigned long long>(product);
    limb2 = static_cast<unsigned long long>(total);
    limb3 += static_cast<unsigned long long>(product >> 64) +
             static_cast<unsigned long long>(total >> 64);
  }
  for (int round = 0; round < 2; round++) {
    unsigned long long &target = round == 0 ? limb0 : limb1;
    const unsigned long long factor = target * negInverse;
    unsigned __int128 product = static_cast<unsigned __int128>(factor) * modulusLow;
    unsigned __int128 total = static_cast<unsigned __int128>(target) +
                              static_cast<unsigned long long>(product);
    unsigned long long carry = static_cast<unsigned long long>(product >> 64) +
                               static_cast<unsigned long long>(total >> 64);
    product = static_cast<unsigned __int128>(factor) * modulusHigh;
    unsigned long long &middle = round == 0 ? limb1 : limb2;
    total = static_cast<unsigned __int128>(middle) +
            static_cast<unsigned long long>(product) + carry;
    middle = static_cast<unsigned long long>(total);
    carry = static_cast<unsigned long long>(product >> 64) +
            static_cast<unsigned long long>(total >> 64);
    unsigned long long &upper = round == 0 ? limb2 : limb3;
    total = static_cast<unsigned __int128>(upper) + carry;
    upper = static_cast<unsigned long long>(total);
    if (round == 0) limb3 += static_cast<unsigned long long>(total >> 64);
  }
  Whole result = (static_cast<Whole>(limb3) << 64) | limb2;
  if (result >= modulus) result -= modulus;
  return result;
}

static Whole montgomeryStep(Whole current, Whole constant, Whole modulus,
                            unsigned long long negInverse) {
  Whole squared = montgomeryMultiply(current, current, modulus, negInverse);
  squared += constant;
  if (squared >= modulus) squared -= modulus;
  return squared;
}

static Whole difference(Whole first, Whole second) {
  return first > second ? first - second : second - first;
}

static Whole pollard(Whole value) {
  if (value % 2 == 0) return 2;
  if (value % 3 == 0) return 3;
  const unsigned long long negInverse = inverseWord(lowWord(value));
  Whole unit = 1 % value;
  for (int round = 0; round < 128; round++) {
    unit += unit;
    if (unit >= value) unit -= value;
  }
  Whole square = unit;
  for (int round = 0; round < 128; round++) {
    square += square;
    if (square >= value) square -= value;
  }
  Whole seed = 12345;
  while (true) {
    seed = seed * 6364136223846793005 + 1442695040888963407;
    const Whole constant = montgomeryMultiply(seed % (value - 1) + 1, square,
                                              value, negInverse);
    Whole x = unit + unit;
    if (x >= value) x -= value;
    Whole start = x;
    Whole saved = x;
    Whole divisor = 1;
    Whole product = unit;
    Whole length = 1;
    while (divisor == 1) {
      start = x;
      for (Whole index = 0; index < length; index++) {
        x = montgomeryStep(x, constant, value, negInverse);
      }
      Whole offset = 0;
      while (offset < length && divisor == 1) {
        saved = x;
        const Whole limit = std::min<Whole>(128, length - offset);
        for (Whole index = 0; index < limit; index++) {
          x = montgomeryStep(x, constant, value, negInverse);
          product = montgomeryMultiply(product, difference(start, x), value,
                                       negInverse);
        }
        divisor = greatestCommonDivisor(product, value);
        offset += limit;
      }
      length <<= 1;
      if (divisor == 1) product = unit;
    }
    if (divisor == value) {
      do {
        saved = montgomeryStep(saved, constant, value, negInverse);
        divisor = greatestCommonDivisor(difference(start, saved), value);
      } while (divisor == 1);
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

static void printNumber(Whole value) {
  if (value == 0) {
    std::putchar('0');
    return;
  }
  char digits[48];
  int length = 0;
  while (value > 0) {
    digits[length++] = static_cast<char>('0' + static_cast<int>(value % 10));
    value /= 10;
  }
  while (length > 0) std::putchar(digits[--length]);
}

int main() {
  char token[64];
  while (std::scanf("%63s", token) == 1) {
    Whole value = 0;
    for (const char *digit = token; *digit != '\0'; digit++) {
      value = value * 10 + static_cast<unsigned int>(*digit - '0');
    }
    if (value == 0) break;
    std::vector<Whole> factors;
    factorInto(value, factors);
    std::sort(factors.begin(), factors.end());
    for (std::size_t index = 0; index < factors.size();) {
      std::size_t end = index;
      while (end < factors.size() && factors[end] == factors[index]) end++;
      if (index > 0) std::putchar(' ');
      printNumber(factors[index]);
      std::putchar('^');
      printNumber(static_cast<Whole>(end - index));
      index = end;
    }
    std::putchar('\n');
  }
  return 0;
}
