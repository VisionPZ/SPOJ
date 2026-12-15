#include <cstddef>
#include <cstdio>
#include <vector>

namespace {

const long long MOD = 1000000007LL;
const int SIEVE_LIMIT = 44722;
const int WITNESS_COUNT = 4;

std::vector<int> buildPrimes() {
  std::vector<bool> composite(SIEVE_LIMIT + 1, false);
  std::vector<int> primes;
  for (int value = 2; value <= SIEVE_LIMIT; ++value) {
    if (composite[value]) continue;
    primes.push_back(value);
    for (long long multiple = 1LL * value * value; multiple <= SIEVE_LIMIT; multiple += value) {
      composite[static_cast<std::size_t>(multiple)] = true;
    }
  }
  return primes;
}

long long multiplyMod(long long left, long long right, long long modulus) {
  return left * right % modulus;
}

long long powerMod(long long base, long long exponent, long long modulus) {
  long long result = 1 % modulus;
  base %= modulus;
  while (exponent > 0) {
    if (exponent & 1) result = multiplyMod(result, base, modulus);
    base = multiplyMod(base, base, modulus);
    exponent >>= 1;
  }
  return result;
}

bool isPrime(long long number) {
  if (number < 2) return false;
  const long long witnesses[WITNESS_COUNT] = {2, 3, 5, 7};
  for (int index = 0; index < WITNESS_COUNT; ++index) {
    if (number % witnesses[index] == 0) return number == witnesses[index];
  }
  long long odd = number - 1;
  int shifts = 0;
  while ((odd & 1) == 0) {
    odd >>= 1;
    ++shifts;
  }
  for (int index = 0; index < WITNESS_COUNT; ++index) {
    if (witnesses[index] >= number) continue;
    long long current = powerMod(witnesses[index], odd, number);
    if (current == 1 || current == number - 1) continue;
    bool composite = true;
    for (int round = 1; round < shifts; ++round) {
      current = multiplyMod(current, current, number);
      if (current == number - 1) {
        composite = false;
        break;
      }
    }
    if (composite) return false;
  }
  return true;
}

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

}

int main() {
  const std::vector<int> primes = buildPrimes();
  int elementCount = 0;
  while (std::scanf("%d", &elementCount) == 1) {
    long long answer = 1;
    for (int index = 0; index < elementCount; ++index) {
      long long value = 0;
      if (std::scanf("%lld", &value) != 1) return 0;
      answer = answer * (totient(value, primes) % MOD) % MOD;
    }
    std::printf("%lld\n", answer);
  }
  return 0;
}
