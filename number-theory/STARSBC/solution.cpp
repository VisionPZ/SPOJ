#include <cstdio>
#include <vector>

int main() {
  const int sieveLimit = 46341;
  std::vector<bool> composite(sieveLimit + 1, false);
  std::vector<int> primes;
  for (int value = 2; value <= sieveLimit; value++) {
    if (composite[value]) continue;
    primes.push_back(value);
    for (long long multiple = static_cast<long long>(value) * value;
         multiple <= sieveLimit; multiple += value) {
      composite[static_cast<int>(multiple)] = true;
    }
  }
  long long number;
  while (std::scanf("%lld", &number) == 1) {
    long long remaining = number;
    long long phi = number;
    for (int prime : primes) {
      if (static_cast<long long>(prime) * prime > remaining) break;
      if (remaining % prime != 0) continue;
      phi -= phi / prime;
      while (remaining % prime == 0) remaining /= prime;
    }
    if (remaining > 1) phi -= phi / remaining;
    std::printf("%lld\n", phi / 2);
  }
  return 0;
}
