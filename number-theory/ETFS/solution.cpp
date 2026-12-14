#include <cmath>
#include <cstdio>
#include <vector>

int main() {
  long long a = 0;
  long long b = 0;
  if (std::scanf("%lld %lld", &a, &b) != 2) {
    return 0;
  }
  const int count = static_cast<int>(b - a + 1);
  std::vector<long long> phi(count);
  std::vector<long long> rest(count);
  for (int i = 0; i < count; i++) {
    phi[i] = a + i;
    rest[i] = a + i;
  }
  const int limit = static_cast<int>(std::sqrt(static_cast<double>(b))) + 1;
  std::vector<char> composite(static_cast<std::size_t>(limit) + 1, 0);
  for (int p = 2; p <= limit; p++) {
    if (composite[p] != 0) {
      continue;
    }
    for (long long multiple = 1LL * p * p; multiple <= limit; multiple += p) {
      composite[static_cast<std::size_t>(multiple)] = 1;
    }
    const long long start = (a + p - 1) / p * p;
    for (long long value = start; value <= b; value += p) {
      const int index = static_cast<int>(value - a);
      phi[index] = phi[index] / p * (p - 1);
      while (rest[index] % p == 0) {
        rest[index] /= p;
      }
    }
  }
  for (int i = 0; i < count; i++) {
    if (rest[i] > 1) {
      phi[i] = phi[i] / rest[i] * (rest[i] - 1);
    }
    std::printf("%lld\n", phi[i]);
  }
  return 0;
}
